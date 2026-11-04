"""落とし穴2: import の副作用（プラグイン登録）に依存したコード"""
import plugins
import plugins.hello  # 副作用で REGISTRY に登録される想定

print("登録済みプラグイン:", list(plugins.REGISTRY))
