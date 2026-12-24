import pathlib
p=pathlib.Path('article_generator.py'); s=p.read_text(encoding='utf-8')
s=s.replace('title,html=_root_fix_20261217(title,html,cur,price_str)','title,html=self._root_fix_20261217(title,html,cur,price_str)')
p.write_text(s,encoding='utf-8')
print('fix2 self OK')
