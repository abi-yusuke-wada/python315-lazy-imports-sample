"""3.14 以前でも動かしたい場合: __lazy_modules__ を使う版"""
__lazy_modules__ = ["requests", "asyncio", "rich.console", "rich.table"]

import argparse
import asyncio
import requests
from rich.console import Console

print(type(globals()["requests"]).__name__, type(globals()["Console"]).__name__)
