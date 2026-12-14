# -*- coding: utf-8 -*-
"""
下载 Olist 巴西电商公开数据集（8 张 CSV）到 data/olist/。
数据源为 GitHub 公开仓库镜像（经 jsDelivr CDN 代理）；文件已存在则跳过，幂等可复现。

数据集官方说明：https://www.kaggle.com/olistbr/brazilian-ecommerce
（本项目不内置 61MB 的 geolocation 坐标表，本次分析用不到。）

用法：.venv/bin/python scripts/fetch_olist_data.py
"""
import urllib.request
from pathlib import Path

BASE = "https://fastly.jsdelivr.net/gh/liangdabiao/claude-data-analysis-ultra-main@main/data_storage"
OUT_DIR = Path("data/olist")
FILES = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "product_category_name_translation.csv",
]

OUT_DIR.mkdir(parents=True, exist_ok=True)

for name in FILES:
    dst = OUT_DIR / name
    if dst.exists() and dst.stat().st_size > 0:
        print(f"已存在，跳过：{name}（{dst.stat().st_size} 字节）")
        continue
    url = f"{BASE}/{name}"
    print(f"下载：{name} ...")
    urllib.request.urlretrieve(url, dst)
    print(f"  完成：{dst.stat().st_size} 字节")

print("\n全部就绪：", str(OUT_DIR))
