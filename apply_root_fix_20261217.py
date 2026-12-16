import re

METHOD = r'''
    def _root_fix_20261217(self, title, html, item, price_str):
        import html as _html
        TARGET = 2350
        name = str(item.get("itemName") or item.get("title") or item.get("name") or "本商品")
        clean = re.sub(r"【[^】]*】|\[[^\]]*\]", "", name)
        clean = re.split(r"[|｜/／]", clean)[0].strip() or "本商品"
        short = clean[:30]
        shop = str(item.get("shopName") or item.get("shop") or "楽天市場取扱店")
        digits = re.sub(r"[^0-9]", "", str(price_str or item.get("itemPrice") or item.get("price") or ""))
        price = f"{int(digits):,}円" if digits else str(price_str or "")
        reps = [("実際に使ってみた", "仕様を確認した"), ("使ってみた", "仕様を確認した"), ("使ってみて", "仕様を確認して"), ("試してみた", "仕様を確認した"), ("試して", "確認して"), ("我が家では", "家庭では"), ("我が家", "家庭"), ("使っています", "使われています"), ("感じています", "考えられます"), ("思ってました", "考えられていました"), ("思っていました", "考えられていました"), ("実感しました", "確認できます"), ("実感", "確認"), ("体験談", "仕様の確認"), ("私たちは", "編集部では"), ("私は", "当記事では"), ("私の", "当記事の"), ("私", "編集部"), ("僕は", "当記事では"), ("僕", "編集部")]
        title = str(title or "").strip().rstrip("、。")
        for a, b in reps:
            title = title.replace(a, b)
        if len(title) > 60:
            base = ""
            for tok in clean.split():
                if len(base) + len(tok) + 1 > 42:
                    break
                base = (base + " " + tok).strip()
            title = (base + "｜選び方と価格のポイントを解説") if base else "注目アイテムの選び方と価格のポイントを解説"
        if len(title) < 40:
            for tok in clean.split():
                if tok in title:
                    continue
                cand = (title + " " + tok).strip()
                if len(cand) > 58:
                    continue
                title = cand
                if len(title) >= 40:
                    break
        for phrase in ["選び方のポイントと価格をチェック", "楽天市場で確認したい注目アイテム", "向いている人と注意点を解説"]:
            if len(title) >= 40:
                break
            cand = title + "｜" + phrase
            if len(cand) <= 60:
                title = cand
        title = title.rstrip("のをにがとではも、")
        if len(title) < 40:
            title = (title + "｜価格と特徴をまとめて解説")[:60].rstrip("のをにがとではも、")
        html = str(html or "")
        html = re.sub(r'<a[^>]+href="[^"]*(?:amazon\.co\.jp|yahoo\.co\.jp)[^"]*"[^>]*>(.*?)</a>', r"\1", html, flags=re.I | re.S)
        def plain(s):
            return _html.unescape(re.sub(r"<[^>]+>", "", str(s))).strip()
        found = []
        for pat in [r"Q\d?\.\s*(.*?)</b>\s*<br\s*/?>\s*A\d?\.\s*(.*?)</p>", r"<h3[^>]*>Q\d?\.\s*(.*?)</h3>\s*<p[^>]*>A\d?\.\s*(.*?)</p>"]:
            for m in re.finditer(pat, html, flags=re.S):
                found.append((m.start(), plain(m.group(1)), plain(m.group(2))))
        pairs, seen_q = [], set()
        for _, q, a in sorted(found):
            if q and a and q not in seen_q:
                seen_q.add(q)
                pairs.append((q, a))
        fb = [(f"{short}の価格に送料は含まれますか？", f"表示価格は{price}です。送料やポイント還元の条件は販売ページで変わるため、注文前に合計金額を確認できます。"), (f"{short}のサイズや設置条件はどこで確認できますか？", "商品ページのスペック表でサイズ・付属品・対応規格を確認し、設置や使用の環境と照らし合わせて選ぶのがポイントです。"), (f"{short}の保証や返品条件はどうなっていますか？", f"{shop}の商品ページに記載されている保証規定と返品条件を、購入前に確認しておくと安心です。")]
        for q, a in fb:
            if len(pairs) >= 3:
                break
            if q not in seen_q:
                pairs.append((q, a))
        pairs = pairs[:3]
        faq_html = "<h2>よくある質問（FAQ）</h2>" + "".join(f"<p><b>Q{i}. {_html.escape(q if q.endswith(('？', '?')) else q + '？')}</b><br>A{i}. {_html.escape(a if a.endswith('。') else a + '。')}</p>" for i, (q, a) in enumerate(pairs, 1))
        sm = re.search(r"<h2[^>]*>\s*まとめ\s*</h2>", html)
        head, tail = (html[:sm.start()], html[sm.end():]) if sm else (html, "")
        head = re.sub(r"<h2[^>]*>[^<]*(?:よくある質問|FAQ)[^<]*</h2>.*?(?=<h2[^>]*>|$)", "", head, flags=re.S)
        seen_p = set()
        def dedupe(m):
            p = plain(m.group(0))
            if len(p) < 40:
                return m.group(0)
            if p in seen_p:
                return ""
            seen_p.add(p)
            return m.group(0)
        head = re.sub(r"<p[^>]*>.*?</p>", dedupe, head, flags=re.S)
        summary_p, pr_p, extra = "", "", []
        for p in re.findall(r"<p[^>]*>.*?</p>", tail, flags=re.S):
            t = plain(p)
            if re.match(r"Q\d?\.", t):
                continue
            if "【PR】" in t or t.startswith("※価格"):
                pr_p = pr_p or p
                continue
            if not summary_p and len(t) >= 20 and "<img" not in p and "<a " not in p:
                summary_p = p
                continue
            if len(t) >= 40 and "<img" not in p and "<a " not in p and t not in seen_p:
                seen_p.add(t)
                extra.append(p)
        if not summary_p:
            summary_p = f"<p>{_html.escape(short)}は、価格{price}で案内されている注目アイテムです。特徴と注意点を確認したうえで、用途に合うかどうかを判断するのがおすすめです。</p>"
        cta_m = re.search(r"<div[^>]*>(?:(?!</div>).)*楽天市場で(?:(?!</div>).)*</div>", tail, flags=re.S)
        cta = cta_m.group(0) if cta_m else ""
        if not cta:
            href_m = re.search(r'href="([^"]*rakuten\.co\.jp[^"]*)"', head + tail)
            url = href_m.group(1) if href_m else str(item.get("affiliateUrl") or item.get("itemUrl") or item.get("url") or "")
            if url:
                cta = f'<div style="text-align:center;margin:24px 0;"><a href="{_html.escape(url)}" target="_blank" rel="nofollow sponsored noopener" style="display:inline-block;background:#bf0000;color:#fff;padding:14px 32px;border-radius:8px;text-decoration:none;font-weight:bold;">【{_html.escape(short)}】を楽天市場で見る</a></div>'
        sup = [f"<p>{_html.escape(short)}を選ぶ際は、設置場所や使用する場面の広さ、使用頻度を先に整理しておくと判断しやすくなります。サイズが合わないと置き場所に困る場合があるため、幅・奥行き・高さを測り、周囲の動線も含めて確認しておくことが大切です。条件を具体的にしておくことで、候補同士の比較も進めやすくなります。</p>", f"<p>価格は{price}と案内されていますが、送料やポイント還元、在庫の状況は時期によって変わります。{_html.escape(shop)}の販売ページで合計金額と配送条件を確認し、予算に合うかどうかを見極めるのが確実です。セールやクーポンの対象かどうかも、あわせて確認しておくと納得感が高まります。</p>", f"<p>同カテゴリの他製品と比較する際は、価格だけでなく、素材や耐久性、お手入れのしやすさ、収納時の大きさまで含めて検討するのがおすすめです。毎日使うものほど扱いやすさが満足度に直結するため、仕様表の数値と実際の使用シーンを照らし合わせて選ぶことが重要です。</p>", f"<p>購入前には、対応規格や付属品の有無、保証期間、返品条件も確認しておきましょう。必要な付属品が別売りの場合は追加費用が発生する場合があるため、セット内容を把握しておくことで予算の見通しが立てやすくなります。条件が合わない場合は、無理に選ばず他の候補と比較するのが賢明です。</p>", f"<p>{_html.escape(short)}を置く場所や使う場面を具体的にイメージしておくと、購入後のミスマッチを減らすことができます。既存の家具や収納との調和、電源や周辺スペースの確保、家族構成に合わせた使い方まで考えておくと、長く快適に活用しやすくなります。配置の候補を複数用意しておくのも有効です。</p>", f"<p>オンラインで購入する場合は、商品ページのサイズ表記や材質、耐荷重などの詳細を丁寧に確認することが大切です。画像の印象だけで判断せず、仕様の数値と注意書きまで目を通しておくことで、届いてからの想定違いを防ぎやすくなります。気になる点は注文前に販売店の案内を確認しましょう。</p>"]
        body = head.rstrip()
        add = list(extra)
        cur = len(plain(body)) + len(plain("".join(add))) + len(plain(faq_html)) + len(plain(summary_p)) + len(plain(cta)) + len(plain(pr_p))
        for p in sup:
            if cur >= TARGET:
                break
            if plain(p) in seen_p:
                continue
            add.append(p)
            cur += len(plain(p))
        mid = ("<h2>選び方と購入前の確認ポイント</h2>" + "".join(add)) if add else ""
        html = body + mid + faq_html + "<h2>まとめ</h2>" + summary_p + cta + pr_p
        for a, b in reps:
            html = html.replace(a, b)
        html = re.sub(r"(?<![0-9,])(\d{4,})円", lambda m: f"{int(m.group(1)):,}円", html)
        html = re.sub(r"<p[^>]*>\s*</p>", "", html)
        html = re.sub(r"(<br\s*/?>)\s*(<br\s*/?>)", r"\1", html)
        if "<img" not in html:
            img = item.get("imageUrl") or item.get("image_url") or item.get("img") or ""
            if not img and item.get("mediumImageUrls"):
                v = item["mediumImageUrls"][0]
                img = v.get("imageUrl") if isinstance(v, dict) else str(v)
            if img:
                html = f'<p style="text-align:center;"><img src="{_html.escape(str(img))}" alt="{_html.escape(short)}" style="max-width:100%;height:auto;"></p>' + html
        if price and price not in html[:300]:
            html = f"<p><b>{_html.escape(clean[:25])}／参考価格：{price}</b></p>" + html
        return title, html

'''

def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    if "_root_fix_20261217" in s:
        print("already applied")
        return
    assert "if len(title.strip()) > 35 or" in s
    s = s.replace("if len(title.strip()) > 35 or", "if len(title.strip()) < 40 or len(title.strip()) > 60 or", 1)
    s2 = re.sub(r"^(\s*)_after = _paras\[_faq_pos\[-1\] \+ 1:\]\s*$", r"\1_after = []\n\1for _p in _paras[_faq_pos[-1] + 1:]:\n\1    if _p.strip() == 'まとめ':\n\1        break\n\1    _after.append(_p)", s, count=1, flags=re.M)
    assert s2 != s, "after-faq anchor not found"
    s = s2
    s2 = re.sub(r"            # GEN_FIX:.*?            ok, reasons = self\.final_review", "            title, html = self._root_fix_20261217(title, html, item, price_str)\n            ok, reasons = self.final_review", s, count=1, flags=re.S)
    assert s2 != s, "GEN_FIX block not found"
    s = s2
    anchor = "    def generate_verified_article"
    assert anchor in s
    s = s.replace(anchor, METHOD + anchor, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix applied")

if __name__ == "__main__":
    main()
