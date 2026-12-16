import re

def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    if "ROOT_FIX_V5" in s:
        print("already applied")
        return
    s2 = re.sub(r"return _html\.unescape\(re\.sub\(r\"<\[\^>\]\+\", \"\", re\.sub\(r\"<\(script\|style\).*?\.strip\(\)", lambda m: 'return re.sub(r"\\s+", "", _html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(script|style)[^>]*>.*?</\\1>", "", str(s), flags=re.S | re.I))))  # ROOT_FIX_V5', s, count=1, flags=re.S)
    assert s2 != s, "plain anchor not found"
    s = s2
    anchor = '        clean = re.split(r"[|｜/／]", clean)[0].strip() or "本商品"\n'
    assert anchor in s, "clean anchor not found"
    add = '        clean = re.sub(r"\\s*(?:楽天市場店|楽天市場|公式ショップ|公式店)\\s*$", "", clean).strip() or clean\n        _shop0 = str(item.get("shopName") or item.get("shop") or "")\n        if _shop0 and clean.endswith(_shop0):\n            clean = clean[:-len(_shop0)].strip() or clean\n'
    s = s.replace(anchor, anchor + add, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v5 applied")

if __name__ == "__main__":
    main()
