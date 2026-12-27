import pathlib, re
p=pathlib.Path('article_generator.py'); s=p.read_text()
# remove misplaced price extract block (before price_label defined)
s=re.sub(r"        # price extract fallback\n        if price_label.*?price_label = _m\.group\(1\) \+ \"\\u5186\"\n", "", s, flags=re.S)
# insert extract after price_label assignment block (before today_str is after it? ensure after)
if 'price extract fallback' not in s:
    anchor='        shop_name ='
    ins='        # price extract fallback\n        if price_label in ("0\\u5186","\\u5186",""):\n            _m=re.search(r"([1-9][0-9,]{2,})\\u5186", title_raw+" "+caption)\n            if _m: price_label=_m.group(1)+"\\u5186"\n'
    if anchor in s: s=s.replace(anchor, ins+anchor, 1); print('extract inserted')
    else: print('anchor not found')
# title prompt: no price, catchcopy, no template, image/price/performance front, no model/date required
s=s.replace('タイトルには商品名と価格を必ず含める','タイトルに価格・円表記を入れない。独自キャッチコピー（悩み/変化/意外性、煽り禁止、毎回文型を変える）')
s=s.replace('価格をタイトルに含める','価格はタイトルに入れず本文前半で目立たせる')
# validate: title price/template banned
if 'title-price' not in s:
    old='errors.append("FAQセクションがありません")'
    if old in s:
        add=old+'\n        if re.search(r"[0-9,]+\\s*\\u5186|￥|¥", title or ""): errors.append("title-price")\n        for _b in ["購入前に知っておきたい","実用アイテム","スペック・デメリット・価格","のスペックと使い心地","の使い心地とサイズ感レビュー"]:\n            if _b in (title or ""): errors.append("title-template")'
        s=s.replace(old,add,1); print('validate title')
p.write_text(s); print('done')

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass
