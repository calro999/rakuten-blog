import re, pathlib

def patch(path, pairs):
    p = pathlib.Path(path); s = p.read_text(encoding='utf-8'); orig = s
    for a, b in pairs:
        if a in s:
            s = s.replace(a, b); print(path, 'patched:', a[:60])
        else:
            print(path, 'NOT FOUND:', a[:80])
    if s != orig: p.write_text(s, encoding='utf-8')
    return s

s = patch('article_generator.py', [
    ('not data.get("sec1_body")', 'not data.get("spec_rows")'),
    ("int(str(price).replace(',', ''))", "int(re.sub(r'[^0-9]', '', str(price)) or 0)"),
    ('strftime("%-m/%-d")', 'strftime("%Y年%-m月%-d日")'),
    ('if "向く人" not in res_html:', 'if "向く人" not in res_html or "向かない人" not in res_html:'),
    ('if "Q." not in res_html and "Q：" not in res_html:', 'if res_html.count("Q.") + res_html.count("Q：") < 3:'),
])
# FAQ supplement: replace the single-Q append line with 3 Q/A
lines = s.splitlines(True)
for i, ln in enumerate(lines):
    if '保証や返品条件はどこで確認できますか' in ln and 'res_html +=' in ln:
        indent = ln[:len(ln)-len(ln.lstrip())]
        lines[i] = indent + 'res_html += f"<h3>よくある質問（FAQ）</h3><p><strong>Q. 価格と送料はどこで確認できますか？</strong><br>A. 価格は{price_label}（{today_str}時点）です。送料・ポイント・クーポンは販売ページの表示が最新です。</p><p><strong>Q. 保証や返品条件はどこで確認できますか？</strong><br>A. ショップの商品ページと特定商取引法に基づく表記で、保証期間・返品可否・条件を確認してください。</p><p><strong>Q. サイズや型番は購入前に何を確認すべきですか？</strong><br>A. 設置場所の寸法と商品のサイズ・重量・型番を照らし合わせ、付属品と対応条件も販売ページで確認してください。</p>"\n'
        print('faq supplement replaced')
        break
s = ''.join(lines)
# spec supplement before return res_html (build_full)
anchor = '\n        return res_html\n'
if '基本スペッ</h3>ク' not in s and anchor in s:
    ins = '\n        if "スペック" not in res_html and "<table" not in res_html:\n            res_html += f"<h3>基本スペック</h3><p>商品名：{clean_title}<br>価格：{price_label}（{today_str}時点）<br>販売元：{shop_name or \'楽天市場\'}<br>サイズ・重量・素材・型番などの詳細は販売ページの仕様欄で確認してください。</p>"\n'
    s = s.replace(anchor, ins + anchor, 1); print('spec supplement inserted')
# validate strengthening
old = 'errors.append("FAQセクションがありません")'
if '価格0円が含まれています' not in s and old in s:
    add = old + '\n        if "0円" in text:\n            errors.append("価格0円が含まれています")\n        if text.count("Q.") + text.count("Q：") < 2:\n            errors.append("FAQの質問が2問未満です")\n        if text.count("A.") + text.count("A：") < 2:\n            errors.append("FAQの回答が2件未満です")\n        if "向かない人" not in text:\n            errors.append("向かない人がありません")\n        if "スペック" not in text and "仕様" not in text:\n            errors.append("スペック・仕様がありません")'
    s = s.replace(old, add, 1); print('validate strengthened')
pathlib.Path('article_generator.py').write_text(s, encoding='utf-8')
# audit image filter: product images only
patch('audit_today.py', [
    ("if src and 'icon' not in src and 'logo' not in src:", "if src and any(k in src for k in ('r10s.jp', 'image.rakuten', 'unsplash', 'shop.r10s')):"),
])
# workflows: persist daily_posts.json
for wf in ['.github/workflows/rakuten_blog_batch_poster.yml', '.github/workflows/rakuten_blog_auto_poster.yml']:
    p = pathlib.Path(wf)
    if p.exists():
        t = p.read_text(encoding='utf-8')
        t2 = t.replace('posted_cache.txt', 'posted_cache.txt daily_posts.json')
        if t2 != t: p.write_text(t2, encoding='utf-8'); print(wf, 'daily_posts persisted')
print('done')

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass
