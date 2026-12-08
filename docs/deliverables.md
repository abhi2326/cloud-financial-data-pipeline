# Project delivery plan

| Milestone | Acceptance criteria | Status |
|---|---|---|
| Local ingestion | Three channel feeds plus customer dimension | Tested |
| ETL and data quality | Reconcile raw, valid, invalid and duplicate counts | Tested locally |
| SQL integrity | Unique IDs, audit inserts, dimension join | Tested with SQLite |
| Dashboard | KPI totals tie to quality report | Local HTML generated |
| Cloud storage | Private S3 prefix accessible only to authorized roles | Requires deployment |
| Distributed processing | Spark Parquet outputs reconcile with local data | Requires deployment |
| Data warehouse | Snowflake counts and SQL views reconcile | Requires deployment |
| MySQL and Power BI | Trigger works and dashboard measures reconcile | Requires deployment |

For collaborative work, assign milestone owners, review pull requests, record blockers and obtain acceptance sign-off. Only describe technical team leadership if you have actually led contributors.

## Interview topics
- Why transaction amounts use integer cents rather than floating-point arithmetic.
- Why exact duplicates can be discarded but conflicting IDs should block publication.
- How raw, curated and reporting layers separate concerns.
- How customer dimensions support segment-level reporting.
- Why aggregate success rate is calculated as total successes divided by total transactions, not an average of percentages.
- How SQL views, triggers, CTEs and window functions address distinct needs.
- How staging, reconciliation and least-privilege access reduce deployment risks.
