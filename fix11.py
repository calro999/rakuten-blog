import re
s=open('article_generator.py',encoding='utf-8').read()
old='price = item.get("price")'
new='price = item.get("price") or item.get("itemPrice") or item.get("item_price")'
print('price key', old in s)
s=s.replace(old,new,1)
lines=s.splitlines()
out=[]
for ln in lines:
    if 'price_label = str(price)' in ln:
        indent=ln[:len(ln)-len(ln.lstrip())]
        out.append(indent+'_d=re.sub(r"[^0-9]","",str(price))')
        out.append(indent+'price_label=f"{int(_d):,}'+chr(0x5186)+'" if _d and int(_d)>0 else "0'+chr(0x5186)+'"')
        print('price label patched')
        continue
    out.append(ln)
s=chr(10).join(out)+chr(10)
s=s.replace('に変えた話','の選び方').replace('暮らしが変わった','暮らしが整う')
if '体験談っぽい表現' not in s:
    gate=chr(10).join(['    for _w in ["に変えた話","暮らしが変わった","使ってみた","買ってよかった","愛用しています"]:','        if _w in title or _w in text:','            errors.append("体験談っぽい表現: "+_w)','    return errors'])
    s=s.replace('    return errors',gate,1)
open('article_generator.py','w',encoding='utf-8').write(s)
for f in ['auto_poster.py','batch_runner.py']:
    t=open(f,encoding='utf-8').read()
    t=re.sub(r'review_count\s*>=\s*\d+','True',t)
    t=re.sub(r'review_average\s*>=\s*[0-9.]+','True',t)
    t=re.sub(r'review_rate\s*>=\s*[0-9.]+','True',t)
    open(f,'w',encoding='utf-8').write(t)
    print(f,'thresholds removed')
print('FIX11 DONE')
b=open('batch_runner.py',encoding='utf-8').read()
if 'BATCH_RESULT' not in b:
    out=[]
    for ln in b.splitlines():
        out.append(ln)
        if 'Batch finished' in ln:
            ind=ln[:len(ln)-len(ln.lstrip())]
            out.append(ind+'print(f"BATCH_RESULT posted={success_count} expected={count}")')
            out.append(ind+'if success_count < count:')
            out.append(ind+'    raise SystemExit(1)')
    open('batch_runner.py','w',encoding='utf-8').write(chr(10).join(out)+chr(10))
    print('batch exit patched')
b=open('batch_runner.py',encoding='utf-8').read()
if 'POST_INTERVAL' not in b:
    if 'import time' not in b:
        b='import time\n'+b
    out=[]
    for ln in b.splitlines():
        out.append(ln)
        if 'success_count += 1' in ln or 'success_count+=1' in ln:
            ind=ln[:len(ln)-len(ln.lstrip())]
            out.append(ind+'print("POST_INTERVAL wait 600s")')
            out.append(ind+'if success_count < count:')
            out.append(ind+'    time.sleep(600)')
    open('batch_runner.py','w',encoding='utf-8').write(chr(10).join(out)+chr(10))
    print('post interval patched')
