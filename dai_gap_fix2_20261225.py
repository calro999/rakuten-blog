import pathlib
p = pathlib.Path('auto_poster.py')
s = p.read_text(encoding='utf-8')
old = 'if not any(0 <= (_now.hour * 60 + _now.minute) - (h * 60 + m) <= 59 for h, m in _slots):'
new = 'if not any(0 <= (_now.hour * 60 + _now.minute) - (h * 60 + m) <= (29 if (h, m) == (12, 30) else 59) for h, m in _slots):'
if old in s:
    p.write_text(s.replace(old, new), encoding='utf-8'); print('12:30 slot narrowed to 29min')
elif new in s: print('already narrowed')
else: print('NOT FOUND')
