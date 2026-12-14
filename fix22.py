p='repair_rakuten2.py'
s=open(p,encoding='utf-8').read()
old="d_seq={seq}"
new="d_seq={row['seq']}"
print('seq fix found:', old in s)
s=s.replace(old,new)
open(p,'w',encoding='utf-8').write(s)
print('FIX22_OK')








