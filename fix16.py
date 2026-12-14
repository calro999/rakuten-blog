import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    return s.replace('extract_image_urls(item)', 'extract_rakuten_highres_images(item, max_images=3)')

def fix_audit(s):
    if 'malformed-price' in s:
        return s
    m = re.search(r'^( *)(problems|errors|errs)\s*=\s*\[\]\s*$', s, re.M)
    print('problems line found:', bool(m))
    assert m
    ind, var = m.group(1), m.group(2)
    lines = [
        ind + "_pi = html.find('【PR】')",
        ind + 'if _pi >= 0:',
        ind + '    html = html[_pi:]',
        ind + "    text = text[text.find('【PR】'):] if '【PR】' in text else text",
        ind + "for _end in ['記事の感想', 'この記事へのトラックバック', 'コメントを書く']:",
        ind + '    _ei = html.find(_end)',
        ind + '    if _ei > 0:',
        ind + '        html = html[:_ei]',
        ind + '    _ti = text.find(_end)',
        ind + '    if _ti > 0:',
        ind + '        text = text[:_ti]',
        ind + var + ' = []',
        ind + "if re.search(r'[0-9],[0-9][0-9][0-9][0-9],[0-9][0-9][0-9]円', text):",
        ind + '    ' + var + ".append('malformed-price')",
        ind + "for _w in ['スペックと特徴', '失敗しない活用法', '整理して選ぶ', 'に変えた話', '暮らしが変わった', '使ってみた', '買ってよかった', '愛用しています']:",
        ind + '    if _w in title or _w in text:',
        ind + '        ' + var + ".append('template-or-experience:' + _w)",
        ind + "if 'よくある質問（FAQ）' in text:",
        ind + '    ' + var + ".append('generic-faq-dup')",
    ]
    s = s[:m.start()] + chr(10).join(lines) + s[m.end():]
    print('audit scope + checks added')
    return s

patch('repair_rakuten2.py', fix_repair)
patch('audit_rakuten.py', fix_audit)
print('FIX16_OK')
