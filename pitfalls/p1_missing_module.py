"""落とし穴1: 存在しないモジュールのエラーが「使った時」まで出ない"""
lazy import not_installed_pkg

print("起動OK（ここまではエラーにならない）")


def main():
    print("これから not_installed_pkg を使う")
    not_installed_pkg.do_something()


main()
