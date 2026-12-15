#!/usr/bin/env python3
"""Run the queries and claim checks the published docs contain.

Reads every README.md and AGENTS.md under catalog/ and runs, with DuckDB:

- each ```sql block. It fails on an error or when the last statement returns
  no rows.
- each ```python block, in a fresh interpreter. It fails on a non-zero exit.
- each claim check, an HTML comment that starts with "claim-check: <name>"
  and holds a query returning the rows that contradict a stated claim. It
  fails when the query returns any rows.

The queries live in the docs, so there is no second copy to drift. They read
the published URLs. Pass --local to read the staged files under data_dir
from catalog.publish.yaml instead, which checks a build before it uploads.

Run: python3 tests/test_doc_queries.py [--local]
Needs: duckdb (pip install duckdb)
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402

try:
    import duckdb
except ImportError:
    sys.exit("duckdb is not installed. Run: python -m pip install duckdb")

FENCE = re.compile(r"^```(sql|python)\n(.*?)^```", re.M | re.S)
CLAIM = re.compile(r"<!--\s*claim-check:\s*([\w-]+)\s*\n(.*?)-->", re.S)

parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
parser.add_argument("--local", action="store_true", help="read the staged files, not the published URLs")
args = parser.parse_args()

config = load_config()
BASE = ROOT / config["publish_dir"]
PUBLIC = config["public_base"].rstrip("/")
LOCAL = (ROOT / config["data_dir"]).resolve() if args.local else None


def localize(code: str) -> str:
    return code.replace(PUBLIC, str(LOCAL)) if LOCAL else code


def run_sql(code: str) -> tuple[bool, str]:
    # A fresh session per query, as a reader who pastes it would have. A
    # query that calls spatial functions must load the extension itself.
    con = duckdb.connect()
    con.execute("SET enable_progress_bar = false")
    rows = None
    try:
        for stmt in con.extract_statements(localize(code)):
            res = con.execute(stmt.query)
            rows = res.fetchall() if res.description else rows
    except duckdb.Error as exc:
        return False, f"{type(exc).__name__}: {exc}"
    return True, rows


def run_python(code: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", localize(code)],
            capture_output=True, text=True, cwd=tmp, timeout=600,
        )
    return proc.returncode == 0, proc.stderr.strip()[-400:]


errors: list[str] = []
counts = {"sql": 0, "python": 0, "claim": 0}
for doc in sorted(BASE.rglob("*.md")):
    if doc.name not in ("README.md", "AGENTS.md"):
        continue
    rel = doc.relative_to(BASE)
    text = doc.read_text()
    for m in FENCE.finditer(text):
        lang, code = m.group(1), m.group(2)
        line = text[: m.start()].count("\n") + 1
        counts[lang] += 1
        if lang == "sql":
            ok, rows = run_sql(code)
            if not ok:
                errors.append(f"{rel}:{line}: sql block failed: {rows}")
            elif not rows:
                errors.append(f"{rel}:{line}: sql block returned no rows")
        else:
            ok, err = run_python(code)
            if not ok:
                errors.append(f"{rel}:{line}: python block failed: {err}")
    for m in CLAIM.finditer(text):
        name, query = m.group(1), m.group(2)
        line = text[: m.start()].count("\n") + 1
        counts["claim"] += 1
        ok, rows = run_sql(query)
        if not ok:
            errors.append(f"{rel}:{line}: claim-check {name} failed: {rows}")
        elif rows:
            errors.append(f"{rel}:{line}: claim-check {name} does not hold: {rows[:3]}")

where = f"staged files in {LOCAL}" if LOCAL else PUBLIC
print(f"ran {counts['sql']} sql blocks, {counts['python']} python blocks, "
      f"{counts['claim']} claim checks against {where}")
if counts["sql"] + counts["claim"] == 0:
    errors.append("found no documented queries: the gate checked nothing")
for e in errors:
    print(f"  {e}")
if errors:
    print(f"FAIL: {len(errors)} documented queries or claims")
    raise SystemExit(1)
print("ok: every documented query runs and every claim holds")
