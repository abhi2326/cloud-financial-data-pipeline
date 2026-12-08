# Deployment runbook

## AWS S3
Create a dedicated private bucket, enable block public access and encryption, grant least-privilege access to the Databricks compute identity, and configure AWS CLI authentication without committing credentials. Run `BUCKET=your-private-bucket bash aws/upload.sh` after generating the local dataset. Configure lifecycle rules and delete unused resources after testing.

## Databricks / PySpark
Use a configured Databricks cluster or job with Spark and authorized S3 access. Upload `databricks/transform.py` as a Python task. Set parameters `--raw s3://YOUR_BUCKET/raw --output s3://YOUR_BUCKET/curated`. For Unity Catalog use authorized external locations or volumes as appropriate. Run the job, inspect the Parquet files and compare its counts with the local quality report. The script fails on conflicting transaction IDs; exact duplicates are counted and invalid records are written separately. The included customer dimension has unique customer IDs; verify that invariant for external datasets. For a local Spark trial, install compatible PySpark and Java, then run `spark-submit databricks/transform.py --raw output/raw --output output/spark`.

## Snowflake
Use a dedicated demo database/schema and a small auto-suspending warehouse. Set up a storage integration and two external stages, `TRANSACTION_STAGE` and `CUSTOMER_STAGE`, pointing to the corresponding Parquet directories. Execute the staging section of `sql/snowflake.sql`, verify the row and distinct-ID counts, customer uniqueness, invalid-row query and integer-cent totals; only then execute the publication statements. Do not run in a production schema: the script replaces demo tables. Run `sql/advanced_analytics.sql` to inspect trends and channel ranking. The trailing 7-row window measures observed reporting dates, not calendar days; use a date spine for calendar windows.

## MySQL
Run `sql/mysql_audit.sql` in a new demo schema (MySQL 8+). The script inserts one example transaction. Inspect the audit table and view. This demonstrates triggers separately because Snowflake does not use conventional MySQL row triggers. Do not rerun without resetting the demo schema.

## Power BI
On Power BI Desktop (Windows), import `output/gold/daily_kpi.csv` and `segment_kpi.csv`, or connect to the validated Snowflake views. Use the measures from `powerbi/measures.dax` and configure cards for volume, successful value and weighted success rate, a date trend and a channel comparison. Use `transaction_date` as a Date type. Reconcile totals against `quality_report.json`. Save your own PBIX and screenshots after validation. On macOS use the included HTML dashboard or access an authorized Windows environment.

## Evidence and costs
Record actual run IDs, counts, screenshots and discrepancies for each service. Never commit passwords, private keys, account identifiers or real transaction data. Suspend warehouses and clusters and delete test resources when finished; cloud services may incur charges.
