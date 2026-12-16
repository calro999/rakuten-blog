import re

TITLE_BLOCK = '''        if len(title) > 35:
            base = ""
            for tok in clean.split():
                if len(base) + len(tok) + 1 > 20:
                    break
                base = (base + " " + tok).strip()
            title = (base + "｜価格と特徴を解説") if base else "注目アイテムの価格と特徴を解説"
        if len(title) < 28:
            for tok in clean.split():
                if tok in title:
                    continue
                cand = (title + " " + tok).strip()
                if len(cand) > 35:
                    continue
                title = cand
                if len(title) >= 28:
                    break
        if len(title) < 28 and len(title) + 9 <= 35:
            title = title + "｜価格と特徴を解説"
        title = title.rstrip("のをにがとではも、")
        if len(title) < 20 and len(title) + 7 <= 35:
            title = title + "｜選び方を解説"
'''

def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    s = s.replace("if len(title.strip()) < 40 or len(title.strip()) > 60 or", "if len(title.strip()) > 35 or", 1)
    s2 = re.sub(r"        if len\(title\) > 60:.*?        html = str\(html or \"\"\)", TITLE_BLOCK + "        html = str(html or \"\")", s, count=1, flags=re.S)
    assert s2 != s, "title block not found"
    s = s2
    assert "add = list(extra)" in s
    s = s.replace("add = list(extra)", "add = []  # drop duplicate body after summary", 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v2 applied")

if __name__ == "__main__":
    main()
