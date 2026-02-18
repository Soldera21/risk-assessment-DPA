# DPA Risk Assessment Project

Interactive Streamlit lab that guides students through a side-by-side comparison of the NIST 800-30 and OpenFAIR frameworks using a common risk scenario.

## Quickstart

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard.py
```

## Repository Layout

- `dashboard.py` – Streamlit entry point with navigation between chapters.
- `chapters/pages/` – Streamlit page modules for the scenario walkthrough, NIST analysis and results.
- `chapters/openfair/` – OpenFAIR analytical helpers used by the quantitative exercise.
- `utils/` – Shared helpers (session state, scenario loading, risk matrix visuals).
- `images/` – Static assets referenced by the Streamlit pages.

## Workflow

1. Fill the scenario file `scenario.json` that will be loaded.
2. Complete the NIST 800-30 qualitative assessment to capture risk ratings.
3. Run the OpenFAIR modules to quantify the same scenario with Monte Carlo simulation.
4. Compare outcomes and capture reflections on the results page.

