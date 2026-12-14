import re
# audit: front checks use whole article text (sidebar truncation false positives)
p='audit_rakuten.py'; s=open(p,encoding='utf-8').read()
s=re.sub(r'half\s*=.*', 'half = text', s)
open(p,'w',encoding='utf-8').write(s); print('audit half fixed')
# generator: sanitize experience words in titles
p='article_generator.py'; s=open(p,encoding='utf-8').read()
if 'def sanitize_title_words' not in s:
    s=s.replace('class ArticleGenerator:', "def sanitize_title_words(t):\n    for a,b in [('使い心地','魅力'),('実感する','分かる'),('実感できる','分かる'),('使ってみて',''),('試してみた',''),('実際に使','使')]:\n        t=t.replace(a,b)\n    return t\n\nclass ArticleGenerator:",1)
    print('sanitize added')
open(p,'w',encoding='utf-8').write(s)
# repair: apply sanitize to new_title, wait after update, no new category creation flag
p='repair_rakuten2.py'; s=open(p,encoding='utf-8').read()
s=s.replace('from article_generator import', 'from article_generator import sanitize_title_words,') if 'sanitize_title_words' not in s else s
s=re.sub(r'new_title\s*=\s*gen\.validate_and_fix_title\(([^)]*)\)', r'new_title = sanitize_title_words(gen.validate_and_fix_title(\1))', s)
open(p,'w',encoding='utf-8').write(s); print('repair sanitize')
print('FIX26_OK')
