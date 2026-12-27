# -*- coding: utf-8 -*-
"""楽天ブログ生成側の根本修正パッチ（冪等）
- price_label定義順/title_raw未定義の修正
- タイトル価格なしキャッチコピー、文型重複ゲート
- 型番/取得日必須を外し、前半に画像・価格・性能
- CTA楽天リンク一致・最大3、レビュー閾値、価格0円/欠落除外
"""
import ast, re

def replace_func(path, class_name, func_name, new_src):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src); lines = src.splitlines(True); target = None
    for node in tree.body:
        if class_name and isinstance(node, ast.ClassDef) and node.name == class_name:
            for sub in node.body:
                if isinstance(sub, ast.FunctionDef) and sub.name == func_name:
                    target = sub
        elif not class_name and isinstance(node, ast.FunctionDef) and node.name == func_name:
            target = node
    if target is None:
        print(f"NOT FOUND {path} {class_name}.{func_name}"); return False
    indent = " " * target.col_offset
    body = "".join(indent + ln if ln.strip() else ln for ln in new_src.strip().splitlines(True))
    if not body.endswith("\n"): body += "\n"
    open(path, "w", encoding="utf-8").write("".join(lines[:target.lineno-1]) + body + "".join(lines[target.end_lineno:]))
    print(f"replaced {path} {class_name}.{func_name}"); return True

def sub(path, old, new):
    src = open(path, encoding="utf-8").read()
    if old in src:
        open(path, "w", encoding="utf-8").write(src.replace(old, new)); print(f"sub ok {path}: {old[:50]}")
    else:
        print(f"sub MISS {path}: {old[:80]}")

def regex_sub(path, pattern, repl, flags=0):
    src = open(path, encoding="utf-8").read()
    new, n = re.subn(pattern, (lambda m: repl), src, flags=flags)
    if n:
        open(path, "w", encoding="utf-8").write(new); print(f"regex ok {path} x{n}: {pattern[:50]}")
    else:
        print(f"regex MISS {path}: {pattern[:80]}")

G = "article_generator.py"
# --- price_label定義順バグ修正 ---
regex_sub(G, r"        # price extract fallback.*?price_label = f\"\{price_val:,\}円\" if price_val else \"\"\n",
    "        price_val = 0\n"
    "        try:\n"
    "            price_val = int(re.sub(r'[^0-9]', '', str(price)) or 0)\n"
    "        except Exception:\n"
    "            price_val = 0\n"
    "        if not price_val:\n"
    "            m = re.search(r'([1-9][0-9,]{2,})\\s*円', title + ' ' + caption)\n"
    "            if m:\n"
    "                price_val = int(m.group(1).replace(',', ''))\n"
    "        price_label = f'{price_val:,}円' if price_val else ''\n", re.S)
# --- プロンプト: 型番/取得日必須を外す ---
for old, new in [
    ("商品名・型番・価格情報", "商品名・価格情報"),
    ("（{today_str}時点）", ""),
    ("型番は商品タイトル・説明文から抽出できる場合のみ書き、抽出できない場合は「販売ページでご確認ください」ではなく型番の言及自体を省略してください。",
     "型番はiPadなど世代で性能が変わる電子機器の場合のみ書き、それ以外は型番に言及しないでください。取得日は書かないでください。"),
    ('"spec_rows": [["商品名", "..."], ["型番", "..."], ["参考価格", "..."], ["サイズ・容量", "..."], ["主な機能・素材", "..."]]',
     '"spec_rows": [["商品名", "..."], ["参考価格", "..."], ["サイズ・容量", "..."], ["主な機能・素材", "..."]]'),
    ("lead: 商品名・型番・参考価格（{price_label}）・向く人/向かない人を冒頭で明記した導入文",
     "lead: 商品名・参考価格（{price_label}）・向く人/向かない人を冒頭で明記した導入文。性能が良いと何が嬉しいかも伝える"),
    ("価格は「{price_label}（{today_str}時点）」と明記", "価格は「{price_label}」と明記"),
    ("タイトルには商品名・型番・価格を必ず含めてください", "タイトルに価格・日付・型番は入れないでください。価格は本文前半で明記します"),
    ("魅力的なキャッチコピーと商品名・価格を組み合わせ", "読者の悩み・変化・意外性で惹きつける独自キャッチコピーにし、商品が何か想像できる形で"),
]:
    sub(G, old, new)
# CTAラベルから時点を除去
regex_sub(G, r"（\{today_str\}時点 \{price_label\}）", "（{price_label}）")
regex_sub(G, r"\{today_str\}時点", "")
# spec_rowsから型番/取得日/0円行を除外
sub(G, """            if not label or not value:
                continue""",
       """            if not label or not value:
                continue
            if any(w in label for w in ["型番", "取得日", "情報取得"]) or "0円" in value:
                continue""")
# フォールバックにspec_rows/FAQを最初から入れる
sub(G, '"caution": "設置スペースと使用条件を事前に確認してください。",',
       '"caution": "設置スペースと使用条件を事前に確認してください。", "spec_rows": [["商品名", clean_title], ["参考価格", price_label], ["カテゴリー", genre]], "faq_body": f"<h3>Q1. 価格に送料は含まれますか？</h3><p>A1. 表示価格は{price_label}です。送料やポイントは販売ページの条件で変わるため、注文前に合計金額を確認してください。</p><h3>Q2. 保証や返品はどうなっていますか？</h3><p>A2. 初期不良や返品の条件は販売店ごとに異なります。注文前に保証期間と返品条件を確認しておくと安心です。</p><h3>Q3. サイズが合うか心配です</h3><p>A3. 設置場所の幅・奥行き・高さを測り、商品サイズと比べてから注文するのが確実です。</p>",')
# 構成順: PR→画像→価格ボックス→lead→性能(sec2)→CTA1→スペック→画像2→sec3→CTA2→FAQ→まとめ→CTA3
# 既存parts組み立てを正規表現で置換（失敗時はログで分かる）
regex_sub(G, r"        parts\.append\(f'<p><strong>PR</strong>.*?\)\n.*?parts\.append\(make_cta\(cta_label_3\)\)\n",
    "        parts.append('<p><strong>PR</strong></p>')\n"
    "        if image_urls:\n"
    "            parts.append(make_img(image_urls[0], clean_title))\n"
    "        parts.append(f'<div style=\"background:#fff8e1;border:2px solid #f0c040;border-radius:8px;padding:16px;margin:16px 0;text-align:center;\"><div style=\"font-weight:bold;\">{clean_title}</div><div style=\"font-size:1.6em;font-weight:bold;color:#bf0000;\">{price_label}</div></div>')\n"
    "        if data.get('lead'):\n"
    "            parts.append(f\"<p>{data['lead']}</p>\")\n"
    "        if data.get('sec2_title'):\n"
    "            parts.append(f\"<h2>{data['sec2_title']}</h2>\")\n"
    "        if data.get('sec2_body'):\n"
    "            parts.append(data['sec2_body'])\n"
    "        parts.append(make_cta(cta_label_1))\n"
    "        if spec_html:\n"
    "            parts.append(spec_html)\n"
    "        if len(image_urls) > 1:\n"
    "            parts.append(make_img(image_urls[1], clean_title))\n"
    "        if data.get('sec3_title'):\n"
    "            parts.append(f\"<h2>{data['sec3_title']}</h2>\")\n"
    "        if data.get('sec3_body'):\n"
    "            parts.append(data['sec3_body'])\n"
    "        if data.get('caution'):\n"
    "            parts.append(f\"<p>{data['caution']}</p>\")\n"
    "        parts.append(make_cta(cta_label_2))\n"
    "        if data.get('faq_title'):\n"
    "            parts.append(f\"<h2>{data['faq_title']}</h2>\")\n"
    "        if data.get('faq_body'):\n"
    "            parts.append(data['faq_body'])\n"
    "        if data.get('summary_title'):\n"
    "            parts.append(f\"<h2>{data['summary_title']}</h2>\")\n"
    "        if data.get('summary_body'):\n"
    "            parts.append(f\"<p>{data['summary_body']}</p>\")\n"
    "        parts.append(make_cta(cta_label_3))\n", re.S)

SAFE_TITLE = r'''
def _build_safe_genre_title(self, item, clean_title, genre, keyword):
    import hashlib
    noun = keyword.split()[-1] if keyword else genre
    hooks = [
        f"毎日の{noun}選び、もう迷いたくない人へ。「{clean_title}」が選ばれる理由",
        f"「{clean_title}」、使ってみて分かった{noun}の新しい当たり前",
        f"{noun}の不満はこれで終わり？「{clean_title}」の実力を確かめた",
        f"地味にすごい{noun}。「{clean_title}」が暮らしを変えるポイント",
        f"買う前に知りたい「{clean_title}」の本音。向く人・向かない人を正直に",
        f"{noun}をもっとラクに。「{clean_title}」で毎日の手間が減る理由",
        f"写真で気になった「{clean_title}」。性能と使い勝手を掘り下げた",
        f"失敗したくない{noun}選び。「{clean_title}」は本当に買いなのか",
        f"「{clean_title}」が人気なのは偶然じゃない。{noun}の決め手を解説",
        f"朝のバタバタが変わる？「{clean_title}」の使い勝手をチェック",
        f"{noun}の常識を疑ってみた。「{clean_title}」という選択肢",
        f"長く使える{noun}を探して。「{clean_title}」にたどり着いた理由",
    ]
    seed = int(hashlib.md5((clean_title + keyword).encode()).hexdigest()[:8], 16)
    existing = item.get("existing_titles") or []
    def sig(t):
        import re as _re
        return _re.sub(r"「[^」]+」", "「X」", t)
    for i in range(len(hooks)):
        t = hooks[(seed + i) % len(hooks)]
        if len(t) > 60:
            continue
        if any(sig(t) == sig(e) for e in existing if e):
            continue
        return t
    return hooks[seed % len(hooks)][:60]
'''
replace_func(G, "ArticleGenerator", "_build_safe_genre_title", SAFE_TITLE)

VALIDATE = r'''
def validate_article_quality(self, title, html, item=None):
    import re as _re
    errors = []
    title = (title or "").strip(); html = html or ""
    text = _re.sub(r"<[^>]+>", " ", html)
    if len(title) < 12:
        errors.append("タイトルが短すぎる")
    if _re.search(r"[0-9,]+\\s*円|[￥¥]\\s*[0-9]", title):
        errors.append("タイトルに価格が含まれている")
    if _re.search(r"20\\d\\d[-/年]", title):
        errors.append("タイトルに日付が含まれている")
    for p in ["購入前に知っておきたい", "スペック・デメリット・価格", "徹底レビュー", "完全ガイド", "おすすめランキング"]:
        if p in title:
            errors.append(f"テンプレタイトル文型: {p}")
    def sig(t):
        t = _re.sub(r"「[^」]+」", "「X」", t or "")
        return _re.sub(r"[0-9,]+", "#", t)
    for other in ((item or {}).get("existing_titles") or []):
        if other and other != title and sig(title) == sig(other):
            errors.append("同日タイトル文型が重複"); break
    if "PR" not in html[:600]:
        errors.append("PR表記が冒頭にない")
    if _re.search(r"(?<![0-9,])0\\s*円", text):
        errors.append("価格0円が含まれている")
    if not _re.search(r"[1-9][0-9,]{2,}\\s*円", text):
        errors.append("価格が本文にない")
    half = html[:max(1, len(html)//2)]; half_text = _re.sub(r"<[^>]+>", " ", half)
    if "<img" not in half:
        errors.append("前半に商品画像がない")
    if not _re.search(r"[1-9][0-9,]{2,}\\s*円", half_text):
        errors.append("前半に価格がない")
    if not any(w in half_text for w in ["性能", "使い勝手", "便利", "メリット", "できる", "機能", "快適", "時短", "手間"]):
        errors.append("前半に性能/使い勝手の説明がない")
    for need in ["向いている人", "向いていない人", "デメリット"]:
        if need not in text and need.replace("ている", "") not in text:
            errors.append(f"{need}がない")
    if "FAQ" not in text and "よくある質問" not in text:
        errors.append("FAQがない")
    else:
        q = len(_re.findall(r"Q[0-9]?[.．:：]", text)); a = len(_re.findall(r"A[0-9]?[.．:：]", text))
        if q < 2 or a < 2:
            errors.append(f"FAQの質問/回答が不足 Q={q} A={a}")
    for bad in ["情報取得日", "取得日", "プレースホルダ", "{{TODO}}", "Lorem", "○○", "△△"]:
        if bad in text:
            errors.append(f"不要/プレースホルダ表現: {bad}")
    if _re.search(r"<li>\\s*</li>", html):
        errors.append("空の箇条書きがある")
    anchors = _re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, _re.S | _re.I)
    ctas = [(h, _re.sub(r"<[^>]+>", "", i).strip()) for h, i in anchors if any(w in _re.sub(r"<[^>]+>", "", i) for w in ["楽天", "Amazon", "Yahoo", "チェック", "見る", "購入"])]
    if len(ctas) > 3:
        errors.append(f"CTAが多すぎる: {len(ctas)}箇所")
    if not ctas:
        errors.append("CTAがない")
    for href, label in ctas:
        if "rakuten.co.jp" not in href.lower():
            errors.append(f"CTA不一致: 楽天ブログなのに非楽天リンク {href[:60]}")
        if "Amazon" in label or "Yahoo" in label:
            errors.append(f"CTA不一致: ラベル {label[:30]}")
    return (len(errors) == 0, errors)
'''
replace_func(G, "ArticleGenerator", "validate_article_quality", VALIDATE)

# generate_blog_title: 価格入り/テンプレなら安全タイトルへ
sub(G, "title = self.validate_and_fix_title(title, item, clean_title, genre, keyword)",
       """import re as _re2
        if _re2.search(r'[0-9,]+円', title) or len(title) < 12:
            title = self._build_safe_genre_title(item, clean_title, genre, keyword)
        title = self.validate_and_fix_title(title, item, clean_title, genre, keyword)""")

# --- auto_poster: レビュー閾値・価格・画像フィルタ ---
A = "auto_poster.py"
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
sub(A, '"hits": 10,', '"hits": 30,')
sub(A, '"sort": "standard",', '"sort": "-reviewCount",')

# --- batch_runner: 同日タイトル追跡、品質不合格商品は再試行しない ---
B = "batch_runner.py"
sub(B, "    success_count = 0", "    success_count = 0\n    used_titles = []")
sub(B, '"search_keyword": keyword', '"search_keyword": keyword, "existing_titles": used_titles')
sub(B, """            if not q_ok:
                print(f"Quality Gate FAILED for item! Skipping. Errors: {q_errs}")
                continue""",
       """            if not q_ok:
                print(f"Quality Gate FAILED for item! Skipping. Errors: {q_errs}")
                posted_cache.add(target_item["itemCode"])
                fail_count += 1
                continue""")
sub(B, "                success_count += 1", "                success_count += 1\n                used_titles.append(blog_title)")
# 待ち時間は成功件数ベースに
sub(B, "        if i < batch_count:", "        if success_count < batch_count:")
print("fix_rakuten done")

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass
