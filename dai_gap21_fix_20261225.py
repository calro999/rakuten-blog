import re,pathlib
# dai gap21: reserved 10,12,13,15,17,19,21,23 JST (8) + yml 13 = 21/day. Do not touch reservations.
yp=pathlib.Path('.github/workflows/rakuten_blog_auto_poster.yml')
y=yp.read_text()
slots=['30 15','0 17','30 18','0 20','30 21','0 23','0 0','0 2','0 5','0 7','0 9','0 11','0 13']
block=''.join(f"    - cron: '{s} * * *'\n" for s in slots)+"    - cron: '15 22 24 12 *'\n"
y2=re.sub(r"(?m)^[ \t]*- cron:.*\n",'',y)
assert 'schedule:' in y2
y2=y2.replace('schedule:\n','schedule:\n'+block,1)
y2=re.sub(r"(DAILY_MAX_POSTS:\s*')\d+(')",r'\g<1>13\g<2>',y2)
yp.write_text(y2)
print('yml cron slots JST 0:30,2,3:30,5,6:30,8,9,11,14,16,18,20,22 +12/25 7:15 one-off; DAILY_MAX=13')
qp=pathlib.Path('quality_gate_20261217.py')
q=qp.read_text()
marker='# dai gap21 20261225'
if marker not in q:
    q+=chr(10)+marker+chr(10)+'''try:
    _dai_prev_gate_reasons=gate_reasons
    def gate_reasons(title,html,item=None):
        rs=_dai_prev_gate_reasons(title,html,item)
        try:
            if item is None or not rating_of(item):
                rs=[r for r in rs if 'star-rating-missing' not in str(r) and chr(9733) not in str(r)]
        except Exception:
            pass
        return rs
except Exception:
    pass
'''
    qp.write_text(q)
    print('gate patched: no-rating products no longer blocked by missing star line')
else:
    print('gate already patched')
print('RESULT gap21 ok')
