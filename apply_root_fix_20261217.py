def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V11" in s
    if "ROOT_FIX_V12" in s:
        print("already applied v12")
        return
    orig = s
    s = s.replace("ROOT_FIX_V11", "ROOT_FIX_V12")
    for n in (25, 30):
        broken = f"_(clean[:{n}].rsplit(' ', 1)[0] if len(clean) > {n} and ' ' in clean[:{n}] else clean[:{n}])"
        fixed = f"(_clean[:{n}].rsplit(' ', 1)[0] if len(_clean) > {n} and ' ' in _clean[:{n}] else _clean[:{n}])"
        s = s.replace(broken, fixed)
    assert "_(clean" not in s
    assert s != orig
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v12 applied")


if __name__ == "__main__":
    main()
