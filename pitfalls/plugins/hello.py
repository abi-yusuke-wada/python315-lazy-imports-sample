from plugins import register

print("[side effect] plugins.hello が読み込まれました")


@register("hello")
def hello():
    return "hello!"
