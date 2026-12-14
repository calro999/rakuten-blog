words=['実感する','実感できる','使い心地','使ってみて','試してみた','試して分かった','実際に使','手放せない','リピートしています']
for p in ['article_generator.py','audit_rakuten.py','repair_rakuten2.py']:
    s=open(p,encoding='utf-8').read()
    print(p, '愛用しています' in s)
    for w in words:
        if w not in s and '愛用しています' in s:
            s=s.replace('愛用しています', '愛用しています\', \''+w, 1)
    open(p,'w',encoding='utf-8').write(s)
print('FIX25_OK')
