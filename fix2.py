# -*- coding: utf-8 -*-
"""楽天実物コードに合わせた第2パッチ"""
import re

def sub(path, old, new):
    src = open(path, encoding="utf-8").read()
    if old in src:
        open(path, "w", encoding="utf-8").write(src.replace(old, new)); print(f"sub ok {path}: {old[:60]}")
    else:
        print(f"sub MISS {path}: {old[:90]}")

def regex_sub(path, pattern, repl, flags=0):
    src = open(path, encoding="utf-8").read()
    new, n = re.subn(pattern, lambda m: repl, src, flags=flags)
    if n:
        open(path, "w", encoding="utf-8").write(new); print(f"regex ok {path} x{n}: {pattern[:60]}")
    else:
        print(f"regex MISS {path}: {pattern[:90]}")

G = "article_generator.py"
# price_label定義順/title_raw未定義を修正（実コード）
regex_sub(G, r"        # 価格フォールバック.*?        price_label = f\"\{price_val:,\}円\" if price_val else \"\"\n",
    "        price_val = 0\n"
    "        try:\n"
    "            price_val = int(re.sub(r'[^0-9]', '', str(price)) or 0)\n"
    "        except Exception:\n"
    "            price_val = 0\n"
    "        if not price_val:\n"
    "            _m = re.search(r'([1-9][0-9,]{2,})\\s*円', title + ' ' + caption)\n"
    "            if _m:\n"
    "                price_val = int(_m.group(1).replace(',', ''))\n"
    "        price_label = f'{price_val:,}円' if price_val else ''\n", re.S)
# safe titleシグネチャ互換
sub(G, "def _build_safe_genre_title(self, item, clean_title, genre, keyword):",
       "def _build_safe_genre_title(self, item, clean_title=None, genre='', keyword=''):\n        clean_title = clean_title or self._extract_clean_title(item.get('title','')) or genre or '暮らしのアイテム'\n        keyword = keyword or item.get('search_keyword') or genre")
# プロンプト実文字列
for old, new in [
    ("商品名・型番: {clean_title}", "商品名: {clean_title}"),
    ("lead: 商品名・型番と価格（{price_label}）に触れ", "lead: 商品名と価格（{price_label}）に触れ"),
    ('"spec_rows": [["項目名", "値"], ...] の形式で5行前後。項目は商品名/型番/サイズ・容量/カラー/参考価格など',
     '"spec_rows": [["項目名", "値"], ...] の形式で5行前後。項目は商品名/サイズ・容量/カラー/参考価格など。型番は世代で性能が変わる電子機器のみ、取得日は書かない'),
    ("""あなたは楽天ブログのアフィリエイト記事タイトル生成の専門家です。読者がクリックしたくなる魅力的なタイトルを生成してください。""",
     """あなたは楽天ブログの記事タイトル生成の専門家です。価格・日付・型番を入れず、読者の悩み・変化・意外性で惹きつける独自キャッチコピーを生成してください。価格は本文前半で明記します。"""),
    ("タイトルには商品名・型番・価格を必ず含めてください", "タイトルに価格・日付・型番は入れないでください"),
    ("価格は「{price_label}（{today_str}時点）」と明記", "価格は「{price_label}」と明記"),
    ("（{today_str}時点 {price_label}）", "（{price_label}）"),
    ("{today_str}時点", ""),
]:
    sub(G, old, new)
# spec_rows 型番/取得日/0円除外
sub(G, """            if label and value:
                spec_rows_html += f"<tr><th>{label}</th><td>{value}</td></tr>"""",
       """            if label and value and not any(w in label for w in ["型番", "取得日", "情報取得"]) and "0円" not in value:
                spec_rows_html += f"<tr><th>{label}</th><td>{value}</td></tr>"""")
# フォールバックにspec_rows/faq_body/sec2デメリットを入れる
sub(G, '"caution_body": f"<p>設置スペースや使用条件は、購入前に販売ページでご確認ください。{genre}として使う場合は、サイズや対応条件を事前にチェックしておくと安心です。</p>",',
       '"caution_body": f"<p>設置スペースや使用条件は、購入前に販売ページでご確認ください。{genre}として使う場合は、サイズや対応条件を事前にチェックしておくと安心です。</p>", "spec_rows": [["商品名", clean_title], ["参考価格", price_label], ["カテゴリー", genre]], "faq_body": f"<h3>Q1. 価格に送料は含まれますか？</h3><p>A1. 表示価格は{price_label}です。送料やポイントは販売ページの条件で変わるため、注文前に合計金額を確認してください。</p><h3>Q2. 保証や返品はどうなっていますか？</h3><p>A2. 初期不良や返品の条件は販売店ごとに異なります。注文前に保証期間と返品条件を確認しておくと安心です。</p><h3>Q3. サイズが合うか心配です</h3><p>A3. 設置場所の幅・奥行き・高さを測り、商品サイズと比べてから注文するのが確実です。</p>",')
# 構成順: PR→画像→価格ボックス→lead→CTA1→性能(sec2)→スペック→画像2→CTA2→sec3→FAQ→まとめ→CTA3
regex_sub(G, r"        parts\.append\(f'<p><strong>PR</strong>.*?\)\n.*?        parts\.append\(make_cta\(cta_label_3\)\)\n",
    "        parts.append('<p><strong>PR</strong></p>')\n"
    "        if image_urls:\n"
    "            parts.append(make_img(image_urls[0], clean_title))\n"
    "        parts.append(f'<div style=\"background:#fff8e1;border:2px solid #f0c040;border-radius:8px;padding:16px;margin:16px 0;text-align:center;\"><div style=\"font-weight:bold;\">{clean_title}</div><div style=\"font-size:1.6em;font-weight:bold;color:#bf0000;\">{price_label}</div></div>')\n"
    "        if data.get('lead'):\n"
    "            parts.append(f\"<p>{data['lead']}</p>\")\n"
    "        parts.append(make_cta(cta_label_1))\n"
    "        if data.get('sec2_title'):\n"
    "            parts.append(f\"<h2>{data['sec2_title']}</h2>\")\n"
    "        if data.get('sec2_body'):\n"
    "            parts.append(data['sec2_body'])\n"
    "        if spec_html:\n"
    "            parts.append(spec_html)\n"
    "        if len(image_urls) > 1:\n"
    "            parts.append(make_img(image_urls[1], clean_title))\n"
    "        parts.append(make_cta(cta_label_2))\n"
    "        if data.get('sec3_title'):\n"
    "            parts.append(f\"<h2>{data['sec3_title']}</h2>\")\n"
    "        if data.get('sec3_body'):\n"
    "            parts.append(data['sec3_body'])\n"
    "        if data.get('caution_body'):\n"
    "            parts.append(data['caution_body'])\n"
    "        if data.get('faq_title'):\n"
    "            parts.append(f\"<h2>{data['faq_title']}</h2>\")\n"
    "        if data.get('faq_body'):\n"
    "            parts.append(data['faq_body'])\n"
    "        if len(image_urls) > 2:\n"
    "            parts.append(make_img(image_urls[2], clean_title))\n"
    "        if data.get('summary_title'):\n"
    "            parts.append(f\"<h2>{data['summary_title']}</h2>\")\n"
    "        if data.get('summary_body'):\n"
    "            parts.append(data['summary_body'])\n"
    "        parts.append(make_cta(cta_label_3))\n", re.S)
# validate_and_fix_title: 価格入り/テンプレを安全タイトルへ（実シグネチャ）
sub(G, """    def validate_and_fix_title(self, title, clean_title=""):
        title = re.sub(r"【.*?】", "", title).strip()""",
       """    def validate_and_fix_title(self, title, clean_title="", item=None):
        title = re.sub(r"【.*?】", "", title or "").strip()
        if re.search(r"[0-9,]+円", title) or len(title) < 12 or "購入前に知っておきたい" in title:
            return self._build_safe_genre_title(item or {}, clean_title or title)""")

# ---------- auto_poster ----------
A = "auto_poster.py"
sub(A, '"sort": "standard",', '"sort": "-reviewCount",')
sub(A, '"hits": 10,', '"hits": 30,')
regex_sub(A, r"        for item in items:\n.*?            out\.append\(\{.*?\}\)\n",
    "        for item in items:\n"
    "            price = item.get('itemPrice') or 0\n"
    "            rc = item.get('reviewCount') or 0\n"
    "            ra = item.get('reviewAverage') or 0\n"
    "            if not price or price <= 0 or rc < 30 or ra < 4.0:\n"
    "                continue\n"
    "            imgs = item.get('mediumImageUrls') or []\n"
    "            if not imgs:\n"
    "                continue\n"
    "            out.append({\n"
    "                'title': item.get('itemName', ''),\n"
    "                'price': f'{price:,}円',\n"
    "                'itemCode': item.get('itemCode', ''),\n"
    "                'affiliateUrl': item.get('affiliateUrl') or item.get('itemUrl', ''),\n"
    "                'itemCaption': item.get('itemCaption', ''),\n"
    "                'mediumImageUrls': imgs,\n"
    "                'reviewCount': rc, 'reviewAverage': ra,\n"
    "                'shopName': item.get('shopName', ''),\n"
    "            })\n"
    "        out.sort(key=lambda x: x.get('reviewCount', 0), reverse=True)\n", re.S)
sub(A, "blog_title = article_gen.validate_and_fix_title(blog_title, clean_title)",
       "blog_title = article_gen.validate_and_fix_title(blog_title, clean_title, gen_input)")

# ---------- batch_runner ----------
B = "batch_runner.py"
sub(B, "q_ok, q_errs = article_gen.validate_article_quality(blog_title, article_content, target_item)",
       "q_ok, q_errs = article_gen.validate_article_quality(blog_title, article_content, gen_input)")
sub(B, "blog_title = article_gen.validate_and_fix_title(blog_title, clean_title)",
       "blog_title = article_gen.validate_and_fix_title(blog_title, clean_title, gen_input)")
print("rakuten fix2 done")
