"""
CSV formula-injection sanitization and provenance-preserving JSON/CSV export helpers.
"""

from __future__ import annotations

import csv
import io
import json
from typing import Any, Dict, Iterable, List, Optional, Sequence

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: Any) -> str:
    """Neutralizes spreadsheet formula injection (CWE-1236) by prefixing dangerous leading chars with `'`.

    Numeric ints/floats are preserved as plain strings unless negative? Wait: negative numbers
    like '-1.5' start with '-' which Excel/Calc do not treat as formulas when numeric, OR to be
    strictly safe against formula injection on arbitrary strings, only prefix non-numeric strings
    or any string starting with FORMULA_PREFIXES. Here we prefix any string starting with
    FORMULA_PREFIXES (after optional leading whitespace) so arbitrary CSV cells cannot execute formulas.
    """
    if value is None:
        return ""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    text = str(value)
    stripped = text.lstrip()
    if stripped and stripped[0] in FORMULA_PREFIXES:
        return f"'{text}"
    return text


def export_sanitized_csv(rows: Iterable[Dict[str, Any]], fieldnames: Optional[Sequence[str]] = None) -> str:
    """Serializes rows to CSV with every cell sanitized against formula injection."""
    row_list: List[Dict[str, Any]] = list(rows)
    if fieldnames is None:
        keys: List[str] = []
        seen = set()
        for row in row_list:
            for k in row.keys():
                if k not in seen:
                    seen.add(k)
                    keys.append(k)
        fieldnames = keys

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(fieldnames), extrasaction="ignore")
    writer.writeheader()
    for row in row_list:
        writer.writerow({k: sanitize_csv_cell(row.get(k, "")) for k in fieldnames})
    return buf.getvalue()


def build_provenance_json_export(
    payload: Dict[str, Any],
    provenance: Dict[str, Any],
    limitations: Optional[List[str]] = None,
) -> str:
    """Builds a structured JSON export preserving scientific provenance, uncertainty, and limitations."""
    bundle = {
        "schema_version": "proteoniq-export-2.0",
        "provenance": provenance,
        "limitations": limitations or [
            "Automated bioinformatics output; not validated for clinical diagnostic use."
        ],
        "data": payload,
    }
    return json.dumps(bundle, indent=2, default=str)

