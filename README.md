# Cloud Financial Data Engineering & BI Pipeline

A reproducible portfolio project for financial transaction analytics: multi-source ingestion, schema validation, normalization, deduplication, relational auditing, warehousing and BI reporting. All data is synthetic; no customer or employer data is used.

## Architecture

```mermaid
flowchart LR
    A[UPI / Card / Bank CSVs] --> B[Private AWS S3 raw zone]
    C[Customer dimension] --> B
    B --> D[Databricks / PySpark ETL]
    D --> E[Curated Parquet]
    D --> Q[Invalid row quarantine]
    E --> F[Snowflake staging and warehouse]
    F --> G[SQL views and analytics]
    G --> H[Power BI]
    A --> I[Local Python / SQLite demo]
    C --> I
    I --> J[Audit trigger and BI-ready CSVs]
    I --> K[Standalone HTML dashboard]
```

## Run locally (Python 3.10+; no packages required)

```bash
python3 -m unittest discover -s tests -v
python3 src/pipeline.py
python3 src/dashboard.py
```

Open `output/dashboard.html` in a browser. The ZIP includes a pre-generated demonstration dashboard and outputs. The Git repository can regenerate them locally. Use `--rows 100000` to generate a larger dataset; actual runtime depends on hardware. The deterministic default run generates 5,026 transaction rows, accepts 5,000 unique valid transactions and quarantines 26 (25 duplicates and 1 invalid amount). All 5,000 inserts have corresponding audit records. Four local unit tests passed; see `docs/local-validation.json`.

## Project layout

| Path | Purpose |
|---|---|
| `src/pipeline.py` | Data generation, multi-source ETL, foreign-key validation, audit and KPI export |
| `src/dashboard.py` | Offline financial reporting dashboard |
| `databricks/transform.py` | PySpark ETL and Parquet export |
| `aws/upload.sh` | Upload to a configured private S3 bucket |
| `sql/snowflake.sql` | Staged loads and reporting views |
| `sql/advanced_analytics.sql` | CTEs, window functions and rankings |
| `sql/mysql_audit.sql` | MySQL views and trigger demonstration |
| `powerbi/measures.dax` | DAX measures for the BI report |
| `docs/deployment.md` | Cloud setup and validation runbook |
| `docs/deliverables.md` | Milestones, review criteria and interview talking points |
| `tests/` | Unit tests |

## Implementation status

The local Python/SQLite pipeline and its tests were executed successfully. PySpark, Databricks, AWS S3, Snowflake and MySQL scripts are provided for deployment, but have not been executed on those platforms. The Power BI measure file and dashboard layout are implementation instructions, not a tested PBIX file. Do not represent these as completed cloud deployment or professional experience until you run and validate them. The HTML dashboard is a separate local deliverable. The project tracker does not establish technical team leadership.
