# ProteonIQ 2.0 — Phase 00.1 Environment Setup

**Date:** 2026-12-14

## 1. Python Interpreter & Virtual Environment
- **Selected Python Version:** `Python 3.11` (`/usr/bin/python3.11`) — chosen over system `3.14.4` for full wheel/dependency compatibility.
- **Virtual Environment:** `/home/prem/Prem Projects/ProteonIQ/.venv`
- **Compatibility Issues:** None encountered with `requirements.txt` on Python 3.11.

## 2. Dependency Installation & Verification
- **Command:** `/usr/bin/python3.11 -m venv .venv && .venv/bin/python -m pip install --upgrade pip && .venv/bin/pip install -r requirements.txt` (Exit code: `0`)
- **Consistency Check:** `.venv/bin/python -m pip check` -> `No broken requirements found.` (Exit code: `0`)
- **Key Installed Versions:** `streamlit==1.68.0`, `requests==2.34.2`, `plotly==7.2.0`, `networkx==3.6.1`, `pyvis==0.3.2`, `google-genai==3.9.0`, `reportlab==5.1.3`, `pandas==3.1.2`, `pydantic==2.14.4`.

## 3. Application Smoke Test
- **Command:** `.venv/bin/streamlit run app.py --server.port 8509 --server.address 127.0.0.1 --server.headless true`
- **Health Endpoint (`http://127.0.0.1:8509/_stcore/health`):** HTTP `200` (Exit code: `0`)
- **Startup Logs:** Clean startup on `127.0.0.1:8509`, no exceptions. Test process terminated cleanly after verification.

## 4. Launch Instructions
```bash
cd "/home/prem/Prem Projects/ProteonIQ"
.venv/bin/streamlit run app.py
```

