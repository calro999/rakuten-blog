p='repair_rakuten2.py'
lines=open(p,encoding='utf-8').read().splitlines()
out=[]
for ln in lines:
    if 'loc.fill(html)' in ln:
        out.append("        page.evaluate('(h)=>{const el=document.querySelector(\"textarea#diary_write_d_text\"); el.focus(); el.value=h; el.dispatchEvent(new Event(\"input\",{bubbles:true})); el.dispatchEvent(new Event(\"change\",{bubbles:true}));}', html)")
        print('replaced loc.fill')
    elif 'raise RuntimeError' in ln and 'body textarea' in ln:
        out.append(ln.replace('body textarea not found','body textarea not found url='+''))
    else:
        out.append(ln)
s='\n'.join(out)+'\n'
s=s.replace("datetime.now().strftime('%Y%m%d')", "DATE.replace('-','')")
open(p,'w',encoding='utf-8').write(s)
print('FIX24_OK')
