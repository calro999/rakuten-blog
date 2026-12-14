def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    s = s.replace('clean_title = gen._extract_clean_title(item["title"])',
                  'clean_title = gen.get_clean_product_name(item["title"], kw)')
    s = s.replace('title = gen.validate_and_fix_title(title, clean_title, gen_input)',
                  'title = gen.validate_and_fix_title(title, clean_title)')
    return s

patch('repair_rakuten2.py', fix_repair)
print('FIX19_OK')
