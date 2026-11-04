"""落とし穴3: よくある optional import パターンに lazy は付けられない"""
try:
    lazy import ujson as json
except ImportError:
    import json
