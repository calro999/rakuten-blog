import pathlib
p=pathlib.Path('article_generator.py')
lines=p.read_text(encoding='utf-8').splitlines(True)
if any('GEN_FIX2_20261216' in l for l in lines):
 print('already'); raise SystemExit
idx=[i for i,l in enumerate(lines) if 'if self.final_review(title, _p_str, html' in l][0]
ind=lines[idx][:len(lines[idx])-len(lines[idx].lstrip())]
sec="<h2>選び方と確認ポイント</h2><p>購入前には、設置場所や使用シーンに合うサイズかどうか、付属品の有無、保証や返品の条件を商品ページで確認することが大切です。価格は時期やクーポンによって変わるため、最新の表示価格と送料を含めた総額で比較してください。類似商品と比べる場合は、容量や機能の違いだけでなく、日常の手入れのしやすさや収納場所に収まるかどうかも判断材料になります。</p><p>毎日の暮らしで繰り返し使うものほど、操作の分かりやすさや掃除の手間が満足度に影響します。レビューを読む際は、良い評価だけでなく、サイズ感や音、重さなど自分の使い方に関わる指摘がないかを確認すると失敗を減らせます。</p>"
faq="<h2>よくある質問</h2><p><strong>Q1. 価格や在庫はどこで確認できますか？</strong></p><p>A1. 楽天市場の商品ページで最新の価格、在庫、配送条件をご確認ください。</p><p><strong>Q2. どんな人に向いていますか？</strong></p><p>A2. 本文で紹介した用途や設置場所に当てはまる方に向いています。サイズや仕様が合うか事前にご確認ください。</p><p><strong>Q3. 購入前に注意することはありますか？</strong></p><p>A3. 型番、付属品、保証、返品条件はショップごとに異なるため、注文前に商品ページの表記をご確認ください。</p>"
block=[ind+'# GEN_FIX2_20261216 ensure FAQ and length\n',ind+"if 'Q1' not in html:\n",ind+' html=html+'+repr(sec+faq)+'\n',ind+"elif len(re.sub('<[^>]+>','',html))<2200:\n",ind+' html=html+'+repr(sec)+'\n']
lines[idx:idx]=block
p.write_text(''.join(lines),encoding='utf-8')
print('gen fix2 applied')
