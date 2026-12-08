from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Iterable


@dataclass
class DocumentRecord:
    """Normalized document as returned by a connector."""

    source_id: str
    uri: str
    title: str
    text: str
    mime_type: str = "text/plain"
    acls: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class Connector(ABC):
    """Common connector interface (PDF §5.1)."""

    name: str

    @abstractmethod
    def list_changes(self, since_token: str | None = None) -> tuple[list[str], str | None]:
        """Return changed source ids and a new cursor token."""

    @abstractmethod
    def fetch(self, source_id: str) -> DocumentRecord:
        """Fetch one document by source id."""

    @abstractmethod
    def get_acl(self, source_id: str) -> list[str]:
        """Return principals allowed to read this object."""

    def iter_all(self) -> Iterable[DocumentRecord]:
        ids, _ = self.list_changes(None)
        for source_id in ids:
            yield self.fetch(source_id)
