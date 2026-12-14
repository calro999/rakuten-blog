def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    if 'import os' not in s:
        s = 'import os\n' + s
    s = s.replace('fetch_rakuten_items(kw)',
                  'fetch_rakuten_items(os.environ.get("RAKUTEN_APP_ID", ""), os.environ.get("RAKUTEN_ACCESS_KEY", ""), os.environ.get("RAKUTEN_AFFILIATE_ID", ""), kw)')
    return s

def fix_audit(s):
    s = s.replace('half = html[:len(html) // 2]', 'half = html[:int(len(html) * 0.7)]')
    return s

patch('repair_rakuten2.py', fix_repair)
patch('audit_rakuten.py', fix_audit)
print('FIX18_OK')
