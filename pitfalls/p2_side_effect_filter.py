"""落とし穴2の対策: lazy_imports=all でも filter で plugins.* だけ eager にする"""
import sys

sys.set_lazy_imports_filter(lambda importer, name, fromlist: not name.startswith("plugins"))

import plugins
import plugins.hello

print("登録済みプラグイン:", list(plugins.REGISTRY))
