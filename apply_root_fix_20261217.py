def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V8" in s
    if "ROOT_FIX_V9" in s:
        print("already applied v9")
        return
    orig = s
    s = s.replace("ROOT_FIX_V8", "ROOT_FIX_V9")
    s = s.replace("TARGET = 2280", "TARGET = 2250")
    s = s.replace("導入文（250〜350字・4〜6文。", "導入文（350〜450字・6〜8文。")
    s = s.replace("合計500〜600字", "合計700〜800字")
    s = s.replace("正直な注意点（2段落・合計300〜400字。", "正直な注意点（3段落・合計450〜550字。")
    s = s.replace("まとめ（2段落・合計300〜400字。", "まとめ（3段落・合計450〜550字。")
    s = s.replace("合計200〜300字で記載", "合計300〜400字で記載")
    s = s.replace('"maxOutputTokens": 4096', '"maxOutputTokens": 8192')
    s = s.replace('mid = (f"<h2>{_html.escape(short)}を買う前に押さえたいこと</h2>" + "".join(add)) if add else ""', 'mid = "".join(add) if add else ""')
    assert s != orig
    assert "買う前に押さえたいこと</h2>" not in s
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v9 applied")


if __name__ == "__main__":
    main()
