import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_gen(s):
    n = s.count('\\\\s') + s.count('\\\\d')
    s = s.replace('\\\\s', '\\s').replace('\\\\d', '\\d')
    print('double-escaped regex fixed:', n)
    s = s.replace('使ってみて', '選んで').replace('暮らしを変える', '暮らしを整える')
    s = s.replace('に変えた話', 'の話').replace('暮らしが変わった', '暮らしが整う')
    if '体験談っぽい表現' not in s:
        gate = "    for _w in ['に変えた話','暮らしが変わった','使ってみた','買ってよかった','愛用しています']:\n        if _w in title or _w in text:\n            errors.append('体験談っぽい表現: ' + _w)\n    if len(title) > 60:\n        errors.append('タイトルが長すぎる')\n"
        s = s.replace('    return len(errors) == 0, errors', gate + '    return len(errors) == 0, errors', 1)
        print('experience gate added')
    return s

def fix_batch(s):
    s = s.replace('if success_count < count:', 'if success_count < batch_count:')
    if 'BATCH_RESULT' not in s:
        ms = list(re.finditer(r'^( *)print\([^\n]*success_count[^\n]*\)\s*$', s, re.M))
        print('batch print candidates:', len(ms))
        assert ms, 'no success_count print found'
        m = ms[-1]
        ind = m.group(1)
        add = ('\n' + ind + '_expected = min(batch_count, max(0, 20 - today_count))'
               '\n' + ind + 'print(f"BATCH_RESULT posted={success_count} expected={_expected}")'
               '\n' + ind + 'if success_count < _expected:'
               '\n' + ind + '    raise SystemExit(1)')
        s = s[:m.end()] + add + s[m.end():]
        print('batch exit added')
    return s

def fix_auto(s):
    if '[RakutenAPI]' not in s:
        m = re.search(r'^( *)if resp\.status_code != 200:', s, re.M)
        print('status check found:', bool(m))
        if m:
            ind = m.group(1)
            s = s[:m.start()] + ind + 'print(f"[RakutenAPI] keyword={keyword} status={resp.status_code}")\n' + s[m.start():]
            print('rakuten api log added')
    s2 = re.sub(r'reviewCount[^\n]*?>=\s*\d+', 'True', s)
    s2 = re.sub(r'reviewAverage[^\n]*?>=\s*[0-9.]+', 'True', s2)
    if s2 != s:
        print('review thresholds removed')
    s = s2
    if 'itemPrice) or 0) <= 0' not in s:
        m = re.search(r'^( *)for entry in data\.get\("Items", \[\]\):\n( *)item = entry\.get\("Item", entry\)', s, re.M)
        print('fetch loop found:', bool(m))
        if m:
            ind = m.group(2)
            add = '\n' + ind + 'if int(item.get("itemPrice") or 0) <= 0 or not item.get("mediumImageUrls"):\n' + ind + '    continue'
            s = s[:m.end()] + add + s[m.end():]
            print('price/image filter added')
    return s

patch('article_generator.py', fix_gen)
patch('batch_runner.py', fix_batch)
patch('auto_poster.py', fix_auto)

import article_generator as ag
html = ('<p>【PR】紹介です</p><img src="https://example.com/a.jpg">'
        '<p>価格は8,580円です。性能と使い勝手が良く、毎日の手間が減ります。</p>'
        '<h2>向いている人</h2><p>手間を減らしたい人</p>'
        '<h2>向いていない人</h2><p>こだわりが強い人</p>'
        '<h2>デメリット</h2><p>置き場所が必要です</p>'
        '<p>Q. 使い方は簡単ですか？</p><p>A. はい、簡単です。</p>'
        '<p>Q. お手入れは？</p><p>A. 拭くだけです。</p>'
        '<a href="https://item.rakuten.co.jp/shop/item/">楽天市場で確認する</a>')
ok, errs = ag.validate_article_quality('朝の支度が軽くなる小さな相棒', html, {})
print('PRICE_PATH_TEST ok=', ok, 'errs=', errs)
assert not any('価格' in e for e in errs), errs
ok0, errs0 = ag.validate_article_quality('朝の支度が軽くなる小さな相棒', html.replace('8,580円', '0円'), {})
print('ZERO_PRICE_TEST ok=', ok0, 'errs=', errs0)
assert not ok0 and any('価格' in e for e in errs0)
print('FIX13_OK')
