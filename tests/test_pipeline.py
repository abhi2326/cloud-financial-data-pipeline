import tempfile, unittest
from pathlib import Path
from src.pipeline import run, clean_rows

class PipelineTest(unittest.TestCase):
    def test_reconciliation(self):
        with tempfile.TemporaryDirectory() as d:
            report=run(Path(d),100)
            self.assertEqual(report['raw'],126)
            self.assertEqual(report['accepted'],100)
            self.assertEqual(report['audit_rows'],100)
            self.assertEqual(report['rejection_reasons'],{'DUPLICATE':25,'INVALID':1})
            self.assertTrue(report['reconciled'])
    def test_normalization(self):
        r=dict(transaction_id='1',customer_id='1',amount_cents='100',transaction_date='2026-01-01',status=' success ',channel='upi')
        valid,bad=clean_rows([r,r],{1:'Retail'})
        self.assertEqual(valid,[(1,'2026-01-01',1,100,'SUCCESS','UPI')]); self.assertEqual(bad[0][-1],'DUPLICATE')
    def test_conflicting_id_fails(self):
        r=dict(transaction_id='1',customer_id='1',amount_cents='100',transaction_date='2026-01-01',status='SUCCESS',channel='UPI')
        with self.assertRaises(ValueError): clean_rows([r,dict(r,amount_cents='200')],{1:'Retail'})
    def test_bad_date_and_unknown_customer(self):
        r=dict(transaction_id='1',customer_id='9',amount_cents='100',transaction_date='bad',status='SUCCESS',channel='UPI')
        self.assertEqual(clean_rows([r],{1:'Retail'})[1][0][-1],'INVALID')
