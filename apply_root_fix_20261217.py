import re

SUP = '''        sup = [f"<p>正直、{_html.escape(short)}で迷うポイントは「価格{price}に見合う使い方ができるかどうか」です。置く場所や使う場面の広さ、使用頻度を先に決めておくと判断がぶれません。幅・奥行き・高さだけでなく、出し入れや掃除のしやすさまで想像しておくと、届いてから「思っていたより大きい」といった失敗を避けやすくなります。</p>", f"<p>価格面では、{price}という表示だけでなく、送料・ポイント還元・クーポン対象かどうかで実質負担が変わります。{_html.escape(shop)}のページで合計金額と配送条件を確認し、セール期間中かどうかも合わせて見ておくのがおすすめです。急ぎでなければ、ポイントアップの日を狙うのも賢い買い方です。</p>", f"<p>同カテゴリの他製品と比べるときは、安さだけで決めない方が満足度は高くなります。素材の質感、耐久性、お手入れの手間、収納時の大きさは、毎日使うものほど差が出る部分です。{_html.escape(short)}の仕様表と写真を見比べながら、自分の生活リズムに合うかどうかを基準に選んでみてください。</p>", f"<p>見落としがちなのが、付属品と保証・返品条件です。必要なパーツが別売りだと追加費用がかかる場合がありますし、サイズ違いや初期不良の際の対応は店舗ごとに違います。注文前にセット内容と保証期間を確認しておけば、万が一のときも慌てずに済みます。</p>", f"<p>{_html.escape(short)}を置く場所・使う場面を具体的にイメージしておくと、購入後のミスマッチはぐっと減ります。既存の家具との色合い、電源や周辺スペース、家族の使い方まで考えておくと長く快適に使えます。配置候補を2か所ほど用意しておくと、模様替えのときも柔軟に対応できます。</p>", f"<p>オンライン購入では、商品ページのサイズ表記・材質・耐荷重などの詳細を丁寧に確認するのがコツです。写真の印象だけで判断せず、注意書きまで目を通しておくと想定違いを防げます。気になる点があれば、注文前に店舗の案内を確認しておくと安心して選べます。</p>"]
        body = head.rstrip()'''

def main():
    path = "article_generator.py"
    s = open(path, encoding="utf-8").read()
    assert "_root_fix_20261217" in s
    if "買う前に押さえたいこと" in s:
        print("already applied")
        return
    s = s.replace("TARGET = 2350", "TARGET = 2700", 1)
    s = s.replace("TARGET = 1950", "TARGET = 2200", 1)
    s = s.replace('return _html.unescape(re.sub(r"<[^>]+>", "", str(s))).strip()', 'return _html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(script|style)[^>]*>.*?</\\1>", "", str(s), flags=re.S | re.I))).strip()', 1)
    s2 = re.sub(r"        sup = \[.*?\]\n        body = head\.rstrip\(\)", SUP, s, count=1, flags=re.S)
    assert s2 != s, "sup block not found"
    s = s2
    s = s.replace('mid = ("<h2>選び方と購入前の確認ポイント</h2>"', 'mid = (f"<h2>{_html.escape(short)}を買う前に押さえたいこと</h2>"', 1)
    open(path, "w", encoding="utf-8").write(s)
    print("root fix v4 applied")

if __name__ == "__main__":
    main()
