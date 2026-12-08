from __future__ import annotations

import re

from mjcube.connectors.base import DocumentRecord

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"\b(?:\+49|0)\s?\d[\d\s/-]{6,}\b")


def normalize_document(doc: DocumentRecord) -> DocumentRecord:
    """Unify metadata, light PII markers, keep ACLs (PDF §5.1)."""
    text = doc.text.replace("\r\n", "\n").strip()
    pii_hits = []
    if EMAIL_RE.search(text):
        pii_hits.append("email")
    if PHONE_RE.search(text):
        pii_hits.append("phone")
    meta = dict(doc.metadata)
    meta["pii_markers"] = pii_hits
    meta["char_count"] = len(text)
    return DocumentRecord(
        source_id=doc.source_id,
        uri=doc.uri,
        title=doc.title.strip() or doc.source_id,
        text=text,
        mime_type=doc.mime_type,
        acls=list(doc.acls),
        metadata=meta,
    )
