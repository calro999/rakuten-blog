import re

s = open('repair_rakuten2.py', encoding='utf-8').read()
pat = re.compile(r'^( *)page\.goto\("https://my\.plaza\.rakuten\.co\.jp/diary/list/.*?^ *continue\s*$', re.M | re.S)
m = pat.search(s)
print('edit link block found:', bool(m))
assert m
ind = m.group(1)
repl = (ind + 'from datetime import datetime as _dt, timezone as _tz, timedelta as _td\n'
        + ind + '_d = _dt.now(_tz(_td(hours=9))).strftime("%Y%m%d")\n'
        + ind + 'edit_url = f"https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={_d}&d_seq={seq}"')
s = s[:m.start()] + repl + s[m.end():]
open('repair_rakuten2.py', 'w', encoding='utf-8').write(s)
print('FIX21_OK')
