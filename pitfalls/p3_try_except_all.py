"""落とし穴3': -X lazy_imports=all のとき、try 内の import はどうなるか"""
import sys

try:
    import not_installed_pkg
    print("not_installed_pkg を import できた（遅延された？）")
except ImportError:
    print("ImportError を捕捉できた → try 内の import は eager のまま")

print("mode:", sys.get_lazy_imports())
