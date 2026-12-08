-- Run in a dedicated MySQL demo schema.
CREATE TABLE transactions (
 transaction_id BIGINT PRIMARY KEY, transaction_date DATE NOT NULL,
 customer_id BIGINT NOT NULL, amount_cents BIGINT NOT NULL CHECK(amount_cents>0),
 status VARCHAR(10), channel VARCHAR(10)
);
CREATE TABLE transaction_audit (
 audit_id BIGINT AUTO_INCREMENT PRIMARY KEY, transaction_id BIGINT,
 action_name VARCHAR(10), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TRIGGER audit_insert AFTER INSERT ON transactions FOR EACH ROW
 INSERT INTO transaction_audit(transaction_id,action_name) VALUES(NEW.transaction_id,'INSERT');
CREATE VIEW daily_kpi AS SELECT transaction_date,channel,COUNT(*) transaction_count,
 SUM(CASE WHEN status='SUCCESS' THEN amount_cents ELSE 0 END)/100.0 successful_value,
 AVG(CASE WHEN status='SUCCESS' THEN 1.0 ELSE 0.0 END) success_rate
 FROM transactions GROUP BY transaction_date,channel;
INSERT INTO transactions VALUES(1,'2026-01-01',1,12000,'SUCCESS','UPI');
SELECT * FROM transaction_audit;
SELECT * FROM daily_kpi;
