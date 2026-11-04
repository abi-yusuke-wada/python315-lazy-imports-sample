python: 3.15.2  platform: Linux-6.18.54.1-microsoft-standard-WSL2-x86_64-with-glibc2.41  cpus: 12
warmup=5 runs=50

| command | variant | mean (ms) | median (ms) | stdev (ms) | min (ms) | modules |
|---|---|---:|---:|---:|---:|---:|
| --version | baseline (python -c pass) | 10.1 | 9.6 | 1.9 | 8.6 | 26 |
| --version | eager | 217.4 | 180.2 | 95.5 | 160.4 | 375 |
| --version | lazy keyword | 41.7 | 40.1 | 9.6 | 33.0 | 68 |
| --version | eager + -X lazy_imports=all | 41.1 | 38.2 | 9.8 | 32.1 | 61 |
| report | baseline (python -c pass) | 16.0 | 11.0 | 9.2 | 8.7 | 26 |
| report | eager | 201.2 | 185.9 | 59.7 | 147.5 | 375 |
| report | lazy keyword | 67.6 | 66.0 | 11.0 | 55.1 | 147 |
| report | eager + -X lazy_imports=all | 54.6 | 53.9 | 5.0 | 46.7 | 117 |
