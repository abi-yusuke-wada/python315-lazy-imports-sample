python: 3.15.2  platform: Linux-6.18.54.1-microsoft-standard-WSL2-x86_64-with-glibc2.41  cpus: 12
warmup=5 runs=50

| command | variant | mean (ms) | median (ms) | stdev (ms) | min (ms) | modules |
|---|---|---:|---:|---:|---:|---:|
| --version | baseline (python -c pass) | 9.8 | 9.6 | 0.8 | 8.6 | 26 |
| --version | eager | 232.3 | 206.7 | 62.5 | 157.3 | 375 |
| --version | lazy keyword | 41.2 | 38.7 | 8.6 | 34.0 | 68 |
| --version | eager + -X lazy_imports=all | 38.9 | 36.1 | 8.5 | 33.3 | 61 |
| report | baseline (python -c pass) | 10.4 | 10.0 | 1.2 | 8.7 | 26 |
| report | eager | 189.2 | 183.9 | 38.5 | 148.0 | 375 |
| report | lazy keyword | 63.1 | 61.8 | 5.5 | 55.0 | 147 |
| report | eager + -X lazy_imports=all | 54.5 | 54.5 | 4.4 | 47.1 | 117 |
