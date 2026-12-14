# 検証ログ: Python 3.15 Lazy Imports（PEP 810）

実行日: 2026-11-04

## 実行環境

| 項目 | 値 |
|------|----|
| ホスト | Ubuntu 22.04.5 LTS on WSL2（Linux 6.18.54.1-microsoft-standard-WSL2, x86_64）, 12 CPU, メモリ 9GB |
| Docker | 29.6.1 |
| コンテナ | `python:3.15.2-slim`（Debian 13.7） |
| Python | 3.15.2 (main, Oct 28 2026, 01:58:57) [GCC 14.2.0] |
| 比較用 | `python:3.14-slim`（Python 3.14.10） |
| ライブラリ | requests 2.34.2 / rich 15.0.0（全体は `requirements.txt`） |

## 動作確認（最小コード）

`lazy import json` の直後は `sys.modules` に入っておらず、名前の型は `lazy_import` だった。使った後は `module` に変わる。

```
mode: normal
json in sys.modules before use: False
type before: <class 'lazy_import'>
json in sys.modules after use: True
type after: <class 'module'>
True        # hasattr(types, "LazyImportType")
```

## 問い1・2: 起動時間（`python bench.py`）

- 計測方法: `subprocess.run` で毎回新しいプロセスを起動し、wall time を計測した。ウォームアップ 5 回、本計測 50 回。
- modules 列: `-X importtime` が出力した import 行の数（ヘッダ行を除く）。
- 生ログ: `results/bench-run1.md`, `results/bench-run2.md`

### run 1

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

### run 2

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

※ "baseline" はサブコマンドの引数を付けずに `python -c pass` を実行しているので、両方の表で同じものを計測している。

### 重い import の内訳（`python importtime_top.py`、eager の `--version`、20回の中央値）

生ログ: `results/importtime-eager.md`

| module | cumulative median (ms) |
|---|---:|
| requests | 56.8 |
| asyncio | 38.9 |
| rich.console | 13.9 |
| email.message | 5.8 |
| rich.table | 3.2 |
| xml.etree.ElementTree | 2.5 |
| json | 1.3 |
| decimal | 1.2 |
| sqlite3 | 1.1 |

※ `-X importtime` は計測そのものにオーバーヘッドがあるので、絶対値ではなく相対的な重さを見るための参考値。

### 結論（問い1・2）

- `--version`：eager の中央値は 180.2 / 206.7 ms。`lazy` キーワード版は 40.1 / 38.7 ms で、**約 4.5〜5.3 倍速い**。読み込まれるモジュールは 375 → 68 個。
- `report`（rich・sqlite3・json・decimal を実際に使い、requests は使わない）：中央値は 185.9 / 183.9 ms から 66.0 / 61.8 ms に下がった（約 2.8〜3.0 倍）。使わない requests・asyncio などの読み込みが省けたため。
- `-X lazy_imports=all`（コードは変更なし）でも同等以上に速かった。`--version` は 38.2 / 36.1 ms、`report` は 53.9 / 54.5 ms。ライブラリ内部の import まで遅延されるので、モジュール数は `lazy` 版よりさらに少ない（68 → 61、147 → 117）。
- eager は stdev が大きい（38〜96 ms）。lazy 系は 4〜11 ms で、ばらつきも小さかった。

## 問い3: 注意点（`pitfalls/`）

生ログ: `results/pitfalls.txt`

### 3-1. 存在しないモジュールは「使った時」にエラーになる

```
$ python p1_missing_module.py
起動OK（ここまではエラーにならない）
これから not_installed_pkg を使う
Traceback (most recent call last):
  File "/app/pitfalls/p1_missing_module.py", line 2, in <module>
    lazy import not_installed_pkg
ImportError: lazy import of 'not_installed_pkg' raised an exception during resolution

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/app/pitfalls/p1_missing_module.py", line 12, in <module>
    main()
    ~~~~^^
  File "/app/pitfalls/p1_missing_module.py", line 9, in main
    not_installed_pkg.do_something()
    ^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'not_installed_pkg'
(exit=1)
```

→ 起動は成功し、使った時点で失敗する。トレースバックには import 文の行（line 2）と、実際に使った行（line 9）の両方が出る。

### 3-2. import の副作用に頼るコードは `-X lazy_imports=all` で黙って壊れる

```
$ python p2_side_effect.py
[side effect] plugins.hello が読み込まれました
登録済みプラグイン: ['hello']
(exit=0)

$ python -X lazy_imports=all p2_side_effect.py
登録済みプラグイン: []
(exit=0)

$ python -X lazy_imports=all p2_side_effect_filter.py
[side effect] plugins.hello が読み込まれました
登録済みプラグイン: ['hello']
(exit=0)
```

→ all モードではプラグインが登録されないのに、**エラーにならず exit 0 で終わる**。`sys.set_lazy_imports_filter` で `plugins` だけを eager にすると元の挙動に戻った。

### 3-3. try/except の中では使えない。all モードでも try 内の import は eager のまま

```
$ python p3_try_except.py
  File "/app/pitfalls/p3_try_except.py", line 3
    lazy import ujson as json
    ^^^^^^^^^^^^^^^^^^^^^^^^^
SyntaxError: lazy import not allowed inside try/except blocks
(exit=1)

$ python p3_try_except_all.py
ImportError を捕捉できた → try 内の import は eager のまま
mode: normal
(exit=0)

$ python -X lazy_imports=all p3_try_except_all.py
ImportError を捕捉できた → try 内の import は eager のまま
mode: all
(exit=0)
```

→ `try: import x / except ImportError:` という optional import のパターンは、all モードでも壊れなかった。

### 3-4. 関数の中では使えない

```
$ python p4_in_function.py
  File "/app/pitfalls/p4_in_function.py", line 3
    lazy import json
    ^^^^^^^^^^^^^^^^
SyntaxError: lazy import not allowed inside functions
(exit=1)
```

## 補足: 3.14 以前との互換性

生ログ: `results/compat.txt`

- Python 3.14.10 で `app_lazy.py` を実行すると `SyntaxError: invalid syntax`（`lazy import asyncio` の行）になる。
- `__lazy_modules__ = [...]` を書く方式（`app_compat.py`）なら、3.15 では通常の `import` 文のまま遅延される。`requests` と `Console` の型は `lazy_import` で、読み込まれたモジュールは 46 個だった。3.14 以前ではこの変数は単に無視される（公式ドキュメントの説明による）。
- Python 3.14.10 で `app_compat.py` を実行すると、エラーにならず `module type` と出力された。`__lazy_modules__` は無視され、通常の import として読み込まれる。同じコードを 3.14 と 3.15 の両方で動かせる。

## 未検証・注意事項

- 計測は WSL2 上の Docker 1 環境だけ。ネイティブの Linux や macOS では未計測。
- `app_eager.py` の import の一部（asyncio, email.message, xml.etree）はコード内で使っていない。「サブコマンドの一部でしか使わない依存がトップレベルに並んでいる」状態をわざと再現している。
- 公式 What's New には「all / normal」の 2 値しか書かれていなかった。検索結果の二次情報には `none` もあると書かれていたが、本検証では確認していない。
