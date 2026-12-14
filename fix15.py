import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    s = s.replace('for seq in range(1, 81):', 'for seq in range(0, 81):')
    s = s.replace('title = gen.generate_blog_title(gen_input, genre, kw)',
                  'title = gen.generate_blog_title(gen_input)')
    s = s.replace('SEARCH_CATEGORIES', 'EXPANDED_CATEGORIES')
    return s

def fix_audit(s):
    s = s.replace('range(1, 81)', 'range(0, 81)').replace('range(1,81)', 'range(0,81)')
    return s

patch('repair_rakuten2.py', fix_repair)
patch('audit_rakuten.py', fix_audit)
print('FIX15_OK')
