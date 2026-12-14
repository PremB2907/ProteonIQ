import json
import sqlite3
from backend.database import DatabaseManager


def test_database_quarantine_and_preservation(tmp_path):
    db_file = tmp_path / "test.db"
    # Simulate legacy DB without validation_status column
    conn = sqlite3.connect(db_file)
    conn.execute("CREATE TABLE protein_cache (uniprot_id TEXT PRIMARY KEY, symbol TEXT, data_json TEXT NOT NULL, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    conn.execute("INSERT INTO protein_cache (uniprot_id, symbol, data_json) VALUES ('P04637', 'TP53', ?)", (json.dumps({"uniprot_id": "P04637"}),))
    conn.execute("CREATE TABLE search_history (id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT NOT NULL, uniprot_id TEXT, searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    conn.execute("INSERT INTO search_history (query, uniprot_id) VALUES ('TP53', 'P04637')")
    conn.commit()
    conn.close()

    mgr = DatabaseManager(db_path=db_file)
    # Legacy record should be quarantined (not returned by default)
    assert mgr.get_cached_protein("P04637") is None
    # Search history preserved
    assert len(mgr.get_recent_searches()) == 1

    # Verified cache write & retrieval
    mgr.cache_protein("P00533", "EGFR", {"uniprot_id": "P00533"}, validation_status="VERIFIED")
    cached = mgr.get_cached_protein("P00533")
    assert cached is not None
    assert cached["availability"] == "CACHED"
    assert cached["validation"] == "VERIFIED"

