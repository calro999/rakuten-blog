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
    for a, b in [('使ってみて分かった', '選ぶときに知りたい'), ('使ってみて', '選んで'),
                 ('暮らしを変える', '暮らしを整える'), ('実力を確かめた', '実力を整理した'),
                 ('たどり着いた理由', '候補に挙がる理由'), ('に変えた話', 'の話'),
                 ('暮らしが変わった', '暮らしが整う'), ('商品名・型番と価格', '商品名と価格'),
                 ('型番や品番、一般的なカテゴリー名', '一般的なカテゴリー名')]:
        s = s.replace(a, b)
    if '体験談っぽい表現' not in s:
        gate = ("        for _w in ['に変えた話','暮らしが変わった','使ってみた','買ってよかった','愛用しています']:\n"
                "            if _w in title or _w in text:\n"
                "                errors.append('体験談っぽい表現: ' + _w)\n"
                "        if len(title) > 60:\n"
                "            errors.append('タイトルが長すぎる')\n")
        old = '        return (len(errors) == 0, errors)'
        assert old in s, 'validate return not found'
        s = s.replace(old, gate + old, 1)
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
        m = re.search(r'^( *)with urllib\.request\.urlopen\(req, context=ctx, timeout=15\) as response:', s, re.M)
        print('urlopen found:', bool(m))
        if m:
            ind = m.group(1) + '    '
            s = s[:m.end()] + '\n' + ind + 'print(f"[RakutenAPI] keyword={keyword} status={response.status}")' + s[m.end():]
            print('rakuten api log added')
    s2 = re.sub(r'(?:int|float)\(item\.get\("review(?:Count|Average)"[^)]*\)\)\s*(?:>=|>)\s*[0-9.]+', 'True', s)
    s2 = re.sub(r'item\.get\("review(?:Count|Average)"[^)]*\)\s*(?:>=|>)\s*[0-9.]+', 'True', s2)
    if s2 != s:
        print('review thresholds removed')
    s = s2
    if 'itemPrice) or 0) <= 0' not in s:
        m = re.search(r'^( *)for entry in data\.get\("Items", \[\]\):\n( *)item_data = entry\.get\("Item", \{\}\)', s, re.M)
        print('fetch loop found:', bool(m))
        if m:
            ind = m.group(2)
            add = '\n' + ind + 'if int(item_data.get("itemPrice") or 0) <= 0 or not item_data.get("mediumImageUrls"):\n' + ind + '    continue'
            s = s[:m.end()] + add + s[m.end():]
            print('price/image filter added')
    if 'pollinations' in s.lower() or 'models.github' in s.lower():
        lines = [
            'def generate_room_comment_with_llm(item) -> str:',
            '    title = (item.get("title") or "")[:60]',
            '    price = item.get("price") or ""',
            '    try:',
            '        gen = ArticleGenerator()',
            '        prompt = "楽天ROOM用に、体験談を装わず魅力的な紹介文を2行とハッシュタグ3つで書いてください。商品: " + title + " 価格: " + str(price)',
            '        res = gen._generate_with_gemini(prompt)',
            '        if res and len(res.strip()) > 10:',
            '            return res.strip()',
            '    except Exception as e:',
            '        print(f"ROOM Gemini failed: {e}")',
            '    return "気になる一品をチェック✨" + chr(10) + title[:40] + chr(10) + "#おすすめ #楽天市場 #暮らし"',
            '', '',
        ]
        new_fn = chr(10).join(lines)
        s2, cnt = re.subn(r'def generate_room_comment_with_llm\(.*?(?=\ndef post_to_rakuten_room)', lambda m: new_fn, s, flags=re.S)
        print('room llm replaced:', cnt)
        s = s2
    s = s.replace('買ってよかった', '気になる')
    return s

patch('article_generator.py', fix_gen)
patch('batch_runner.py', fix_batch)
patch('auto_poster.py', fix_auto)

import article_generator as ag
gen = ag.ArticleGenerator()
html = ('<p>PR 紹介です</p><img src="https://example.com/a.jpg">'
        '<p>価格は8,580円です。性能と使い勝手が良く、毎日の手間が減ります。</p>'
        '<h2>向く人</h2><p>手間を減らしたい人</p>'
        '<h2>向かない人</h2><p>こだわりが強い人</p>'
        '<h2>デメリット</h2><p>置き場所が必要です</p>'
        '<p>よくある質問</p><p>Q. 使い方は簡単ですか？</p><p>A. はい、簡単です。</p>'
        '<p>Q. お手入れは？</p><p>A. 拭くだけです。</p>'
        '<a href="https://item.rakuten.co.jp/shop/item/">楽天市場で確認する</a>')
ok, errs = gen.validate_article_quality('朝の支度が軽くなる小さな相棒', html, {})
print('PRICE_PATH_TEST ok=', ok, 'errs=', errs)
assert not any('価格' in e for e in errs), errs
ok0, errs0 = gen.validate_article_quality('朝の支度が軽くなる小さな相棒', html.replace('8,580円', '0円'), {})
print('ZERO_PRICE_TEST ok=', ok0, 'errs=', errs0)
assert not ok0 and any('価格' in e for e in errs0)
oke, errse = gen.validate_article_quality('暮らしが変わった話です', html, {})
print('EXPERIENCE_TEST ok=', oke, 'errs=', errse)
assert not oke
print('FIX13_OK')
