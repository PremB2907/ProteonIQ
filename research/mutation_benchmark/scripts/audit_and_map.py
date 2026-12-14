"""
Audits the 160 existing ClinVar variants in knowledge_base/entities/variants.json
and attempts genuine protein-level mapping against knowledge_base/entities/proteins.json.
"""

import csv
import json
import re
from collections import Counter
from pathlib import Path
from backend.variants.physicochemical import AA3_TO_1

KB_DIR = Path("knowledge_base")
AUDIT_DIR = Path("research/mutation_benchmark/audit")
RES_DIR = Path("research/mutation_benchmark/results")
AUDIT_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR.mkdir(parents=True, exist_ok=True)

P_HGVS_RE = re.compile(r"\(p\.([A-Za-z]{3})(\d+)([A-Za-z]{3}|Ter|\*)\)")

with open(KB_DIR / "entities" / "proteins.json", encoding="utf-8") as f:
    proteins = {p["symbol"].upper(): p for p in json.load(f)}

with open(KB_DIR / "entities" / "variants.json", encoding="utf-8") as f:
    variants = json.load(f)

inv_rows = []
map_rows = []
map_counts = Counter()
conseq_counts = Counter()

for v in variants:
    vid = v["clinvar_id"]
    sym = v["gene_symbol"].upper()
    title = v.get("title", "")
    sig = v.get("clinical_significance", "Not provided")
    m = P_HGVS_RE.search(title)
    if not m:
        conseq = "NON_MISSENSE_OR_UNKNOWN"
        m_status = "INSUFFICIENT_METADATA"
        wt1 = mut1 = pos = ""
    else:
        wt3, pos_str, mut3 = m.group(1).upper(), m.group(2), m.group(3).upper()
        pos = int(pos_str)
        if mut3 in ("TER", "*"):
            conseq = "NONSENSE"
            m_status = "UNSUPPORTED_CONSEQUENCE"
            wt1, mut1 = AA3_TO_1.get(wt3, "?"), "*"
        elif wt3 not in AA3_TO_1 or mut3 not in AA3_TO_1:
            conseq = "OTHER"
            m_status = "UNSUPPORTED_CONSEQUENCE"
            wt1, mut1 = wt3, mut3
        else:
            wt1, mut1 = AA3_TO_1[wt3], AA3_TO_1[mut3]
            conseq = "SYNONYMOUS" if wt1 == mut1 else "MISSENSE"
            if conseq != "MISSENSE":
                m_status = "UNSUPPORTED_CONSEQUENCE"
            else:
                prot = proteins.get(sym)
                if not prot or not prot.get("sequence"):
                    m_status = "UNMAPPED"
                elif pos < 1 or pos > len(prot["sequence"]):
                    m_status = "REFERENCE_MISMATCH"
                elif prot["sequence"][pos - 1].upper() != wt1:
                    m_status = "REFERENCE_MISMATCH"
                else:
                    m_status = "VERIFIED"

    conseq_counts[conseq] += 1
    map_counts[m_status] += 1
    inv_rows.append({
        "clinvar_id": vid, "accession": v.get("accession", ""), "gene_symbol": sym,
        "clinical_significance": sig, "consequence": conseq, "title": title,
    })
    map_rows.append({
        "clinvar_id": vid, "gene_symbol": sym, "wt_aa": wt1, "position": pos,
        "mut_aa": mut1, "consequence": conseq, "mapping_status": m_status,
    })

with open(AUDIT_DIR / "existing_variant_inventory.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(inv_rows[0].keys()))
    w.writeheader()
    w.writerows(inv_rows)

with open(RES_DIR / "development_mapping_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(map_rows[0].keys()))
    w.writeheader()
    w.writerows(map_rows)

summary = {
    "total_variants": len(variants),
    "consequence_distribution": dict(conseq_counts),
    "mapping_status_distribution": dict(map_counts),
}
with open(RES_DIR / "development_mapping_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print(json.dumps(summary, indent=2))

