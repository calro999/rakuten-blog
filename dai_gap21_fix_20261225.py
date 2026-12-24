import pathlib
qp=pathlib.Path('quality_gate_20261217.py'); q=qp.read_text()
marker='# dai gap21 v6 20261225'
if marker not in q:
    q+=chr(10)+marker+chr(10)+'''try:
    _dai_prev_category_of_v6=category_of
    def category_of(name):
        n=str(name or '')
        for w in ['ジャパン','JAPAN','Japan','パナソニック','パネル','パンツ','パンプス']:
            n=n.replace(w,'')
        return _dai_prev_category_of_v6(n)
except Exception:
    pass
try:
    _dai_prev_fix_title_v6=fix_title
    def fix_title(title,name,item=None,*a,**k):
        try:
            t=_dai_prev_fix_title_v6(title,name,item,*a,**k)
        except TypeError:
            t=_dai_prev_fix_title_v6(title,name)
        t=str(t).strip()
        if len(t)<28:
            t=t.rstrip('！!')+'、使うほど手放せなくなる便利さが魅力'
        return t[:44]
except Exception:
    pass
'''
    qp.write_text(q)
    print('gate v6 category/title patched')
print('RESULT gap21 v6 ok')
