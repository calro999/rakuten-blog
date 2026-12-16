import pathlib
p=pathlib.Path('article_generator.py')
lines=p.read_text(encoding='utf-8').splitlines(True)
if any('GEN_FIX_20261216' in l for l in lines):
 print('already applied'); raise SystemExit
idx=None
for i,l in enumerate(lines):
 if 'if self.final_review(title, _p_str, html' in l:
  idx=i; break
assert idx is not None, 'anchor not found'
ind=lines[idx][:len(lines[idx])-len(lines[idx].lstrip())]
block=[ind+'# GEN_FIX_20261216 title pad / dedupe / price comma / banned phrases\n',
ind+"_name=''\n",
ind+"try:\n",
ind+" _name=str(item.get('itemName') or item.get('name') or item.get('title') or '') if isinstance(item,dict) else ''\n",
ind+"except Exception:\n",
ind+" _name=''\n",
ind+"if len(title)<40 and _name and _name[:10] not in title:\n",
ind+" title=(title.rstrip()+' '+_name[:30]).strip()\n",
ind+"_parts=html.split('まとめ')\n",
ind+"if len(_parts)>2:\n",
ind+" html='まとめ'.join(_parts[:2])\n",
ind+"html=re.sub(r'(?<![\\d,])(\\d{4,})円', lambda m: format(int(m.group(1)),',')+'円', html)\n",
ind+"for _w in ['我が家','実際に使ってみると','使ってみました','試してみました']:\n",
ind+" html=html.replace(_w,'')\n"]
lines[idx:idx]=block
p.write_text(''.join(lines),encoding='utf-8')
print('gen fix applied at',idx)
