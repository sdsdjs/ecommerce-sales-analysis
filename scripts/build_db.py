# -*- coding: utf-8 -*-
"""
把清洗后的真实数据导入 SQLite，供 SQL 分析查询使用。
输入：data/diamonds_clean.csv
输出：data/diamonds.db（表 diamonds）
"""
import sqlite3
import pandas as pd

CSV = "data/diamonds_clean.csv"
DB = "data/diamonds.db"

df = pd.read_csv(CSV)
conn = sqlite3.connect(DB)
df.to_sql("diamonds", conn, if_exists="replace", index=False)

n = pd.read_sql_query("SELECT COUNT(*) AS n FROM diamonds", conn).iloc[0, 0]
print(f"已导入 {n} 行到 {DB}（表 diamonds）")
conn.close()
