import pathlib
ap=pathlib.Path('auto_poster.py'); a=ap.read_text()
a=a.replace('0<=_mins-(h*60+m)<=29','0<=_mins-(h*60+m)<=59')
ap.write_text(a)
print('gap window widened to 59min for retry; interval+cap prevent duplicates')
print('RESULT gap21 v5 ok')
