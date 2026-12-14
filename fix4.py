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
# 1) price_label定義前参照ブロックを削除
p = pathlib.Path('article_generator.py')
s = p.read_text(encoding='utf-8')
s2 = re.sub(r' *# price extract fallback' + NL + r' *if price_label in .*?' + NL + r' *_m = re\.search.*?' + NL + r' *if _m: price_label = .*?' + NL, '', s, count=1)
print('price bug removed', s2 != s)
p.write_text(s2, encoding='utf-8')
pat = '[0-9,]+' + chr(92) + 's*円|20' + chr(92) + 'd' + chr(92) + 'd[-/年]'
patch('article_generator.py', [
    ('price_label = str(price) if price else "0円"', 'price_label = str(price) if price else "0円"' + NL + '        if price_label in ("0円", "円", ""):' + NL + '            _m = re.search(r"([1-9][0-9,]{2,})円", title + " " + caption)' + NL + '            if _m: price_label = _m.group(1) + "円"'),
    ('商品名・型番・価格などの具体情報を必ず含め', '価格・日付・型番を入れず、読者の悩みや変化で惹きつける独自キャッチコピーにし'),
    ('指名検索（商品名・型番＋口コミ/評判/価格）に強く、読者が「自分の探している商品だ」と一目でわかる記事タイトル', '読者の悩み・変化・得られる結果で惹きつける、記事ごとに文型の違う独自キャッチコピーのタイトル'),
    ('価格情報（{price_str}）がある場合はタイトルに自然に含め、', '価格はタイトルに入れず本文前半で明記するので、タイトルでは'),
    ('if not title:' + NL + '            title = f"{clean_title}の仕様と注意点"' + NL + '        return title', 'if not title or re.search(r"' + pat + '", title) or self._is_title_truncated(title):' + NL + '            return self._build_safe_genre_title({"title": clean_title, "search_keyword": clean_title}, clean_title)' + NL + '        return title'),
    ('# フォールバック：安全な4段落から構成を組み立てる', '# フォールバック：安全な4段落から構成を組み立てる' + NL + '            item["llm_failed"] = True'),
    ('"caution_body": "人気商品のため', '"spec_rows": [{"item": "商品名", "value": clean_title}, {"item": "価格", "value": price_label}, {"item": "販売元", "value": shop_name or "楽天市場"}], "faq_body": "Q. 価格と送料はどこで確認できますか？<br>A. 価格は" + price_label + "です。送料と在庫は販売ページで確認してください。<br><br>Q. サイズや仕様は購入前に確認できますか？<br>A. 商品説明とスペック表で寸法・素材・対応条件を確認してから選ぶのがおすすめです。<br><br>Q. どんな人に向いていますか？<br>A. 価格と使い勝手のバランスを重視する人に向いています。実物を見てから決めたい人は向いていません。", "caution_body": "人気商品のため'),
    ('"lead": fallback_paras[0] if len(fallback_paras) > 0 else', '"lead": (fallback_paras[0] + "<p>向く人：価格と使い勝手のバランスを重視する人。向かない人：実物を確認してから買いたい人。</p>") if len(fallback_paras) > 0 else'),
    ('"sec2_title": "メリット・注意点と失敗しない選び方"', '"sec2_title": "メリット・デメリットと失敗しない注意点"'),
])
patch('auto_poster.py', [
    ('"imageUrls": api_images', '"imageUrls": api_images, "reviewCount": item_data.get("reviewCount", 0), "reviewAverage": item_data.get("reviewAverage", 0), "shopName": item_data.get("shopName", "")'),
    ('if code not in posted_cache and not is_forbidden_item(title, caption)', 'if code not in posted_cache and not is_forbidden_item(title, caption) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl")'),
    ('if item["itemCode"] not in posted_cache and not is_forbidden_item(item.get("title", "")):', 'if item["itemCode"] not in posted_cache and not is_forbidden_item(item.get("title", "")) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl"):'),
    ('blog_title = article_gen.generate_blog_title(generator_input_item)', 'if generator_input_item.get("llm_failed"):' + NL + '        print("LLM failed, skip publish")' + NL + '        return False' + NL + '    blog_title = article_gen.generate_blog_title(generator_input_item)'),
])
patch('batch_runner.py', [
    ('if code not in posted_cache and not is_forbidden_item(title, caption)', 'if code not in posted_cache and not is_forbidden_item(title, caption) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl")'),
    ('if item["itemCode"] not in posted_cache and not is_forbidden_item(item.get("title", "")):', 'if item["itemCode"] not in posted_cache and not is_forbidden_item(item.get("title", "")) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl"):'),
    ('blog_title = article_gen.generate_blog_title(gen_input, genre, keyword)', 'if gen_input.get("llm_failed"):' + NL + '            print("LLM failed, skip product"); posted_cache.add(target_item["itemCode"]); fail_count += 1; continue' + NL + '        blog_title = article_gen.generate_blog_title(gen_input, genre, keyword)'),
    ('validate_article_quality(blog_title, article_html, target_item)', 'validate_article_quality(blog_title, article_html, gen_input)'),
])
print('fix4 done')
