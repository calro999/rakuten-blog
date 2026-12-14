import pathlib, re
def patch(path, pairs):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new, 1)
            print(path, 'OK', old[:60])
        else:
            print(path, 'MISS', old[:60])
    p.write_text(s, encoding='utf-8')
NL = chr(10)
p = pathlib.Path('article_generator.py')
s = p.read_text(encoding='utf-8')
# 価格ラベル正規化
m = re.search(r'        if price is None:.*?price_label = str\(price\) if price else "0円"' + NL, s, re.S)
print('price block', bool(m))
if m:
    nb = ('        _digits = re.sub(r"[^0-9]", "", str(price or ""))' + NL +
          '        if _digits and int(_digits) > 0:' + NL +
          '            price_label = f"{int(_digits):,}円"' + NL +
          '        else:' + NL +
          '            price_label = "0円"' + NL)
    s = s[:m.start()] + nb + s[m.end():]
# ヘルパー名・呼び出し修正
s = s.replace('make_image_html(', 'make_img_html(')
s = s.replace('make_cta_html(affiliate_url, ', 'make_cta_html(')
s = s.replace('html.escape(sec2_title)', 'sec2_title').replace('html.escape(sec3_title)', 'sec3_title')
# html変数定義をparts前に挿入
defs = ('        lead_html = to_p_tags(data.get("lead", ""))' + NL +
        '        sec2_title = data.get("sec2_title") or "メリット・デメリットと失敗しないための注意点"' + NL +
        '        sec2_html = to_p_tags(data.get("sec2_body", ""))' + NL +
        '        sec3_title = data.get("sec3_title") or "使い勝手と注意点"' + NL +
        '        sec3_html = to_p_tags(data.get("sec3_body", ""))' + NL +
        '        faq_html = to_p_tags(data.get("faq_body", ""))' + NL +
        '        summary_html = to_p_tags(data.get("summary_body", ""))' + NL +
        '        _rows = [r for r in (data.get("spec_rows") or []) if isinstance(r, dict) and str(r.get("item", "")).strip() not in ("型番", "取得日", "情報取得日") and str(r.get("value", "")).strip() not in ("", "0円")]' + NL +
        '        if not any(str(r.get("item", "")).strip() == "価格" for r in _rows):' + NL +
        '            _rows.insert(0, {"item": "価格", "value": price_label})' + NL +
        '        spec_html = "<table>" + "".join(f"<tr><th>{r.get(\'item\', \'\')}</th><td>{r.get(\'value\', \'\')}</td></tr>" for r in _rows) + "</table>"' + NL)
if 'lead_html = to_p_tags' not in s:
    s = s.replace('        parts = []', defs + '        parts = []', 1)
    print('defs inserted')
p.write_text(s, encoding='utf-8')
patch('batch_runner.py', [
    ('blog_title = article_gen.generate_blog_title(gen_input)', 'if gen_input.get("llm_failed"):' + NL + '            print("LLM failed, skip product"); posted_cache.add(target_item["itemCode"]); fail_count += 1; continue' + NL + '        blog_title = article_gen.generate_blog_title(gen_input)'),
])
patch('auto_poster.py', [
    ('blog_title = article_gen.generate_blog_title(generator_input_item)', 'if generator_input_item.get("llm_failed"):' + NL + '        print("LLM failed, skip publish")' + NL + '        return False' + NL + '    blog_title = article_gen.generate_blog_title(generator_input_item)'),
])
print('fix6 done')
