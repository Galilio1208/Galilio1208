"""Airflow 3 orchestration for a mounted checkout and an immutable file inbox."""
from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, task


@dag(
    dag_id="field_service_daily",
    schedule="15 5 * * *",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["warehouse", "field-service"],
)
def field_service():
    @task
    def run_step(step):
        import os
        import subprocess
        import sys
        from pathlib import Path

        root = Path(os.environ["WAREHOUSE_ROOT"])
        cmd = [sys.executable, str(root / "pipeline.py"), step]
        if step == "load":
            cmd.extend(["--inbox", os.environ["WAREHOUSE_INBOX"]])
        subprocess.run(cmd, check=True, timeout=1800)

    ingest = run_step.override(task_id="load_revisions")("load")
    verify = run_step.override(task_id="reconcile_marts")("check")
    ingest >> verify


daily = field_service()
