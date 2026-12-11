from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from mjcube.connectors.base import DocumentRecord
from mjcube.pipeline.chunk import chunk_text
from mjcube.pipeline.normalize import normalize_document


PUBLIC_PRINCIPAL = "all"


class UnknownPrincipalError(ValueError):
    """Raised for a principal that appears in no ACL of the index."""


@dataclass
class SearchHit:
    doc_id: str
    title: str
    snippet: str
    source_id: str
    score: float


class DocumentStore:
    """SQLite + FTS5 store: Volltext + ACL + Originalverweis (PDF §5.1 Stufe Speicher)."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
              doc_id TEXT PRIMARY KEY,
              source_id TEXT NOT NULL,
              uri TEXT NOT NULL,
              title TEXT NOT NULL,
              text TEXT NOT NULL,
              acls_json TEXT NOT NULL,
              metadata_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS acls (
              doc_id TEXT NOT NULL,
              principal TEXT NOT NULL,
              PRIMARY KEY (doc_id, principal)
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
              doc_id UNINDEXED,
              title,
              body,
              tokenize = 'porter unicode61'
            );
            """
        )
        self._conn.commit()

    def clear(self) -> None:
        cur = self._conn.cursor()
        cur.executescript(
            "DELETE FROM documents; DELETE FROM acls; DELETE FROM docs_fts;"
        )
        self._conn.commit()

    def upsert_document(self, doc: DocumentRecord) -> str:
        doc = normalize_document(doc)
        doc_id = doc.source_id.replace("\\", "/")
        cur = self._conn.cursor()
        cur.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
        cur.execute("DELETE FROM acls WHERE doc_id = ?", (doc_id,))
        cur.execute("DELETE FROM docs_fts WHERE doc_id = ?", (doc_id,))
        cur.execute(
            """
            INSERT INTO documents(doc_id, source_id, uri, title, text, acls_json, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc_id,
                doc.source_id,
                doc.uri,
                doc.title,
                doc.text,
                json.dumps(doc.acls, ensure_ascii=False),
                json.dumps(doc.metadata, ensure_ascii=False),
            ),
        )
        for principal in doc.acls:
            cur.execute(
                "INSERT OR IGNORE INTO acls(doc_id, principal) VALUES (?, ?)",
                (doc_id, principal),
            )
        chunks = chunk_text(doc.text)
        body = "\n\n".join(chunks) if chunks else doc.text
        cur.execute(
            "INSERT INTO docs_fts(doc_id, title, body) VALUES (?, ?, ?)",
            (doc_id, doc.title, body),
        )
        self._conn.commit()
        return doc_id

    def known_principals(self) -> set[str]:
        """Principals named in any ACL of the index, plus the public principal."""
        rows = self._conn.execute("SELECT DISTINCT principal FROM acls").fetchall()
        return {row[0] for row in rows} | {PUBLIC_PRINCIPAL}

    def check_principal(self, principal: str) -> None:
        known = self.known_principals()
        if principal not in known:
            raise UnknownPrincipalError(
                f"unknown principal {principal!r}; known principals in this index: "
                + ", ".join(sorted(known))
            )

    def get_document(self, doc_id: str, principal: str = "all") -> dict | None:
        self.check_principal(principal)
        cur = self._conn.cursor()
        row = cur.execute(
            "SELECT * FROM documents WHERE doc_id = ?", (doc_id,)
        ).fetchone()
        if not row:
            return None
        if not self._allowed(doc_id, principal):
            return None
        return {
            "doc_id": row["doc_id"],
            "source_id": row["source_id"],
            "uri": row["uri"],
            "title": row["title"],
            "text": row["text"],
            "acls": json.loads(row["acls_json"]),
            "metadata": json.loads(row["metadata_json"]),
        }

    def list_sources(self, principal: str = "all") -> list[dict]:
        self.check_principal(principal)
        cur = self._conn.cursor()
        rows = cur.execute(
            "SELECT doc_id, source_id, title, acls_json FROM documents ORDER BY source_id"
        ).fetchall()
        out = []
        for row in rows:
            if self._allowed(row["doc_id"], principal):
                out.append(
                    {
                        "doc_id": row["doc_id"],
                        "source_id": row["source_id"],
                        "title": row["title"],
                        "acls": json.loads(row["acls_json"]),
                    }
                )
        return out

    def search(
        self, query: str, max_results: int = 5, principal: str = "all"
    ) -> list[SearchHit]:
        self.check_principal(principal)
        query = (query or "").strip()
        if not query:
            return []
        # Escape FTS special chars lightly
        safe = " ".join(token for token in query.replace('"', " ").split() if token)
        if not safe:
            return []
        cur = self._conn.cursor()
        try:
            rows = cur.execute(
                """
                SELECT d.doc_id, d.title, d.source_id, d.text,
                       bm25(docs_fts) AS score,
                       snippet(docs_fts, 2, '', '', '…', 24) AS snip
                FROM docs_fts
                JOIN documents d ON d.doc_id = docs_fts.doc_id
                WHERE docs_fts MATCH ?
                ORDER BY score
                LIMIT ?
                """,
                (safe, max(max_results * 5, 20)),
            ).fetchall()
        except sqlite3.OperationalError:
            # Fallback: LIKE search
            like = f"%{safe}%"
            rows = cur.execute(
                """
                SELECT doc_id, title, source_id, text, 0.0 AS score,
                       substr(text, 1, 160) AS snip
                FROM documents
                WHERE title LIKE ? OR text LIKE ?
                LIMIT ?
                """,
                (like, like, max(max_results * 5, 20)),
            ).fetchall()

        hits: list[SearchHit] = []
        for row in rows:
            if not self._allowed(row["doc_id"], principal):
                continue
            hits.append(
                SearchHit(
                    doc_id=row["doc_id"],
                    title=row["title"],
                    snippet=row["snip"] or row["text"][:160],
                    source_id=row["source_id"],
                    score=float(row["score"] or 0.0),
                )
            )
            if len(hits) >= max_results:
                break
        return hits

    def _allowed(self, doc_id: str, principal: str) -> bool:
        # A document is readable if its ACL names the principal or the public principal "all".
        # There is no superuser: gf sees a document only if acls.json lists gf for it.
        cur = self._conn.cursor()
        row = cur.execute(
            "SELECT 1 FROM acls WHERE doc_id = ? AND principal IN (?, ?) LIMIT 1",
            (doc_id, principal, PUBLIC_PRINCIPAL),
        ).fetchone()
        return row is not None

    def close(self) -> None:
        self._conn.close()
