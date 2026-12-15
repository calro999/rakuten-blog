import json,os,pathlib,sys,requests,re,time
from article_generator import ArticleGenerator
KEYWORDS=[("電気ケトル","キッチン家電"),("サーキュレーター","季節家電"),("電動歯ブラシ","美容家電"),("炊飯器","キッチン家電"),("空気清浄機","生活家電"),("除湿機","季節家電"),("掃除機","生活家電")]
def extract_image_urls(raw):
 urls=[]
 for k in ("mediumImageUrls","smallImageUrls"):
  for x in raw.get(k) or []:
   u=x.get("imageUrl") if isinstance(x,dict) else x
   if u: urls.append(u.split("?")[0])
 return list(dict.fromkeys(urls))
def clean_product_name(name):
 s=re.sub(r"【[^】]*】|\[[^]]*\]","",name)
 return re.sub(r"\s+"," ",s).strip()[:80]
def fetch(kw):
 params={"applicationId":os.environ["RAKUTEN_APP_ID"],"affiliateId":os.getenv("RAKUTEN_AFFILIATE_ID",""),"keyword":kw,"hits":30,"sort":"-reviewCount","imageFlag":1,"format":"json"}
 if os.getenv("RAKUTEN_ACCESS_KEY"): params["accessKey"]=os.environ["RAKUTEN_ACCESS_KEY"]
 time.sleep(3);r=requests.get("https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260401",params=params,timeout=30);r=requests.get("https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260401",params=params,timeout=30) if r.status_code==429 and not time.sleep(20) else r  if r.status_code!=429: break  print('[RakutenAPI] 429 backoff',_try,flush=True)
 print(f"[RakutenAPI] keyword={kw} status={r.status_code}",flush=True);r.raise_for_status()
 items=[x.get("Item",x) for x in r.json().get("Items",[])]
 print(f"[RakutenAPI] items={len(items)} prices={[i.get('itemPrice') for i in items[:5]]}",flush=True)
 return items
def main():
 n=int(os.getenv("TEST_COUNT","3"));out=pathlib.Path("test_output");out.mkdir(exist_ok=True)
 gen=ArticleGenerator();results=[];attempts=[]
 for kw,cat in KEYWORDS:
  if len(results)>=n: break
  for raw in fetch(kw):
   if len(results)>=n or len(attempts)>=10: break
   price=int(''.join(c for c in str(raw.get("itemPrice") or 0) if c.isdigit()) or 0)
   name=raw.get("itemName") or "";imgs=extract_image_urls(raw);url=raw.get("affiliateUrl") or raw.get("itemUrl") or ""
   if price<=0 or not name or not imgs or not url: continue
   clean=clean_product_name(name)
   item={"title":name,"clean_title":clean,"price":price,"itemPrice":price,"shop_name":raw.get("shopName",""),"caption":raw.get("itemCaption",""),"affiliate_url":url,"image_url":imgs[0],"category_label":cat,"search_keyword":kw,"review_average":raw.get("reviewAverage"),"review_count":raw.get("reviewCount")}
   html=gen.build_full_featured_article(item,imgs,url)
   title=gen.validate_and_fix_title(gen.generate_blog_title(item),item)
   ok,errs=gen.validate_article_quality(title,html,item);_fr=gen._generate_with_gemini(f"次の楽天ブログ記事を審査。タイトル形式（悩み共感｜商品名・価格・評価）、価格一致、FAQ3組、Amazon禁止、文字数1800以上、構成を満たせばOK、否ならNGと理由。タイトル:{title} 価格:{item.get('price')} 本文:{html[:6000]}",specific_model='gemini-flash-latest');print('[FinalReview] model=gemini-flash-latest',str(_fr)[:200],flush=True);ok=ok and bool(_fr) and _fr.strip().upper().startswith('OK')
   attempts.append({"keyword":kw,"product_name":name,"price":price,"title":title,"category":cat,"ok":ok,"errors":errs})
   print(f"[ATTEMPT] title={title} price={price} category={cat} ok={ok} errors={errs}",flush=True)
   if not ok: continue
   idx=len(results)+1;(out/f"article_{idx}.html").write_text(html,encoding="utf-8")
   results.append({"index":idx,"keyword":kw,"product_name":name,"price":price,"image_url":imgs[0],"url":url,"title":title,"category":cat,"errors":errs})
 (out/"audit.json").write_text(json.dumps({"results":results,"attempts":attempts},ensure_ascii=False,indent=2),encoding="utf-8")
 print(f"[TEST] generated={len(results)}/{n} attempts={len(attempts)} pass={len(results)}")
 if len(results)<n: sys.exit(1)
if __name__=="__main__": main()
