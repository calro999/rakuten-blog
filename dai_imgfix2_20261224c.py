import os,base64
from playwright.sync_api import sync_playwright
TARGETS=[('20261222',0,[('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-1.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/1.jpg'),('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-2.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/2.jpg'),('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-3.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/3.jpg')]),('20261211',0,[('thumbnail.image.rakuten.co.jp/@0_mall/nattyandco/cabinet/07271453/item-0533.jpg','tshop.r10s.jp/nattyandco/cabinet/item/261219/item-0533.jpg')])]
with open('rakuten_session.json','wb') as f: f.write(base64.b64decode(os.environ.get('RAKUTEN_SESSION','')))
fixed_e=0; fixed_i=0
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(storage_state='rakuten_session.json')
    page=ctx.new_page()
    for date,seq,repls in TARGETS:
        page.goto(f'https://plaza.rakuten.co.jp/?func=diary&act=edit&date={date}&seq={seq}',wait_until='domcontentloaded',timeout=60000)
        page.wait_for_timeout(2000)
        el=page.locator('textarea[name="body"]')
        if el.count()==0: print('NO_BODY',date,page.url); continue
        body=el.input_value(); nb=body; n=0
        for old,new in repls:
            if old in nb: nb=nb.replace(old,new); n+=1
        print(date,'replacements',n)
        if not n: continue
        el.fill(nb)
        for sel in ['input[type="submit"][value*="確認"]','button:has-text("確認")','input[type="submit"]']:
            if page.locator(sel).count(): page.locator(sel).first.click(); break
        page.wait_for_timeout(3000)
        for sel in ['input[type="submit"][value*="投稿"]','button:has-text("投稿")','input[type="submit"][value*="保存"]','input[type="submit"]']:
            if page.locator(sel).count(): page.locator(sel).first.click(); break
        page.wait_for_timeout(3000)
        print('EDITED',date,n,page.url); fixed_e+=1; fixed_i+=n
    b.close()
print('RESULT fixed_entries',fixed_e,'fixed_images',fixed_i)
