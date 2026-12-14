# Python 3.15 Lazy Imports（PEP 810）検証

Python 3.15（2026-10-09 リリース）で入った `lazy import` を使うと、CLI の起動がどれだけ速くなるか、どんな落とし穴があるかを検証したプロジェクトです。

## 問い

1. 重い依存を持つ CLI で `lazy import` を使うと、起動時間（`--version`）はどれだけ短くなるか
2. コードを書き換えずに `-X lazy_imports=all` を付けた場合の効果と、eager のままの場合の差
3. 遅延したことでエラーの出るタイミングや副作用はどう変わるか

## 構成

```
.
├── Dockerfile            # python:3.15.2-slim + requirements.txt
├── requirements.txt      # requests 2.34.2 / rich 15.0.0 ほか（固定）
├── app_eager.py          # 従来の import で書いた CLI
├── app_lazy.py           # 重い依存に lazy を付けた CLI（diff は import 行のみ）
├── app_compat.py         # __lazy_modules__ 方式
├── bench.py              # 起動時間とモジュール数の計測
├── importtime_top.py     # -X importtime で重い import を特定
├── pitfalls/             # 落とし穴の再現コード
├── results/              # 生ログ
└── verification.md       # 検証ログと結論
```

## 再現手順

```bash
docker build -t lazy-imports-sample .
docker run --rm lazy-imports-sample python bench.py              # 起動時間
docker run --rm lazy-imports-sample python importtime_top.py     # 重い import の内訳
docker run --rm -w /app/pitfalls lazy-imports-sample python p1_missing_module.py
docker run --rm -w /app/pitfalls lazy-imports-sample python -X lazy_imports=all p2_side_effect.py
```

## 結果サマリ

- `--version`：中央値は 180〜207 ms から 39〜40 ms に下がった（約 4.5〜5.3 倍速い）。読み込まれるモジュールは 375 → 68 個。
- `-X lazy_imports=all` でもコードを変えずに同程度速くなった。ただし import の副作用に頼ったコードは、エラーを出さずに壊れる。

詳細は [verification.md](verification.md) を参照してください。

## 記事

Qiita: 公開後にURLを追記（原稿: qiita リポジトリ `public/20261104.md`）
