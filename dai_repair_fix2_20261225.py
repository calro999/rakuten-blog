import pathlib
p=pathlib.Path('article_generator.py'); s=p.read_text(encoding='utf-8')
pairs=[
('def _dai_review(self,title,html,item,price_str):','def _dai_review(self,title,html,item,price_str,posted_cache=None):'),
('ok=self.final_review(title,html,item,price_str)','ok=self.final_review(title,price_str,html,item=item,posted_cache=posted_cache)'),
('price_str=str(item.get("price") or "")','_pm=_dai_re.search(r"[0-9,]+",str(item.get("price") or "")); price_str=(_pm.group(0)+"円") if _pm else ""'),
('title,html=self.build_full_featured_article(cur,image_urls,affiliate_url,posted_cache)','title=self.generate_blog_title(cur); html=self.build_full_featured_article(cur,image_urls,affiliate_url)'),
('title,html=self.root_fix(title,html,cur)','title,html=_root_fix_20261217(title,html,cur,price_str)'),
('_dai_review(self,title,html,cur,price_str)','_dai_review(self,title,html,cur,price_str,posted_cache)'),
]
for a,b in pairs:
    print(a[:50], s.count(a))
    s=s.replace(a,b)
p.write_text(s,encoding='utf-8')
print('fix2 OK')
