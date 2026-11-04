"""app_eager.py --version で各トップレベル import の累積時間（中央値）を出す"""
import statistics, subprocess, sys
TARGETS = ["asyncio", "json", "sqlite3", "decimal", "email.message", "xml.etree.ElementTree",
           "requests", "rich.console", "rich.table"]
RUNS = 20
data = {t: [] for t in TARGETS}
for _ in range(RUNS):
    err = subprocess.run([sys.executable, "-X", "importtime", "app_eager.py", "--version"],
                         capture_output=True, text=True).stderr
    for line in err.splitlines():
        parts = [p.strip() for p in line.removeprefix("import time:").split("|")]
        if len(parts) == 3 and parts[2] in data:
            data[parts[2]].append(int(parts[1]))
print(f"runs={RUNS} (-X importtime の cumulative, ms, 中央値)\n")
print("| module | cumulative median (ms) |\n|---|---:|")
for t, xs in sorted(data.items(), key=lambda kv: -statistics.median(kv[1])):
    print(f"| {t} | {statistics.median(xs)/1000:.1f} |")
