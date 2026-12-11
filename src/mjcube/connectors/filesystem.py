from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .base import Connector, DocumentRecord

# Per-corpus ACL map: file path or top-level folder (or "*") → allowed principals
DEFAULT_ACL_FILE = "acls.json"


class FilesystemConnector(Connector):
    """Local folder connector – Stufe-1 stand-in for Fileserver/SMB."""

    name = "filesystem"

    def __init__(self, root: Path, acl_file: Path | None = None) -> None:
        self.root = root.resolve()
        self.acl_file = acl_file or (self.root / DEFAULT_ACL_FILE)
        self._acls = self._load_acls()

    def _load_acls(self) -> dict[str, list[str]]:
        if self.acl_file.exists():
            return json.loads(self.acl_file.read_text(encoding="utf-8"))
        return {}

    def list_changes(self, since_token: str | None = None) -> tuple[list[str], str | None]:
        paths = sorted(
            p for p in self.root.rglob("*") if p.is_file() and p.name != DEFAULT_ACL_FILE
        )
        ids = [str(p.relative_to(self.root)).replace("\\", "/") for p in paths]
        digest = hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()[:16]
        if since_token == digest:
            return [], digest
        return ids, digest

    def fetch(self, source_id: str) -> DocumentRecord:
        path = (self.root / source_id).resolve()
        if not str(path).startswith(str(self.root)) or not path.is_file():
            raise FileNotFoundError(source_id)
        text = path.read_text(encoding="utf-8", errors="replace")
        return DocumentRecord(
            source_id=source_id,
            uri=path.as_uri(),
            title=path.stem,
            text=text,
            mime_type="text/plain",
            acls=self.get_acl(source_id),
            metadata={"path": source_id, "connector": self.name},
        )

    def get_acl(self, source_id: str) -> list[str]:
        # acls.json: { "hr/gehalt.md": ["hr", "gf"], "*": ["all"] }
        if source_id in self._acls:
            return list(self._acls[source_id])
        folder = source_id.split("/", 1)[0] if "/" in source_id else ""
        if folder and folder in self._acls:
            return list(self._acls[folder])
        return list(self._acls.get("*", ["all"]))
