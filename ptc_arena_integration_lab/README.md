# ARENA | Manufacturing Data Integration Lab

A portfolio demonstration inspired by the PTC Technical Solutions Engineer role.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Visual theme
Both experiences use a light, clean enterprise palette with teal accents. Streamlit is explicitly configured for light mode in `.streamlit/config.toml`.

## Contents
- `app.py` — interactive Streamlit implementation lab
- `scrollytelling.html` — standalone responsive case-study page
- `requirements.txt` — dependencies

## Demo features
- Source-to-target field mapping editor
- CSV upload and deterministic data cleansing
- BOM and supplier referential-integrity checks
- Representative JSON payload workbench and mocked API response
- Simulated migration, record outcomes, and downloadable reconciliation
- Implementation delivery playbook and illustrative LOE

All customer data is synthetic. No live Arena API is called. This is an independent portfolio demo and is not affiliated with PTC. The API object structure is illustrative and should be checked against the current Arena API documentation before representing it as a production contract.
