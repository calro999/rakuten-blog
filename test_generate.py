
import json,os,pathlib,sys,requests
from article_generator import ArticleGenerator
KEYWORDS=["電気ケトル","サーキュレーター","電動歯ブラシ","炊飯器","空気清浄機","除湿機"]
def fetch(kw):
 params={"applicationId":os.environ["RAKUTEN_APP_ID"],"accessKey":os.getenv("RAKUTEN_ACCESS_KEY",""),"affiliateId":os.getenv("RAKUTEN_AFFILIATE_ID",""),"keyword":kw,"hits":10,"format":"json"}
 r=requests.get("https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20220601",params=params,timeout=30)
 print(f"[RakutenAPI] keyword={kw} status={r.status_code}",flush=True);r.raise_for_status()
 items=[x.get("Item",x) for x in r.json().get("Items",[])]
 print(f"[RakutenAPI] items={len(items)} prices={[i.get('itemPrice') for i in items[:5]]}",flush=True)
 return items
def main():
 n=int(os.getenv("TEST_COUNT","3"));out=pathlib.Path("test_output");out.mkdir(exist_ok=True)
 gen=ArticleGenerator();results=[]
 for kw in KEYWORDS:
  if len(results)>=n: break
  for raw in fetch(kw):
   if len(results)>=n: break
   price=int(raw.get("itemPrice") or 0);name=raw.get("itemName") or ""
   imgs=raw.get("mediumImageUrls") or [];img=(imgs[0].get("imageUrl") if imgs and isinstance(imgs[0],dict) else "") or ""
   url=raw.get("affiliateUrl") or raw.get("itemUrl") or ""
   if price<=0 or not name or not img or not url: continue
   item={"name":name,"itemName":name,"price":price,"itemPrice":price,"image_url":img,"imageUrl":img,"url":url,"affiliate_url":url,"caption":raw.get("itemCaption") or "","features":raw.get("itemCaption") or "","brand":"","category":"家電","genre_name":"家電","review_count":raw.get("reviewCount"),"review_average":raw.get("reviewAverage")}
   art=gen.generate_review_article(item)
   title=art.get("title") if isinstance(art,dict) else getattr(gen,"last_title","")
   html=art.get("html") if isinstance(art,dict) else str(art)
   if not title:
    import re; m=re.search(r"<title>(.*?)</title>|<h1[^>]*>(.*?)</h1>",html or "",re.S);title=(m.group(1) or m.group(2)).strip() if m else name[:40]
   ok,errs=gen.validate_article_quality(title,html,item)
   idx=len(results)+1;(out/f"article_{idx}.html").write_text(html or "",encoding="utf-8")
   results.append({"index":idx,"keyword":kw,"product_name":name,"price":price,"image_url":img,"url":url,"title":title,"category":"家電","errors":errs})
   print(f"[AUDIT {idx}] title={title} price={price} ok={ok} errors={errs}",flush=True)
 (out/"audit.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
 print(f"[TEST] generated={len(results)}/{n} pass={sum(1 for r in results if not r['errors'])}")
 if len(results)<n or any(r["errors"] for r in results): sys.exit(1)
if __name__=="__main__": main()
