# -*- coding: utf-8 -*-
"""
执行 sql/multi/ 目录下的多表 SQL 查询，结果导出到 report/tables/sql/multi/。
同时把三表 JOIN 后的订单行宽表导出为 data/ecommerce_wide.csv，供 Tableau / Looker Studio /
Power BI 直接导入。

用法：.venv/bin/python scripts/run_multi_sql.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

DB = "data/orders.db"
SQL_DIR = Path("sql/multi")
OUT_DIR = Path("report/tables/sql/multi")
WIDE_CSV = "data/ecommerce_wide.csv"
OUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB)

for sql_file in sorted(SQL_DIR.glob("*.sql")):
    query = sql_file.read_text(encoding="utf-8")
    df = pd.read_sql_query(query, conn)
    out = OUT_DIR / f"{sql_file.stem}.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    print(f"=== {sql_file.name} （{len(df)} 行）===")
    print(df.head(8).to_string(index=False))
    print()

# 导出 BI 宽表（完成订单的三表 JOIN 明细）
wide = pd.read_sql_query(
    (SQL_DIR / "m01_order_join.sql").read_text(encoding="utf-8"), conn
)
wide.to_csv(WIDE_CSV, index=False, encoding="utf-8")
print(f"BI 宽表已导出：{WIDE_CSV}（{len(wide)} 行 × {wide.shape[1]} 列）")

conn.close()
