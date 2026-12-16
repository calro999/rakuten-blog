CLEAN = '''        # ROOT_FIX_V3: drop duplicate supplement/summary/FAQ in head
        for _marker in ["正直に言いますね", "point.a8.net"]:
            _idx = head.find(_marker)
            if _idx > 800:
                _cut = max(head.rfind("<p", 0, _idx), head.rfind("<div", 0, _idx), head.rfind("<h2", 0, _idx))
                if _cut > 800:
                    head = head[:_cut]
                break
        head = re.sub(r"<p[^>]*>\\s*(?:<b>)?[QA]\\d?\\..*?</p>", "", head, flags=re.S)
        head = re.sub(r"<h2[^>]*>[^<]*(?:まとめ|よくある質問|FAQ)[^<]*</h2>.*?(?=<h2[^>]*>|$)", "", head, flags=re.S)
        head = re.sub(r"<p[^>]*>[^<]*■\\s*(?:まとめ|よくある質問).*?</p>\\s*(?:<p[^>]*>.*?</p>)?", "", head, flags=re.S)
        _secs = re.split(r"(?=<h2[^>]*>)", head)
        _seen_h, _kept = set(), []
        for _sec in _secs:
            _hm = re.match(r"<h2[^>]*>(.*?)</h2>", _sec, flags=re.S)
            if _hm:
                _h = plain(_hm.group(1))
                if _h in _seen_h:
                    continue
                _seen_h.add(_h)
            _kept.append(_sec)
        head = "".join(_kept)
'''

def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    if "ROOT_FIX_V3" in s:
        print("already applied")
        return
    anchor = '        head = re.sub(r"<h2[^>]*>[^<]*(?:よくある質問|FAQ)[^<]*</h2>.*?(?=<h2[^>]*>|$)", "", head, flags=re.S)\n'
    assert anchor in s, "head anchor not found"
    s = s.replace(anchor, anchor + CLEAN, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v3 applied")

if __name__ == "__main__":
    main()
