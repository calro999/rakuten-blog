import re

def patch(path, fn):
    s = open(path, encoding='utf-8').read()
    s2 = fn(s)
    open(path, 'w', encoding='utf-8').write(s2)
    print(path, 'changed' if s2 != s else 'UNCHANGED')

def fix_gen(s):
    # 0円置換が 11,000円 の末尾0円にも当たって 11,0011,000円 になるバグ修正
    s2, n = re.subn(r'(\w+)\s*=\s*\1\.replace\(["\']0円["\'],\s*price_label\)',
                    lambda m: m.group(1) + ' = re.sub(r"(?<![0-9,])0円", price_label, ' + m.group(1) + ')', s)
    print('zero-yen replace fixed:', n)
    s = s2
    # 汎用FAQの二重追加を削除（LLMの実FAQがあるため）
    lines = s.split(chr(10))
    kept = [ln for ln in lines if 'よくある質問（FAQ）' not in ln]
    print('generic faq lines removed:', len(lines) - len(kept))
    s = chr(10).join(kept)
    if '価格表示が壊れている' not in s:
        gate = ("        if re.search(r'[0-9],[0-9][0-9][0-9][0-9],[0-9][0-9][0-9]円', text):\n"
                "            errors.append('価格表示が壊れている')\n"
                "        for _w in ['スペックと特徴', '失敗しない活用法', '整理して選ぶ']:\n"
                "            if _w in title:\n"
                "                errors.append('テンプレタイトル: ' + _w)\n")
        old = '        return (len(errors) == 0, errors)'
        assert old in s
        s = s.replace(old, gate + old, 1)
        print('malformed price / template title gate added')
    return s

def fix_batch(s):
    s = s.replace('max(0, 20 - today_count)',
                  'max(0, 20 - (today_posts if isinstance(today_posts, int) else len(today_posts)))')
    return s

def fix_auto(s):
    s2 = re.sub(r'[^\n]*reviewAverage[^\n]*>=\s*[0-9.]+[^\n]*',
                lambda m: re.sub(r'[^\s()]+\.get\("reviewAverage"[^)]*\)\s*>=\s*[0-9.]+', 'True', m.group(0)), s)
    s2 = re.sub(r'\w+\.get\("reviewCount"[^)]*\)\s*>=\s*\d+', 'True', s2)
    s2 = re.sub(r'float\(True\)', 'True', s2)
    if s2 != s:
        print('review thresholds removed (auto)')
    return s2

patch('article_generator.py', fix_gen)
patch('batch_runner.py', fix_batch)
patch('auto_poster.py', fix_auto)

import article_generator as ag
gen = ag.ArticleGenerator()
base = ('<p>PR 紹介です</p><img src="https://example.com/a.jpg">'
        '<p>価格は11,000円です。性能と使い勝手が良く、毎日の手間が減ります。</p>'
        '<h2>向く人</h2><p>手間を減らしたい人</p>'
        '<h2>向かない人</h2><p>こだわりが強い人</p>'
        '<h2>デメリット</h2><p>置き場所が必要です</p>'
        '<p>よくある質問</p><p>Q. 使い方は簡単ですか？</p><p>A. はい、簡単です。</p>'
        '<p>Q. お手入れは？</p><p>A. 拭くだけです。</p>'
        '<a href="https://item.rakuten.co.jp/shop/item/">楽天市場で確認する</a>')
ok, errs = gen.validate_article_quality('朝の支度が軽くなる小さな相棒', base, {})
print('GOOD ok=', ok, errs)
assert ok, errs
bad = base.replace('11,000円', '11,0011,000円')
ok2, errs2 = gen.validate_article_quality('朝の支度が軽くなる小さな相棒', bad, {})
print('MALFORMED ok=', ok2, errs2)
assert not ok2
ok3, errs3 = gen.validate_article_quality('ワゴンのスペックと特徴を整理して選ぶ失敗しない活用法', base, {})
print('TEMPLATE ok=', ok3, errs3)
assert not ok3
src = open('article_generator.py', encoding='utf-8').read()
assert 'replace("0円", price_label)' not in src and "replace('0円', price_label)" not in src
print('FIX14_OK')
