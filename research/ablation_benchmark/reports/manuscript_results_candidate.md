# ProteonIQ 2.0 — Phase 14.1 Manuscript Ablation Table Candidate

**Model:** `openai/gpt-oss-120b` (`temperature=0.0`, `max_tokens=1024`, `attempts_used=128 <= 160`)  
**Sample Size:** Exploratory pilot (`n=4..6` paired questions per condition; rate-limited by Groq free-tier TPM).

| Configuration | N | Rule F1 | Hypothesis Accuracy | Atomic Unsupported Claims (%) | Accuracy Proxy (1–5) | Human Clarity (1–5) | Learning Gain | End-to-End Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0 (Full ProteonIQ)** | 6 | 1.0000 | 1.0000 | 33.33% | 2.333 | NE | NE | 1.0294 |
| **A1 (No Symbolic Reasoning)** | 6 | NA | NA | 83.33% | 1.667 | NE | NE | 0.8163 |
| **A2 (No Knowledge Graph)** | 6 | 1.0000 | 1.0000 | 30.00% | 2.333 | NE | NE | 1.0114 |
| **A3 (No LLM)** | 6 | 1.0000 | 1.0000 | 0.00% | 3.667 | NE | NE | 0.0005 |
| **A4 (No Persona Adaptation)** | 6 | 1.0000 | 1.0000 | 50.00% | 2.000 | NE | NE | 1.1359 |
| **A5 (No Inference Trace)** | 6 | 1.0000 | 1.0000 | 20.00% | 2.667 | NE | NE | 1.3525 |
| **A6 (No Backward Chaining)** | 5 | 1.0000 | NA | 42.86% | 1.800 | NE | NE | 0.8609 |
| **A7 (Standalone LLM)** | 4 | NA | NA | 0.00% | 3.000 | NE | NE | 1.1595 |

*Legend: `NA` = structurally not applicable; `NE` = not evaluated (requires genuine human participant study).*
