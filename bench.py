"""起動時間と読み込まれるモジュール数を計測する"""
import os
import platform
import statistics
import subprocess
import sys
import time

WARMUP = 5
RUNS = 50
PY = sys.executable

VARIANTS = {
    "baseline (python -c pass)": ([PY, "-c", "pass"], None),
    "eager": ([PY, "app_eager.py"], None),
    "lazy keyword": ([PY, "app_lazy.py"], None),
    "eager + -X lazy_imports=all": ([PY, "-X", "lazy_imports=all", "app_eager.py"], None),
}
COMMANDS = {"--version": ["--version"], "report": ["report"]}


def run(cmd):
    t = time.perf_counter()
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return (time.perf_counter() - t) * 1000


def count_modules(cmd):
    """-X importtime の出力行数 = 実際に import されたモジュール数"""
    cmd = [cmd[0], "-X", "importtime", *cmd[1:]]
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, check=True)
    lines = [l for l in r.stderr.splitlines() if l.startswith("import time:") and "self [us]" not in l]
    return len(lines)


def main():
    print(f"python: {sys.version.split()[0]}  platform: {platform.platform()}  cpus: {os.cpu_count()}")
    print(f"warmup={WARMUP} runs={RUNS}\n")
    print("| command | variant | mean (ms) | median (ms) | stdev (ms) | min (ms) | modules |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for cname, cargs in COMMANDS.items():
        for vname, (base, _) in VARIANTS.items():
            cmd = base if vname.startswith("baseline") else [*base, *cargs]
            for _ in range(WARMUP):
                run(cmd)
            xs = [run(cmd) for _ in range(RUNS)]
            print(f"| {cname} | {vname} | {statistics.mean(xs):.1f} | {statistics.median(xs):.1f} "
                  f"| {statistics.stdev(xs):.1f} | {min(xs):.1f} | {count_modules(cmd)} |")


if __name__ == "__main__":
    main()
