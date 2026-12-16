def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V7" in s
    if "ROOT_FIX_V8" in s:
        print("already applied v8")
        return
    orig = s
    s = s.replace("ROOT_FIX_V7", "ROOT_FIX_V8")
    s = s.replace("TARGET = 2350", "TARGET = 2280")
    s = s.replace("合計450〜550字", "合計500〜600字")
    pairs = [
        ("設置予定場所の幅・奥行き・高さ", "使用条件"),
        ("設置場所の幅や奥行き", "使用条件"),
        ("置く場所や使う場面の広さ", "使う場面"),
        ("置く場所", "使う場面"),
        ("幅・奥行き・高さ", "仕様"),
        ("既存の家具や収納スペースとの調和", "普段の使い方との相性"),
        ("家具や収納スペース", "普段の使い方"),
        ("収納効率", "使い勝手"),
        ("配置や収納方法", "使い方"),
        ("設置環境との相性", "使用環境との相性"),
        ("設置予定スペースと照らし合わせて", "用途と照らし合わせて"),
        ("設置予定スペース", "用途"),
        ("耐荷重", "対応条件"),
        ("掃除のしやすさ", "手入れのしやすさ"),
        ("掃除", "手入れ"),
        ("採寸", "確認"),
    ]
    for a, b in pairs:
        s = s.replace(a, b)
    assert s != orig
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v8 applied")


if __name__ == "__main__":
    main()
