PYTHON := .venv/bin/python

.PHONY: test verify-artifacts reproduce run

test:
	$(PYTHON) -m pytest -v

verify-artifacts:
	PYTHONPATH=. $(PYTHON) scripts/verify_research_artifacts.py

reproduce:
	PYTHONPATH=. $(PYTHON) scripts/reproduce_research.py

run:
	.venv/bin/streamlit run app.py

