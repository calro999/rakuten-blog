def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V10" in s
    if "ROOT_FIX_V11" in s:
        print("already applied v11")
        return
    orig = s
    s = s.replace("ROOT_FIX_V10", "ROOT_FIX_V11")
    s = s.replace("clean[:30]", "(clean[:30].rsplit(' ', 1)[0] if len(clean) > 30 and ' ' in clean[:30] else clean[:30])")
    s = s.replace("clean[:25]", "(clean[:25].rsplit(' ', 1)[0] if len(clean) > 25 and ' ' in clean[:25] else clean[:25])")
    assert s != orig
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v11 applied")


if __name__ == "__main__":
    main()
