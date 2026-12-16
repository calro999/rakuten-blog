def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "ROOT_FIX_V9" in s
    if "ROOT_FIX_V10" in s:
        print("already applied v10")
        return
    orig = s
    s = s.replace("ROOT_FIX_V9", "ROOT_FIX_V10")
    s = s.replace("content[:6000]", "content[:20000]")
    s = s.replace("summary_p + cta + pr_p + faq_html", "summary_p + \"\".join(extra) + cta + pr_p + faq_html")
    assert s != orig
    assert "content[:20000]" in s
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v10 applied")


if __name__ == "__main__":
    main()
