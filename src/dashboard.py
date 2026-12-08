"""Generate a standalone HTML dashboard from local reconciled output."""
import csv, html, json
from collections import defaultdict
from pathlib import Path

def main(root=Path('output')):
    q=json.loads((root/'gold/quality_report.json').read_text())
    with (root/'gold/daily_kpi.csv').open() as f: rows=list(csv.DictReader(f))
    channels=defaultdict(lambda:[0,0,0]); months=defaultdict(int)
    for r in rows:
        channel=r['channel']; count=int(r['transaction_count']); successes=int(r['successful_count']); cents=int(r['successful_cents'])
        channels[channel][0]+=count; channels[channel][1]+=successes; channels[channel][2]+=cents; months[r['transaction_date'][:7]]+=cents
    assert sum(v[0] for v in channels.values())==q['accepted'] and sum(v[2] for v in channels.values())==q['successful_cents']
    def money(c): return f'{c/100:,.2f}'
    bars=''.join(f'<div class="barrow"><span>{html.escape(k)}</span><div class="track"><div class="bar" style="width:{v/max(months.values())*100:.2f}%"></div></div><b>{money(v)}</b></div>' for k,v in sorted(months.items()))
    table=''.join(f'<tr><td>{html.escape(k)}</td><td>{v[0]:,}</td><td>{v[1]/v[0]:.1%}</td><td>{money(v[2])}</td></tr>' for k,v in sorted(channels.items()))
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Financial transaction analytics</title><style>
    *{{box-sizing:border-box}}body{{font:16px system-ui;background:#eef2f6;color:#172b42;margin:0;padding:32px}}main{{max-width:1050px;margin:auto}}h1{{margin-bottom:4px}}p{{color:#53677c}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px}}.card,section{{background:white;border:1px solid #dbe3eb;border-radius:12px;padding:20px;margin-bottom:14px}}.card b{{display:block;font-size:26px;margin-top:8px}}.barrow{{display:grid;grid-template-columns:80px 1fr 120px;align-items:center;gap:10px;margin:14px 0}}.track{{background:#edf2f7;border-radius:6px}}.bar{{background:#176f83;height:18px;border-radius:6px}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:right;border-bottom:1px solid #e5ebef;padding:12px}}td:first-child,th:first-child{{text-align:left}}small{{color:#52677a}}</style><main><small>PORTFOLIO PROJECT · SYNTHETIC DATA · LOCAL DEMO</small><h1>Financial transaction analytics</h1><p>Operational performance and pipeline data quality</p><div class="cards"><div class="card">Valid transactions<b>{q['accepted']:,}</b></div><div class="card">Success rate<b>{q['successful_count']/q['accepted']:.1%}</b></div><div class="card">Successful value (units)<b>{money(q['successful_cents'])}</b></div><div class="card">Rejected rows<b>{q['rejected']:,}</b></div></div><section><h2>Monthly successful value</h2>{bars}</section><section><h2>Channel performance</h2><table><thead><tr><th>Channel</th><th>Volume</th><th>Success rate</th><th>Value (units)</th></tr></thead><tbody>{table}</tbody></table></section><section><h2>Data quality</h2><p>Raw: {q['raw']:,} · Accepted: {q['accepted']:,} · Rejected: {q['rejected']:,} · Audit rows: {q['audit_rows']:,}</p><p>Reconciliation passed. All amounts are synthetic currency units.</p></section></main></html>'''
    (root/'dashboard.html').write_text(page,encoding='utf-8')
    print('Dashboard generated:',root/'dashboard.html')
if __name__=='__main__': main()
