import pathlib
def patch(path, pairs):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new, 1)
            print(path, 'OK', old[:60])
        else:
            print(path, 'MISS', old[:60])
    p.write_text(s, encoding='utf-8')
NL = chr(10)
# 楽天APIを実際に叩いていることをログで確認できるようにする
patch('auto_poster.py', [
    ('data = response.json()', 'data = response.json()' + NL + '        _items = data.get("Items", [])' + NL + '        print(f"[RakutenAPI] keyword={keyword} status={response.status_code} items={len(_items)} sample_price={(_items[0].get(\'itemPrice\') if _items else None)}")'),
])
print('fix8 done')
