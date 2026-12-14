# -*- coding: utf-8 -*-
"""fix2の構文エラーブロックを除去して実行"""
import re
src = open("fix2.py", encoding="utf-8").read()
# spec_rows subブロック（トリプルクォート終端問題）を除去
pattern = r"sub\(G, \"\"\".*?spec_rows_html.*?\"\"\",\n.*?\"\"\"\).*?\n"
new, n = re.subn(pattern, "", src, flags=re.S)
print("removed spec block", n)
exec(new, globals())
# 代替: 型番/取得日/0円行を除外
sub("article_generator.py", "if label and value:",
    "if label and value and not any(w in label for w in ['型番', '取得日', '情報取得']) and '0円' not in value:")
print("rakuten fix3 done")
