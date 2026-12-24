import re,pathlib
# dai gap21 v2: reserved 10,12,13,15,17,19,21,23 JST (8) + yml 13 = 21/day
ap=pathlib.Path('auto_poster.py'); a=ap.read_text()
a=re.sub(r'DAILY_MAX_PUBLIC_POSTS = min\(\d+,', 'DAILY_MAX_PUBLIC_POSTS = min(13,', a)
marker='# dai gap21 guard 20261225'
if marker not in a:
    guard=marker+chr(10)+'''if os.environ.get('GITHUB_ACTIONS')=='true':
    import datetime as _dt
    _now=_dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9)))
    _slots=[(0,30),(2,0),(3,30),(5,0),(6,30),(8,0),(9,0),(11,0),(14,0),(16,0),(18,0),(20,0),(22,0)]
    if _now.date().isoformat()=='2026-12-25':
        _slots.append((12,30))
    _mins=_now.hour*60+_now.minute
    if not any(0<=_mins-(h*60+m)<=29 for h,m in _slots):
        print('dai gap21: outside gap slot', _now, 'skip')
        raise SystemExit(0)
    print('dai gap21: gap slot ok', _now)
'''
    a=a.replace('POST_JITTER_MAX_SEC = 600\n','POST_JITTER_MAX_SEC = 600\n'+guard,1)
    assert marker in a
ap.write_text(a)
print('auto_poster: cap13 + gap slots JST 0:30,2,3:30,5,6:30,8,9,11,14,16,18,20,22 (+12/25 12:30)')
qp=pathlib.Path('quality_gate_20261217.py'); q=qp.read_text()
marker2='# dai gap21 20261225'
if marker2 not in q:
    q+=chr(10)+marker2+chr(10)+'''try:
    _dai_prev_gate_reasons=gate_reasons
    def gate_reasons(title,html,item=None):
        rs=_dai_prev_gate_reasons(title,html,item)
        try:
            if item is None or not rating_of(item):
                rs=[r for r in rs if chr(9733) not in str(r)]
        except Exception:
            pass
        return rs
except Exception:
    pass
'''
    qp.write_text(q)
    print('gate patched: no-rating products not blocked by missing star line')
print('RESULT gap21 v2 ok')
