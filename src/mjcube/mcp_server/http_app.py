from __future__ import annotations

import hmac
import json
from dataclasses import dataclass, field

from mcp.server.transport_security import TransportSecuritySettings
from starlette.types import ASGIApp, Receive, Scope, Send

from mjcube.mcp_server.server import mcp

LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")


@dataclass
class HttpConfig:
    host: str = "127.0.0.1"
    port: int = 8000
    path: str = "/mcp"
    token: str | None = None
    allowed_hosts: list[str] = field(default_factory=list)
    allowed_origins: list[str] = field(default_factory=list)
    allow_no_auth: bool = False


class BearerTokenMiddleware:
    """Rejects HTTP requests that do not carry `Authorization: Bearer <token>`."""

    def __init__(self, app: ASGIApp, token: str) -> None:
        self.app = app
        self._expected = f"Bearer {token}".encode()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        provided = dict(scope["headers"]).get(b"authorization", b"")
        if hmac.compare_digest(provided, self._expected):
            await self.app(scope, receive, send)
            return
        body = json.dumps({"error": "unauthorized"}).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 401,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                    (b"www-authenticate", b'Bearer realm="mjcube"'),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})


def build_app(cfg: HttpConfig) -> ASGIApp:
    security = None
    if cfg.allowed_hosts:
        security = TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=cfg.allowed_hosts,
            allowed_origins=cfg.allowed_origins,
        )
    app: ASGIApp = mcp.streamable_http_app(
        streamable_http_path=cfg.path,
        host=cfg.host,
        transport_security=security,
    )
    if cfg.token:
        app = BearerTokenMiddleware(app, cfg.token)
    return app


def run_http(cfg: HttpConfig) -> None:
    import uvicorn

    if cfg.host not in LOOPBACK_HOSTS and not cfg.token and not cfg.allow_no_auth:
        raise SystemExit(
            f"Refusing to bind {cfg.host} without MJCUBE_HTTP_TOKEN. "
            "Set a token or pass --allow-no-auth (trusted networks only)."
        )
    uvicorn.run(build_app(cfg), host=cfg.host, port=cfg.port, log_level="info")
