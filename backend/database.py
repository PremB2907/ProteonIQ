"""
ProteonIQ - SQLite Database Manager for Caching & History
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional, List

DB_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DB_DIR / "proteoniq.db"


class DatabaseManager:
    """Manages SQLite database for local caching of UniProt & AlphaFold data, search history, and settings."""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._ensure_dir()
        self._init_tables()

    def _ensure_dir(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_tables(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Table 1: Protein Cache
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS protein_cache (
                    uniprot_id TEXT PRIMARY KEY,
                    symbol TEXT,
                    data_json TEXT NOT NULL,
                    validation_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # Idempotent migration for existing databases lacking validation_status
            cols = [row[1] for row in cursor.execute("PRAGMA table_info(protein_cache)").fetchall()]
            if "validation_status" not in cols:
                cursor.execute(
                    "ALTER TABLE protein_cache ADD COLUMN validation_status TEXT NOT NULL DEFAULT 'UNVERIFIED'"
                )
            # Table 2: Search History
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    uniprot_id TEXT,
                    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # Table 3: System Settings
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def get_cached_protein(self, key: str, include_unverified: bool = False) -> Optional[Dict[str, Any]]:
        """Retrieve protein record by UniProt ID or Gene Symbol from cache. Quarantines UNVERIFIED legacy records."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if include_unverified:
                cursor.execute(
                    "SELECT data_json, validation_status FROM protein_cache WHERE uniprot_id = ? OR symbol = ?",
                    (key.upper(), key.upper()),
                )
            else:
                cursor.execute(
                    "SELECT data_json, validation_status FROM protein_cache WHERE (uniprot_id = ? OR symbol = ?) AND validation_status = 'VERIFIED'",
                    (key.upper(), key.upper()),
                )
            row = cursor.fetchone()
            if row:
                data = json.loads(row["data_json"])
                data["validation"] = row["validation_status"]
                data["availability"] = "CACHED"
                return data
        return None

    def cache_protein(
        self, uniprot_id: str, symbol: str, data: Dict[str, Any], validation_status: str = "VERIFIED"
    ) -> None:
        """Stores or updates a protein record in the SQLite cache with explicit validation status."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO protein_cache (uniprot_id, symbol, data_json, validation_status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(uniprot_id) DO UPDATE SET
                    symbol = excluded.symbol,
                    data_json = excluded.data_json,
                    validation_status = excluded.validation_status,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (uniprot_id.upper(), symbol.upper(), json.dumps(data), validation_status),
            )
            conn.commit()

    def log_search(self, query: str, uniprot_id: Optional[str] = None) -> None:
        """Logs a search query to search history."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO search_history (query, uniprot_id) VALUES (?, ?)",
                (query, uniprot_id),
            )
            conn.commit()

    def get_recent_searches(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieves recent search queries."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT query, uniprot_id, searched_at FROM search_history ORDER BY searched_at DESC LIMIT ?",
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def clear_cache(self) -> None:
        """Clears all cached protein data."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM protein_cache")
            conn.commit()


# Singleton instance
db = DatabaseManager()
