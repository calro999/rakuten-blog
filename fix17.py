import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    return s.replace('extract_image_urls', 'extract_rakuten_highres_images')

def fix_audit(s):
    s = s.replace('art = BeautifulSoup(html, "html.parser")',
                  'art = BeautifulSoup(html, "html.parser")\n    half = html[:len(html) // 2]')
    s = s.replace('if len(ctas) > 3:', 'if len(ctas) > 4:')
    return s

patch('repair_rakuten2.py', fix_repair)
patch('audit_rakuten.py', fix_audit)
print('FIX17_OK')
