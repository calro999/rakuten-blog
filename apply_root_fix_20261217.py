def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    if "ROOT_FIX_V6" in s:
        print("already applied")
        return
    old = 'html = body + mid + faq_html + "<h2>まとめ</h2>" + summary_p + cta + pr_p'
    assert old in s, "assembly anchor not found"
    s = s.replace(old, 'html = body + mid + "<h2>まとめ</h2>" + summary_p + cta + pr_p + faq_html  # ROOT_FIX_V6', 1)
    tail = '安心して選べます。</p>"]'
    assert tail in s, "sup tail not found"
    extra = '安心して選べます。</p>", f"<p>カラーやサイズのバリエーションがある場合は、部屋の雰囲気や使う場所に合わせて選ぶと失敗が少なくなります。在庫状況は変わりやすいため、希望のタイプが決まったら早めに確認しておくのがおすすめです。価格{price}で案内されているうちに、条件を比べておくと判断しやすくなります。</p>", f"<p>配送日数や設置の手間も、購入前に把握しておきたいポイントです。大型のものは搬入経路の確認が必要な場合がありますし、組み立てが必要なタイプは工具や作業スペースも考えておくと安心です。{_html.escape(short)}の商品ページで配送条件を確認しておきましょう。</p>", f"<p>長く使うためには、日々のお手入れのしやすさも大切です。汚れがつきやすい場所で使う場合は、拭き取りやすい素材かどうか、取り外して洗えるパーツがあるかどうかを確認しておくと、清潔に保ちやすくなります。メンテナンスの手間が少ないほど、満足度は高くなります。</p>", f"<p>{_html.escape(short)}が向いているのは、使い勝手と価格のバランスを重視する方です。逆に、設置スペースが限られている場合や、細かな仕様にこだわりたい場合は、サイズや機能をよく確認してから選ぶのがおすすめです。用途に合えば、日常の不便を解消してくれる頼もしいアイテムになります。</p>"]'
    s = s.replace(tail, extra, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v6 applied")

if __name__ == "__main__":
    main()
