def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V12" in s
    if "ROOT_FIX_V13" in s:
        print("already applied v13")
        return
    s = s.replace("ROOT_FIX_V12", "ROOT_FIX_V13")
    open(path, "w", encoding="utf-8").write(s)
    a = open("auto_poster.py", encoding="utf-8").read()
    orig = a
    a = a.replace("all_categories = list(EXPANDED_CATEGORIES.keys())", "all_categories = [c for c in EXPANDED_CATEGORIES.keys() if not c.startswith('furusato')]")
    a = a.replace('"furusato_meat": ["ふるさと納税 黒毛和牛 切り落とし 1kg", "ふるさと納税 うなぎ 蒲焼き 4尾", "ふるさと納税 シャインマスカット 2房"],', '"gift_sweets": ["シャインマスカット ゼリー ギフト", "うなぎ 蒲焼き ギフト セット", "黒毛和牛 すき焼き セット ギフト"],')
    
    assert a != orig
    assert "startswith('furusato')" in a
    open("auto_poster.py", "w", encoding="utf-8").write(a)
    print("root fix v13 applied")


if __name__ == "__main__":
    main()
