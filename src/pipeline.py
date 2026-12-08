"""Reproducible financial transaction ETL, audit and reporting demo (stdlib only)."""
import argparse, csv, json, random, sqlite3
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

FIELDS = ('transaction_id','transaction_date','customer_id','amount_cents','status','channel')
CHANNELS = ('UPI','CARD','BANK')

def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(fields); w.writerows(rows)

def generate(root, n=5000):
    rng = random.Random(42)
    customers = [(i, rng.choice(('Retail','SME','Enterprise'))) for i in range(1,251)]
    rows = [(i, (date(2026,1,1)+timedelta(days=rng.randrange(180))).isoformat(),
             rng.randint(1,250), rng.randint(100,100000),
             rng.choice(('SUCCESS','SUCCESS','SUCCESS','FAILED')), rng.choice(CHANNELS))
             for i in range(1,n+1)]
    rows += rows[:min(n,25)] + [(n+1,'2026-01-01',1,-100,'SUCCESS','UPI')]
    write_csv(root/'raw/customers.csv', ('customer_id','segment'), customers)
    for channel in CHANNELS:
        write_csv(root/f'raw/{channel.lower()}.csv', FIELDS, (r for r in rows if r[5]==channel))

def read_csv(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def clean_rows(rows, customers):
    valid, rejected, seen = [], [], {}
    for row in rows:
        try:
            tx, customer, amount = (int(row[k]) for k in ('transaction_id','customer_id','amount_cents'))
            day = date.fromisoformat(row['transaction_date'].strip()).isoformat()
            status, channel = row['status'].strip().upper(), row['channel'].strip().upper()
            if tx<=0 or customer not in customers or amount<=0 or status not in ('SUCCESS','FAILED') or channel not in CHANNELS:
                raise ValueError('invalid value')
            record=(tx,day,customer,amount,status,channel)
        except (ValueError, KeyError, AttributeError, TypeError):
            rejected.append(tuple(row.get(k,'') for k in FIELDS)+('INVALID',)); continue
        if tx in seen:
            if seen[tx]!=record:
                raise ValueError(f'Conflicting transaction ID {tx}; aborting publish')
            rejected.append(tuple(row.get(k,'') for k in FIELDS)+('DUPLICATE',)); continue
        seen[tx]=record; valid.append(record)
    return sorted(valid), rejected

def run(root, n=5000):
    generate(root,n)
    customers={int(r['customer_id']):r['segment'] for r in read_csv(root/'raw/customers.csv')}
    raw=[r for c in CHANNELS for r in read_csv(root/f'raw/{c.lower()}.csv')]
    clean,rejected=clean_rows(raw,customers)
    assert len(raw)==len(clean)+len(rejected)
    write_csv(root/'curated/transactions.csv',FIELDS,clean)
    write_csv(root/'curated/customers.csv',('customer_id','segment'),sorted(customers.items()))
    write_csv(root/'quarantine/rejected.csv',FIELDS+('reason',),rejected)
    with sqlite3.connect(':memory:') as db:
        db.executescript('''PRAGMA foreign_keys=ON;
        CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, segment TEXT NOT NULL);
        CREATE TABLE transactions(transaction_id INTEGER PRIMARY KEY, transaction_date TEXT NOT NULL, customer_id INTEGER REFERENCES customers(customer_id), amount_cents INTEGER CHECK(amount_cents>0), status TEXT CHECK(status IN ('SUCCESS','FAILED')), channel TEXT CHECK(channel IN ('UPI','CARD','BANK')));
        CREATE TABLE audit(transaction_id INTEGER, action TEXT);
        CREATE TRIGGER audit_insert AFTER INSERT ON transactions BEGIN INSERT INTO audit VALUES(NEW.transaction_id,'INSERT'); END;
        CREATE VIEW daily_kpi AS SELECT transaction_date,channel,COUNT(*) transaction_count,SUM(status='SUCCESS') successful_count,SUM(CASE WHEN status='SUCCESS' THEN amount_cents ELSE 0 END) successful_cents FROM transactions GROUP BY transaction_date,channel;
        CREATE VIEW segment_kpi AS SELECT c.segment,COUNT(*) transaction_count,SUM(t.status='SUCCESS') successful_count,SUM(CASE WHEN t.status='SUCCESS' THEN t.amount_cents ELSE 0 END) successful_cents FROM transactions t JOIN customers c USING(customer_id) GROUP BY c.segment;''')
        db.executemany('INSERT INTO customers VALUES (?,?)',customers.items())
        db.executemany('INSERT INTO transactions VALUES (?,?,?,?,?,?)',clean)
        audit=db.execute('SELECT COUNT(*) FROM audit').fetchone()[0]
        assert audit==len(clean)
        for view in ('daily_kpi','segment_kpi','audit'):
            q=db.execute(f'SELECT * FROM {view} ORDER BY 1,2')
            write_csv(root/f'gold/{view}.csv',[d[0] for d in q.description],q)
        total=db.execute('SELECT SUM(transaction_count),SUM(successful_count),SUM(successful_cents) FROM daily_kpi').fetchone()
        assert total[0]==len(clean)
        assert total[2]==sum(r[3] for r in clean if r[4]=='SUCCESS')
    report={'raw':len(raw),'accepted':len(clean),'rejected':len(rejected),'rejection_reasons':dict(Counter(r[-1] for r in rejected)), 'audit_rows':audit,'successful_count':total[1],'successful_cents':total[2],'reconciled':True}
    (root/'gold/quality_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,default=Path('output')); p.add_argument('--rows',type=int,default=5000); a=p.parse_args()
    if a.rows<1: p.error('--rows must be positive')
    print(json.dumps(run(a.output,a.rows),indent=2))
