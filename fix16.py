import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_repair(s):
    s = s.replace('extract_image_urls(item)', 'extract_rakuten_highres_images(item, max_images=3)')
    return s

def fix_audit(s):
    if 'malformed-price' not in s:
        old = "    errs = []"
        add = ("    _pi = html.find('【PR】')\n"
               "    if _pi >= 0:\n"
               "        html = html[_pi:]\n"
               "        text = text[text.find('【PR】'):] if '【PR】' in text else text\n"
               "    for _end in ['記事の感想', 'この記事へのトラックバック', 'コメントを書く']:\n"
               "        _ei = html.find(_end)\n"
               "        if _ei > 0:\n"
               "            html = html[:_ei]\n"
               "        _ti = text.find(_end)\n"
               "        if _ti > 0:\n"
               "            text = text[:_ti]\n"
               "    errs = []\n"
               "    if re.search(r'[0-9],[0-9][0-9][0-9][0-9],[0-9][0-9][0-9]円', text):\n"
               "        errs.append('malformed-price')\n"
               "    for _w in ['スペックと特徴', '失敗しない活用法', '整理して選ぶ', 'に変えた話', '暮らしが変わった', '使ってみた', '買ってよかった', '愛用しています']:\n"
               "        if _w in title or _w in text:\n"
               "            errs.append('template-or-experience:' + _w)\n"
               "    if 'よくある質問（FAQ）' in text:\n"
               "        errs.append('generic-faq-dup')\n")
        assert old in s
        s = s.replace(old, add.rstrip(chr(10)), 1)
        print('audit scope + checks added')
    return s

patch('repair_rakuten2.py', fix_repair)
patch('audit_rakuten.py', fix_audit)
print('FIX16_OK')
