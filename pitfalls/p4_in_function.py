"""落とし穴4: 関数の中では lazy を使えない"""
def main():
    lazy import json
    return json
