# -*- coding: utf-8 -*-
"""
执行 sql/ 目录下的所有 SQL 查询，结果导出到 report/tables/sql/。
用法：.venv/bin/python scripts/run_sql.py
"""
import sqlite3
import pandas as pd
from pathlib import Path

DB = "data/diamonds.db"
SQL_DIR = Path("sql")
OUT_DIR = Path("report/tables/sql")
OUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB)

for sql_file in sorted(SQL_DIR.glob("*.sql")):
    query = sql_file.read_text(encoding="utf-8")
    df = pd.read_sql_query(query, conn)
    out = OUT_DIR / f"{sql_file.stem}.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    print(f"\n=== {sql_file.name} （{len(df)} 行）===")
    print(df.to_string(index=False))

conn.close()
print("\nSQL 结果已导出到", OUT_DIR)
