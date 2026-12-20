"""Apply complete job revisions in file-atomic PostgreSQL transactions."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path

import psycopg

from generate import COLUMNS, ROOT


def connect():
    return psycopg.connect(host=os.getenv("PGHOST", "127.0.0.1"),
                           port=os.getenv("PGPORT", "55432"),
                           dbname=os.getenv("PGDATABASE", "service_demo"),
                           user=os.getenv("PGUSER", "service_demo"),
                           connect_timeout=10, autocommit=True)


def sql(name):
    return (ROOT / "sql" / (name + ".sql")).read_text(encoding="utf8")


def load(db, path):
    payload = path.read_bytes()
    sha = hashlib.sha256(payload).hexdigest()
    fields = next(csv.reader(io.StringIO(payload.decode("utf8"))), [])
    if fields != COLUMNS:
        raise ValueError(f"Unexpected header in {path.name}")
    with db.transaction():
        db.execute("SELECT pg_advisory_xact_lock(68614152)")
        if db.execute("SELECT 1 FROM landing.batch WHERE sha = %s", (sha,)).fetchone():
            return "already loaded"
        db.execute("""
            CREATE TEMP TABLE incoming (LIKE landing.job INCLUDING CONSTRAINTS)
            ON COMMIT DROP;
            ALTER TABLE incoming DROP COLUMN batch_sha, ADD PRIMARY KEY(job_id, revision);
        """)
        with db.cursor() as cursor, cursor.copy(
            "COPY incoming FROM STDIN WITH (FORMAT csv, HEADER MATCH)"
        ) as bulk:
            bulk.write(payload)
        db.execute("""INSERT INTO landing.batch (sha,source_file,source_rows)
                      SELECT %s, %s, count(*) FROM incoming""", (sha, path.name))
        db.execute(sql("load"))
        rows, versions, changed = db.execute(sql("merge"), {"sha": sha}).fetchone()
        db.execute(sql("verify"))
        db.execute("DROP TABLE pg_temp.incoming")
    return f"{rows} input rows, {versions} new revisions, {changed} changed facts"


def check(db):
    db.execute(sql("verify"))
    if not db.execute("SELECT 1 FROM dw.fact_job LIMIT 1").fetchone():
        raise ValueError("No jobs available")


def export(db):
    output = ROOT / "reports"
    output.mkdir(exist_ok=True)
    with db.transaction():
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        check(db)
        for name, order in [("monthly_service", "1,2,3,4"), ("pilot_case", "credits DESC, branch")]:
            cursor = db.execute(f"SELECT * FROM mart.{name} ORDER BY {order}")
            with (output / f"{name}.csv").open("w", newline="", encoding="utf8") as target:
                writer = csv.writer(target, lineterminator="\n")
                writer.writerow(c.name for c in cursor.description)
                writer.writerows(cursor)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("setup", "load", "check", "export", "demo"))
    cli.add_argument("--inbox", type=Path, default=ROOT / "data")
    args = cli.parse_args()
    with connect() as db:
        if args.step in ("setup", "demo"):
            db.execute(sql("schema"))
        if args.step in ("load", "demo"):
            files = sorted(args.inbox.glob("*.csv"))
            if not files:
                raise ValueError("No complete CSV batches found")
            for path in files:
                print(path.name, load(db, path))
        if args.step in ("check", "demo"):
            check(db)
            print("Source, fact and mart checks passed")
        if args.step in ("export", "demo"):
            export(db)


if __name__ == "__main__":
    main()
