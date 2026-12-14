import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    # 編集URLは /diary/update/public/?d_date=YYYYMMDD&d_seq=N で決定的に作れる
    s2, n = re.subn(r'def find_edit_url\(page, seq, title\):.*?(?=\ndef |\Z)',
                    lambda m: ('def find_edit_url(page, seq, title):\n'
                               '    from datetime import datetime, timezone, timedelta\n'
                               '    d = datetime.now(timezone(timedelta(hours=9))).strftime("%Y%m%d")\n'
                               '    return f"https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={d}&d_seq={seq}"\n\n\n'),
                    s, flags=re.S)
    print('find_edit_url replaced:', n)
    return s2

patch('repair_rakuten2.py', fix_repair)
print('FIX20_OK')
