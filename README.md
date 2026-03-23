# EPR Data Migration Quality Monitor

**Proof-of-concept for: Data Engineer — Chesterfield Royal Hospital NHS Foundation Trust / Derbyshire Support and Facilities Services Ltd**

A Streamlit dashboard demonstrating NHS EPR data migration pipeline validation, HL7/FHIR-aligned data extraction, ETL quality checks, reconciliation reporting, and DSPT-compliant audit trail generation.

## What It Demonstrates

| Feature | Relevance to Role |
|---------|------------------|
| ETL pipeline simulation | Data migration strategy and execution |
| HL7 / FHIR resource tracking | Clinical system integration standards |
| SNOMED CT / ICD-10 data validation | Clinical coding standards (dm+d, SNOMED CT) |
| Reconciliation reporting | Data integrity verification between source and target |
| DSPT-compliant audit trail | NHS information governance and UK GDPR compliance |
| Source system pass/fail analysis | Legacy data cleansing and quality assurance |

## Tech Stack

- **Python** — data pipeline logic and ETL simulation
- **Streamlit** — self-service analytics dashboard
- **Pandas** — data transformation and reconciliation
- **Plotly** — interactive data quality visualisations

## Run Locally

```bash
pip install -r requirements.txt
cd POC_Project
streamlit run app.py
```

## Run Tests

```bash
pytest tests/ -v
```

## Author

Pallavi Dasaraju | [GitHub](https://github.com/pallavidasaraju) | [LinkedIn](https://www.linkedin.com/in/pallavi-dasaraju-4442a73b6/)
