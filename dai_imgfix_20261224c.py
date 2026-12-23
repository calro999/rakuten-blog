import os,re,html,base64,datetime,urllib.parse as up
import requests
from playwright.sync_api import sync_playwright
H={'User-Agent':'Mozilla/5.0'}
cache={}
def ok(u):
    if u in cache: return cache[u]
    try:
        r=requests.get(u,headers=H,timeout=15,stream=True)
        good=r.status_code==200 and 'image' in r.headers.get('content-type','')
    except Exception: good=False
    cache[u]=good; return good
def candidates(body):
    out=[]; urls=set()
    for m in re.findall(r'https?://item\.rakuten\.co\.jp/[^"\'<> ]+',body): urls.add(html.unescape(m))
    for m in re.findall(r'pc=([^&"\'<> ]+)',body):
        d=up.unquote(m)
        if 'item.rakuten.co.jp' in d: urls.add(d)
    for u in urls:
        try:
            t=requests.get(u,headers=H,timeout=20).text
            for im in re.findall(r'https://tshop\.r10s\.jp/[^"\'<> ]+?\.(?:jpg|jpeg|png)',t):
                im=html.unescape(im).split('?')[0]
                if im not in out and ok(im): out.append(im)
        except Exception as e: print('ITEM_ERR',u,e)
    return out
targets=[]; scanned=0
today=datetime.date(2026,12,24)
for d in range(0,21):
    date=(today-datetime.timedelta(days=d)).strftime('%Y%m%d')
    for seq in range(0,40):
        url=f'https://plaza.rakuten.co.jp/jack5555/diary/{date}{seq:02d}00/'
        try: r=requests.get(url,headers=H,timeout=15)
        except Exception: continue
        if r.status_code!=200 or 'diary' not in r.url: continue
        body=r.text; scanned+=1
        imgs=[]
        for im in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']',body):
            u=html.unescape(im)
            if any(x in u for x in ('r10s.jp','afl.rakuten','image.rakuten')): imgs.append(im)
        broken=[im for im in imgs if 'hbb.afl.rakuten' in im or not ok(html.unescape(im))]
        if broken:
            print('BROKEN',url,len(broken),broken)
            targets.append((date,seq,url,broken,body))
print('SCAN',scanned,'targets',len(targets))
if not targets: raise SystemExit(0)
session=os.environ.get('RAKUTEN_SESSION','')
with open('rakuten_session.json','wb') as f: f.write(base64.b64decode(session))
fixed_e=0; fixed_i=0
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(storage_state='rakuten_session.json',user_agent=H['User-Agent'])
    page=ctx.new_page()
    for date,seq,url,broken,pub in targets:
        cand=candidates(pub)
        good=[html.unescape(im) for im in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']',pub) if ok(html.unescape(im)) and 'r10s.jp' in im]
        for g in good:
            if g not in cand: cand.append(g)
        if not cand: print('NO_CAND',url); continue
        edit=f'https://plaza.rakuten.co.jp/?func=diary&act=edit&date={date}&seq={seq}'
        page.goto(edit,wait_until='domcontentloaded',timeout=60000)
        page.wait_for_timeout(2000)
        if 'login' in page.url: print('LOGIN_REDIRECT',page.url); break
        body_el=page.locator('textarea[name="body"]')
        if body_el.count()==0: print('NO_BODY',url,page.url); continue
        body=body_el.input_value()
        nb=body; n=0
        for i,br in enumerate(broken):
            repl=cand[min(i,len(cand)-1)]
            if br in nb: nb=nb.replace(br,repl); n+=1
            elif html.unescape(br) in nb: nb=nb.replace(html.unescape(br),repl); n+=1
        if n==0: print('NOT_IN_BODY',url); continue
        body_el.fill(nb)
        for sel in ['input[type="submit"][value*="確認"]','button:has-text("確認")','input[type="submit"]']:
            if page.locator(sel).count(): page.locator(sel).first.click(); break
        page.wait_for_timeout(3000)
        for sel in ['input[type="submit"][value*="投稿"]','button:has-text("投稿")','input[type="submit"][value*="保存"]','input[type="submit"]']:
            if page.locator(sel).count(): page.locator(sel).first.click(); break
        page.wait_for_timeout(3000)
        print('EDITED',url,n,page.url)
        fixed_e+=1; fixed_i+=n
    b.close()
print('RESULT fixed_entries',fixed_e,'fixed_images',fixed_i)
