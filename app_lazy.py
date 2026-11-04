"""app_eager.py と同じ CLI。重い依存だけ `lazy` を付けた版（Python 3.15+）"""
import argparse
lazy import asyncio
lazy import json
lazy import sqlite3
lazy from decimal import Decimal
lazy from email.message import EmailMessage
lazy import xml.etree.ElementTree as ET

lazy import requests
lazy from rich.console import Console
lazy from rich.table import Table

VERSION = "1.0.0"


def cmd_report(args):
    db = sqlite3.connect(":memory:")
    db.execute("create table sales(item text, price text)")
    db.executemany("insert into sales values (?, ?)",
                   [("coffee", "450"), ("cake", "520.5")])
    table = Table(title="sales")
    table.add_column("item")
    table.add_column("price")
    total = Decimal(0)
    for item, price in db.execute("select * from sales"):
        table.add_row(item, price)
        total += Decimal(price)
    Console().print(table)
    print(json.dumps({"total": str(total)}))


def cmd_fetch(args):
    print(requests.get(args.url, timeout=5).status_code)


def main():
    parser = argparse.ArgumentParser(prog="app")
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(required=True)
    sub.add_parser("report").set_defaults(func=cmd_report)
    p = sub.add_parser("fetch")
    p.add_argument("url")
    p.set_defaults(func=cmd_fetch)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
