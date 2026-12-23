import os,time
from rakuten_blog_api import RakutenBlogAPI
from playwright.sync_api import sync_playwright
TARGETS=[('20261222',0,[('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-1.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/1.jpg'),('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-2.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/2.jpg'),('thumbnail.image.rakuten.co.jp/@0_mall/kklab/cabinet/hot/hot-3.jpg','image.rakuten.co.jp/kklab/cabinet/10098039/12230810/3.jpg')]),('20261211',0,[('thumbnail.image.rakuten.co.jp/@0_mall/nattyandco/cabinet/07271453/item-0533.jpg','tshop.r10s.jp/nattyandco/cabinet/item/261219/item-0533.jpg')])]
api=RakutenBlogAPI(os.environ.get('RAKUTEN_ID'),os.environ.get('RAKUTEN_PASSWORD'))
sf=api._prepare_session_file(); print('session',sf)
fixed_e=0; fixed_i=0
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(storage_state=sf)
    page=ctx.new_page()
    for date,seq,repls in TARGETS:
        page.goto(f'https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={date}&d_seq={seq}',wait_until='domcontentloaded',timeout=60000)
        time.sleep(3)
        tas=page.locator('textarea')
        print(date,'url',page.url,'textareas',tas.count())
        if tas.count()==0: continue
        body=tas.first.input_value(); nb=body; n=0
        for old,new in repls:
            if old in nb: nb=nb.replace(old,new); n+=1
        print(date,'replacements',n)
        if not n: continue
        tas.first.fill(nb); time.sleep(1)
        page.get_by_role('button',name='投稿する').first.click(); time.sleep(5)
        print('EDITED',date,n,page.url); fixed_e+=1; fixed_i+=n
    b.close()
print('RESULT fixed_entries',fixed_e,'fixed_images',fixed_i)
