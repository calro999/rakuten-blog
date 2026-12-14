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
# 価格ラベル正規化（円なし・¥表記・カンマ対応）
p = pathlib.Path('article_generator.py')
s = p.read_text(encoding='utf-8')
old_block = re.search(r'        if price is None:.*?if _m: price_label = _m\.group\(1\) \+ "円"' + NL, s, re.S)
print('price block found', bool(old_block))
if old_block:
    new_block = ('        _digits = re.sub(r"[^0-9]", "", str(price or ""))' + NL +
                 '        if _digits and int(_digits) > 0:' + NL +
                 '            price_label = f"{int(_digits):,}円"' + NL +
                 '        else:' + NL +
                 '            _m = re.search(r"([1-9][0-9,]{2,})円", title + " " + caption)' + NL +
                 '            price_label = (_m.group(1) + "円") if _m else "0円"' + NL)
    s = s[:old_block.start()] + new_block + s[old_block.end():]
# 本文構成：PR→lead→向く/向かない→画像→価格ボックス→性能(sec2)→CTA→スペック→画像→sec3→画像→CTA→FAQ→画像→まとめ→CTA
parts_new = '''        parts = []
        parts.append('<p style="font-size:12px;color:#888;margin:0 0 8px;">PR</p>')
        if lead_html:
            parts.append(lead_html)
        parts.append('<div style="background:#f7f7f7;border-radius:8px;padding:12px 16px;margin:12px 0;"><p style="margin:0 0 6px;"><strong>向く人：</strong>価格と使い勝手のバランスを重視し、毎日の暮らしを少し楽にしたい人</p><p style="margin:0;"><strong>向かない人：</strong>実物を手に取って質感を確認してから買いたい人</p></div>')
        if image_urls:
            parts.append(make_image_html(image_urls[0], clean_title))
        parts.append(f'<div style="text-align:center;background:#fff8e1;border:2px solid #f0b429;border-radius:8px;padding:12px;margin:12px 0;"><span style="font-size:13px;color:#666;">価格</span><br><span style="font-size:28px;font-weight:bold;color:#d32f2f;">{price_label}</span></div>')
        if sec2_title:
            parts.append(f'<h2>{html.escape(sec2_title)}</h2>')
        if sec2_html:
            parts.append(sec2_html)
        parts.append(make_cta_html(affiliate_url, f'楽天市場で価格・在庫を確認する（{price_label}）'))
        if spec_html:
            parts.append('<h2>基本情報</h2>')
            parts.append(spec_html)
        if len(image_urls) > 1:
            parts.append(make_image_html(image_urls[1], clean_title))
        if sec3_title:
            parts.append(f'<h2>{html.escape(sec3_title)}</h2>')
        if sec3_html:
            parts.append(sec3_html)
        if len(image_urls) > 2:
            parts.append(make_image_html(image_urls[2], clean_title))
        parts.append(make_cta_html(affiliate_url, '楽天市場で詳しく見る'))
        if faq_html:
            parts.append('<h2>よくある質問</h2>')
            parts.append(faq_html)
        if len(image_urls) > 3:
            parts.append(make_image_html(image_urls[3], clean_title))
        if summary_html:
            parts.append('<h2>まとめ</h2>')
            parts.append(summary_html)
        parts.append(make_cta_html(affiliate_url, f'楽天市場で購入する（{price_label}）'))
'''
m = re.search(r'        parts = \[\].*?(?=        res_html =)', s, re.S)
print('parts block found', bool(m))
if m:
    s = s[:m.start()] + parts_new + s[m.end():]
p.write_text(s, encoding='utf-8')
patch('article_generator.py', [
    ('冒頭で商品名・型番と価格（', '冒頭で商品名と価格（'),
    ('"spec_rows": [{"item": "型番", "value": "..."}, {"item": "サイズ", "value": "..."}, {"item": "素材", "value": "..."}, {"item": "価格", "value": "..."}, {"item": "送料", "value": "..."}]', '"spec_rows": [{"item": "価格", "value": "..."}, {"item": "サイズ", "value": "..."}, {"item": "素材", "value": "..."}]'),
    ('for need in ["向いている人", "向いていない人", "デメリット"]:', 'for need in ["向く人", "向かない人", "デメリット"]:'),
    ('if need.replace("ている", "") not in text:', 'if need not in text:'),
])
patch('batch_runner.py', [
    ('print(f"Batch finished. Success: {success_count}, Failed: {fail_count}")', 'print(f"Batch finished. Success: {success_count}, Failed: {fail_count}")' + NL + '    if success_count < batch_count:' + NL + '        sys.exit(1)'),
])
print('fix5 done')
