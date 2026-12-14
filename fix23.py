import re
p='repair_rakuten2.py'
s=open(p,encoding='utf-8').read()
# body fill via JS evaluate (textarea may be hidden behind editor UI)
old="""        loc = page.locator('textarea#diary_write_d_text')
        print(f"[REPAIR] body locator count={loc.count()} url={page.url}", flush=True)
        if loc.count() == 0:
            raise RuntimeError('body textarea not found')
        loc.fill(html)"""
new="""        page.wait_for_selector('textarea#diary_write_d_text', state='attached', timeout=30000)
        n = page.evaluate("""(h) => { const el=document.querySelector('textarea#diary_write_d_text'); if(!el) return -1; el.focus(); el.value=h; el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); return el.value.length; }""", html)
        print(f'[REPAIR] body set via evaluate len={n} url={page.url}', flush=True)
        if n is None or n < 100:
            raise RuntimeError(f'body textarea set failed len={n}')"""
print('body fill block found:', old in s)
s=s.replace(old,new)
# edit date must be target DATE not now
s=s.replace("d_date={datetime.now().strftime('%Y%m%d')}", "d_date={DATE.replace('-','')}")
# 10min interval between repaired publishes
old2="print(f'[REPAIR] updated {row[chr(39)+'seq'+chr(39)]} -> {new_title}', flush=True)"
print('updated line found:', old2 in s)
s=s.replace(old2, old2+"\n        print('[REPAIR] POST_INTERVAL wait 600s', flush=True); time.sleep(600)")
open(p,'w',encoding='utf-8').write(s)
print('FIX23_OK')
