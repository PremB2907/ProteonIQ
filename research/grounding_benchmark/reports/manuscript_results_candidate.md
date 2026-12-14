# ProteonIQ 2.0 — Phase 13.1 Manuscript Grounding Results Candidate

**Model:** `openai/gpt-oss-120b` (Groq API, `temperature=0.0`, `max_tokens=256`)  
**Dataset:** `n=20` paired biomedical questions (`60` genuine API requests; `0` fabricated responses).

| Condition | N | Unsupported Claims / Responses (%) | Accuracy (1–5 Proxy) | Required Claim Coverage | Citation Authenticity | Mean Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G0 (Standalone)** | 20 | 80.0% | 1.80 | 0.2000 | N/A | 837.7 |
| **G1 (Retrieved Context)** | 20 | 65.0% | 2.40 | 0.3500 | 1.0000 | 812.1 |
| **G2 (Retrieved + Symbolic Trace)** | 20 | 60.0% | 2.40 | 0.3500 | 1.0000 | 870.0 |

*Note: Accuracy (1–5) is an automated deterministic proxy rubric, not independent human expert rating.*

