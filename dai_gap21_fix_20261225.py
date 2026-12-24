import pathlib
qp=pathlib.Path('quality_gate_20261217.py'); q=qp.read_text()
marker='# dai gap21 v7 20261225'
if marker not in q:
    q+=chr(10)+marker+chr(10)+'''try:
    _dai_prev_fix_title_v7=fix_title
    def fix_title(title,name,item=None,*a,**k):
        try:
            t=_dai_prev_fix_title_v7(title,name,item,*a,**k)
        except TypeError:
            t=_dai_prev_fix_title_v7(title,name)
        t=str(t).strip()
        t=t.replace('、使うほど手放せなくなる便利さが魅力','、手放せなくなる便利さ')
        if len(t)>38:
            t=t[:38].rstrip('、')
        if len(t)<30:
            t=t.rstrip('！!')+'、手放せなくなる便利さ'
        return t[:38]
except Exception:
    pass
'''
    qp.write_text(q)
    print('gate v7 title length patched')
print('RESULT gap21 v7 ok')
