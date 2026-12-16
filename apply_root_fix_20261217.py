import re


def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    if "ROOT_FIX_V7" in s:
        print("already applied v7")
        return
    orig = s
    s = s.replace("導入文（2〜3文。", "導入文（250〜350字・4〜6文。")
    s = s.replace("の本文（2段落程度。段落間は", "の本文（3段落・合計450〜550字。商品説明の具体的な仕様・素材・サイズ等を必ず盛り込む。段落間は")
    s = s.replace("正直な注意点（1〜2段落。", "正直な注意点（2段落・合計300〜400字。")
    s = s.replace("まとめ（2段落程度。", "まとめ（2段落・合計300〜400字。")
    s = s.replace("スペックまとめ（サイズ、容量、重量、電源、機能、価格目安などを簡潔に1項目1行で記載。", "スペックまとめ（サイズ、容量、重量、電源、機能、価格目安などを1項目1行・合計200〜300字で記載。")
    s = s.replace('"maxOutputTokens": 2048', '"maxOutputTokens": 4096')
    s = s.replace("TARGET = 2700", "TARGET = 2350")
    cleanup = '''        # ROOT_FIX_V7: FAQ exactly 3, strip shop-name contamination
        _qp = html.rsplit("<h2>よくある質問（FAQ）</h2>", 1)
        if len(_qp) == 2:
            _h, _f = _qp
            _h = re.sub(r"<h3[^>]*>\\s*Q\\d?\\..*?</h3>\\s*<p[^>]*>\\s*A\\d?\\..*?</p>", "", _h, flags=re.S)
            _h = re.sub(r"<p[^>]*>\\s*(?:<b[^>]*>)?\\s*[QA]\\d?\\..*?</p>", "", _h, flags=re.S)
            _h = _h.replace("Q.", "質問：").replace("Q．", "質問：")
            _seen = [0]
            def _keep3(m):
                _seen[0] += 1
                return "Q." if _seen[0] <= 3 else "質問："
            _f = re.sub(r"Q\\.", _keep3, _f)
            html = _h + "<h2>よくある質問（FAQ）</h2>" + _f
        html = html.replace("楽天市場店", "取扱店")
        title = title.replace("楽天市場店", "").strip()
'''
    anchor = "        return title, html\n"
    assert anchor in s, "return anchor not found"
    s = s.replace(anchor, cleanup + anchor, 1)
    assert s != orig
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v7 applied")


if __name__ == "__main__":
    main()
