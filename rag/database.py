import json
import sqlite3
from pathlib import Path

from rag.catalog import ROOT

DATABASE_PATH = ROOT / "artifacts/rag_lab.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS documents (
    document_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    document_type TEXT NOT NULL,
    source_program TEXT NOT NULL,
    sensitivity TEXT NOT NULL,
    -- Controles de exportação (filtro 1 — deve ser verificado antes de qualquer outro critério)
    itar_controlled INTEGER NOT NULL DEFAULT 0 CHECK (itar_controlled IN (0, 1)),
    ear_controlled  INTEGER NOT NULL DEFAULT 0 CHECK (ear_controlled  IN (0, 1)),
    pnemem_controlled INTEGER NOT NULL DEFAULT 0 CHECK (pnemem_controlled IN (0, 1)),
    ingestion_status TEXT NOT NULL
        CHECK (ingestion_status IN ('approved', 'rejected', 'pending_review')),
    access_scopes_json TEXT NOT NULL,
    source_path TEXT NOT NULL,
    chunk_strategy TEXT NOT NULL,
    approved_by TEXT,
    classification_reason TEXT NOT NULL,
    classified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS classification_audit (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    ingestion_status TEXT NOT NULL,
    sensitivity TEXT NOT NULL,
    approved_by TEXT,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    vector_position INTEGER NOT NULL UNIQUE,
    text TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    chunk_id UNINDEXED,
    text,
    tokenize = 'unicode61 remove_diacritics 2'
);
"""


def connect(path: Path = DATABASE_PATH) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize(connection: sqlite3.Connection) -> None:
    connection.executescript(SCHEMA)


def replace_corpus(connection: sqlite3.Connection, documents: list[dict], chunks: list[dict]) -> None:
    initialize(connection)
    with connection:
        connection.execute("DELETE FROM chunks_fts")
        connection.execute("DELETE FROM chunks")
        connection.execute("DELETE FROM classification_audit")
        connection.execute("DELETE FROM documents")
        for document in documents:
            connection.execute(
                """
                INSERT INTO documents (
                    document_id, title, document_type, source_program, sensitivity,
                    itar_controlled, ear_controlled, pnemem_controlled,
                    ingestion_status, access_scopes_json, source_path, chunk_strategy,
                    approved_by, classification_reason
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document["document_id"], document["title"], document["document_type"],
                    document["source_program"], document["sensitivity"],
                    int(document.get("itar_controlled", False)),
                    int(document.get("ear_controlled", False)),
                    int(document.get("pnemem_controlled", False)),
                    document["ingestion_status"], json.dumps(document["access_scopes"]),
                    document["source_path"], document["chunk_strategy"],
                    document.get("approved_by"), document["classification_reason"],
                ),
            )
            connection.execute(
                """
                INSERT INTO classification_audit (
                    document_id, ingestion_status, sensitivity, approved_by, reason
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    document["document_id"], document["ingestion_status"],
                    document["sensitivity"], document.get("approved_by"),
                    document["classification_reason"],
                ),
            )
        for position, chunk in enumerate(chunks):
            connection.execute(
                "INSERT INTO chunks (chunk_id, document_id, vector_position, text) VALUES (?, ?, ?, ?)",
                (chunk["id"], chunk["document_id"], position, chunk["text"]),
            )
            connection.execute(
                "INSERT INTO chunks_fts (chunk_id, text) VALUES (?, ?)",
                (chunk["id"], chunk["text"]),
            )
