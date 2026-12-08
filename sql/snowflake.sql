-- Dedicated demo schema only. Configure named external stages to the two curated prefixes first.
CREATE FILE FORMAT IF NOT EXISTS txn_parquet TYPE=PARQUET;
CREATE OR REPLACE TABLE transactions_staging (transaction_id NUMBER, transaction_date DATE, customer_id NUMBER, amount_cents NUMBER, status VARCHAR, channel VARCHAR);
CREATE OR REPLACE TABLE customers_staging (customer_id NUMBER, segment VARCHAR);
COPY INTO transactions_staging FROM @TRANSACTION_STAGE FILE_FORMAT=(FORMAT_NAME=txn_parquet) MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE;
COPY INTO customers_staging FROM @CUSTOMER_STAGE FILE_FORMAT=(FORMAT_NAME=txn_parquet) MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE;
-- Verify zero duplicates, no invalid values, expected counts and totals before publishing.
SELECT COUNT(*) AS row_count, COUNT(DISTINCT transaction_id) AS unique_ids, SUM(IFF(status='SUCCESS',amount_cents,0)) AS successful_cents FROM transactions_staging;
SELECT t.* FROM transactions_staging t LEFT JOIN customers_staging c USING(customer_id) WHERE c.customer_id IS NULL OR t.amount_cents<=0 OR t.amount_cents IS NULL OR t.transaction_date IS NULL OR t.status IS NULL OR t.status NOT IN ('SUCCESS','FAILED') OR t.channel IS NULL OR t.channel NOT IN ('UPI','CARD','BANK');
-- Run following statements only after reconciliation succeeds.
CREATE OR REPLACE TABLE transactions AS SELECT * FROM transactions_staging;
CREATE OR REPLACE TABLE customers AS SELECT * FROM customers_staging;
CREATE OR REPLACE VIEW daily_kpi AS SELECT transaction_date,channel,COUNT(*) transaction_count,COUNT_IF(status='SUCCESS') successful_count,SUM(IFF(status='SUCCESS',amount_cents,0)) successful_cents FROM transactions GROUP BY transaction_date,channel;
CREATE OR REPLACE VIEW segment_kpi AS SELECT c.segment,COUNT(*) transaction_count,COUNT_IF(t.status='SUCCESS') successful_count,SUM(IFF(t.status='SUCCESS',t.amount_cents,0)) successful_cents FROM transactions t JOIN customers c USING(customer_id) GROUP BY c.segment;
