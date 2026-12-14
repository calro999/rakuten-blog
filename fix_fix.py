# -*- coding: utf-8 -*-
"""fix_rakuten.pyの正規表現置換をリテラル扱いに修正する"""
src = open("fix_rakuten.py", encoding="utf-8").read()
src = src.replace(
    "new, n = re.subn(pattern, repl, src, flags=flags)",
    "new, n = re.subn(pattern, (lambda m: repl), src, flags=flags)")
open("fix_rakuten.py", "w", encoding="utf-8").write(src)
print("fix_fix done")
