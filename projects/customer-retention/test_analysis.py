"""Contracts for window boundaries, model isolation and commercial arithmetic."""
import sqlite3
import unittest

import numpy as np
import pandas as pd

from analysis import ROOT, economics, evaluate, interval, predict, select, snapshots


class RetentionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily = pd.read_csv(ROOT / 'data/daily.csv')
        cls.fit, cls.validation, cls.test = snapshots(cls.daily)

    def test_boundary_and_return(self):
        db = sqlite3.connect(':memory:')
        db.execute('CREATE TABLE daily(customer, day, orders, net_pence)')
        db.executemany('INSERT INTO daily VALUES (?,?,?,?)', [
            (1, '2011-06-02', 1, 1000), (1, '2011-09-10', 0, -1000),
            (1, '2011-12-09', 1, 3000), (2, '2011-09-09', 1, 2500),
            (2, '2011-09-10', 1, 1500), (3, '2011-06-01', 1, 2500)])
        rows = pd.read_sql_query((ROOT / 'snapshots.sql').read_text(encoding='utf-8'), db)
        db.close()
        final = rows[rows.stage == 'test']
        self.assertEqual(final.customer.tolist(), [1, 2])
        self.assertEqual(final.recency.tolist(), [100, 1])
        self.assertEqual(final.lapse.tolist(), [1, 0])
        self.assertEqual(final.next_gbp.tolist(), [-10, 15])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            snapshots(pd.concat([self.daily, self.daily.iloc[:1]]))

    def test_model_selection(self):
        _, risk, value = select(self.fit, self.validation)
        self.assertEqual((risk, value), (5, 'run_rate'))
        train = pd.concat([self.fit, self.validation])
        scores = predict(train, self.test, risk)
        self.assertEqual(len(scores), 2044)
        self.assertTrue(scores.risk.between(0, 1).all())
        self.assertEqual(sum((scores.risk >= .5) & (scores.prior_gbp >= 250)), 322)
        self.assertAlmostEqual(evaluate(scores)['brier'], .211916, places=6)

    def test_future_blind(self):
        changed = self.validation.assign(next_gbp=9999, lapse=0)
        for model in ['run_rate', 5, 'pooled']:
            before, after = (predict(self.fit, frame, model) for frame in [self.validation, changed])
            for name in ['risk', 'sales_estimate']:
                np.testing.assert_equal(before[name].values, after[name].values)

    def test_economics(self):
        self.assertAlmostEqual(economics(322)['break_even'], .05)
        self.assertEqual(economics(322, lift=.05)['incremental_gbp'], 0)
        self.assertEqual(economics(322)['incremental_gbp'], -483)
        with self.assertRaises(ValueError):
            economics(322, margin=0)

    def test_bootstrap(self):
        low, high = interval(self.test.lapse)
        self.assertLess(low, self.test.lapse.mean())
        self.assertGreater(high, self.test.lapse.mean())


if __name__ == '__main__':
    unittest.main()
