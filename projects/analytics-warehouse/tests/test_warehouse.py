"""PostgreSQL integration tests. Fixtures always roll back and never truncate tables."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import psycopg

from pipeline import connect, load, sql, COLUMNS


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "batch.csv"
        self.db = self.enterContext(connect())
        self.enterContext(self.db.transaction(force_rollback=True))
        self.db.execute(sql("schema"))

    def submit(self, *lines):
        self.path.write_text(",".join(COLUMNS) + "\n" + "".join(x + "\n" for x in lines))
        return load(self.db, self.path)

    def one(self, query):
        return self.db.execute(query).fetchone()

    @staticmethod
    def job(revision=1, cost=70, credit=15, target=120):
        return f"TEST-ROLLBACK,{revision},2025-02-01,Fixture,Core,{target},150,100,{cost},{credit}"

    def test_exact_replay_and_repackaging(self):
        self.submit(self.job())
        self.assertEqual(self.submit(self.job()), "already loaded")
        self.assertIn("0 new revisions", self.submit(self.job(cost="70.00")))

    def test_newest_revision_even_if_arrival_is_out_of_order(self):
        self.submit(self.job(3, 72), self.job(1, 79))
        self.assertIn("0 changed facts", self.submit(self.job(2, 80)))
        self.assertEqual(self.one("SELECT revision,direct_cost FROM dw.fact_job "
                                  "WHERE job_id='TEST-ROLLBACK'"), (3, 72))

    def test_conflicting_history_rejects_entire_file(self):
        self.submit(self.job(), self.job(2))
        with self.assertRaises(psycopg.errors.RaiseException):
            self.submit(self.job(1, 99), self.job(3))
        self.assertEqual(self.one("SELECT count(*) FROM landing.job "
                                  "WHERE job_id='TEST-ROLLBACK'"), (2,))

    def test_bad_files_leave_no_manifest(self):
        before = self.one("SELECT count(*) FROM landing.batch")
        for records in [(), (self.job(credit=150),), (self.job(), self.job())]:
            with self.assertRaises(psycopg.IntegrityError):
                self.submit(*records)
        self.assertEqual(before, self.one("SELECT count(*) FROM landing.batch"))

    def test_target_change_and_mart_math(self):
        self.submit(self.job())
        self.submit(self.job(2, cost=73, credit=0, target=180))
        self.assertEqual(self.one("SELECT jobs,late_jobs,contribution FROM mart.monthly_service "
                                  "WHERE branch='Fixture'"), (1, 0, 27))

    def test_verifier_detects_fact_drift(self):
        self.submit(self.job())
        self.db.execute("UPDATE dw.fact_job SET direct_cost=1 WHERE job_id='TEST-ROLLBACK'")
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.db.transaction():
                self.db.execute(sql("verify"))


if __name__ == "__main__":
    unittest.main()
