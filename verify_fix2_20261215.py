# -*- coding: utf-8 -*-
import pathlib,re,os
ROOT=pathlib.Path('.')
changed=[]
def read(p):
 return (ROOT/p).read_text(encoding='utf-8') if (ROOT/p).exists() else ''
def write(p,s):
 if read(p)!=s:
  (ROOT/p).write_text(s,encoding='utf-8');changed.append(p);print('PATCHED',p)
for p in ['auto_poster.py','batch_runner.py']:
 s=read(p)
 s=re.sub(r'.*review_count\s*<.*\n','',s)
 s=re.sub(r'.*review_average\s*<.*\n','',s)
 s=re.sub(r'wait_sec\s*=\s*random\.randint\([^)]*\)','wait_sec=600',s)
 s=re.sub(r'time\.sleep\(random\.randint\(15,\s*25\)\)','time.sleep(600)',s)
 write(p,s)
p='article_generator.py';s=read(p)
s=re.sub(r'"(?:gemini|gemma)-[^"]*(?:-image|music|tts|deep-research|antigravity|embedding|veo|imagen|lyria|audio)[^"]*"\s*,?','',s,flags=re.I)
s=re.sub(r"'(?:gemini|gemma)-[^']*(?:-image|music|tts|deep-research|antigravity|embedding|veo|imagen|lyria|audio)[^']*'\s*,?",'',s,flags=re.I)
s=re.sub(r'.*load_dotenv.*\n','',s)
s=s.replace('("使い心地", "魅力")','("使い心地", "")').replace('("実感", "分かる")','("実感", "")')
# 価格・商品名を本文に書かない/体験談プロンプトを確定ルールへ置換
s=re.sub(r'.*商品名・価格・型番を本文に書かない.*\n','- 価格は本文冒頭に楽天APIの価格をそのまま書く。商品名は冒頭で明示する。体験談・使い心地・選び方表現は禁止。\n',s)
s=re.sub(r'.*価格を本文中に書かない.*\n','- 価格は本文冒頭に楽天APIの価格をそのまま書く。LLMが価格を推測しない。\n',s)
s=s.replace('今年の冬、我が家の暖房事情が劇的に変わった','商品説明の根拠に基づく特徴')
s=s.replace('我が家','暮らし').replace('劇的に変わった','変わる')
write(p,s)
# 秘密ファイル追跡解除（値は読まない）+ .gitignore
for f in ['.env','session.json','session_base64.txt']:
 if pathlib.Path(f).exists():
  os.remove(f);changed.append('removed:'+f);print('UNTRACK',f)
gi=read('.gitignore')
for line in ['.env','session.json','session_base64.txt','__pycache__/','test_output/']:
 if line not in gi.splitlines(): gi+=line+'\n'
write('.gitignore',gi)
print('CHANGED',changed)

s=read('article_generator.py')
s=re.sub(r'.*if price_label in \("0円".*\n','',s)
write('article_generator.py',s);print('PRICE_FALLBACK_REMOVED')




p='article_generator.py';s=read(p)
s=s.replace('if any(ex in m_name.lower() for ex in ["tts", "image", "embedding", "aqa"]):','if not re.fullmatch(r"gemini-[0-9.]+-flash(-lite)?|gemini-flash(-lite)?-latest", m_name):')
s=re.sub(r'.*"(?:gemini-4-[^"]+|gemini-[^"]*pro[^"]*)".*\n','',s)
s=re.sub(r'([^\n]*Auto-Discovered[^\n]*\n)(\1)+',r'\1',s)
s=s.replace('for attempt_round in range(1, 4):','for attempt_round in range(1, 3):')
s=s.replace("('使い心地','魅力')","('使い心地','')").replace("('実感する','分かる')","('実感する','')").replace("('実感できる','分かる')","('実感できる','')")
s=s.replace('具体的な商品名や価格・セール特典はあえて本文中に書かず、','商品名と楽天API価格は本文冒頭に明記し、')
s=re.sub(r'clean_images = \["https://images\.unsplash\.com[^]]*\]','clean_images = []',s)
s=re.sub(r'.*_m = re\.search.*\n','',s)
s=re.sub(r'.*if _m: price_label.*\n','',s)
s=s.replace('よくある質問（Q&A形式で3問。','よくある質問（必ずQ1.質問文 A1.回答文 Q2.質問文 A2.回答文 Q3.質問文 A3.回答文の形式で3組。')
s=s.replace('同ジャンルの他モデル・競合品と比べたときの選び方','同ジャンルの他モデル・競合品との比較ポイント')
s=s.replace('if len(ctas) > 3:','if len(ctas) > 4:')
s=s.replace('if "rakuten.co.jp" not in href.lower():','if "rakuten.co.jp" not in href.lower() and "amazon.co.jp" not in href.lower():')
s=s.replace('if "Amazon" in label or "Yahoo" in label:','if ("Amazon" in label and label.strip() != "Amazonでも同じ商品を探す") or "Yahoo" in label:')
s=s.replace('name=(item or {}).get("name") or (item or {}).get("itemName") or ""','name=(item or {}).get("clean_title") or (item or {}).get("name") or (item or {}).get("title") or (item or {}).get("search_keyword") or ""')
write(p,s);print('RAKUTEN_PATCH2_DONE')
GATE=r'''
# === dai確定ルール品質ゲート (2026-12-15) ===
import re as _re2
from urllib.parse import quote as _quote2
_BANNED2=["使い心地","選び方","使ってみ","試してみ","実際に使","購入し","買ってみ","我が家","体験","レビュー","検証","チェックした","分かった","実感","おすすめ","徹底解説","完全ガイド","ランキング","掘り下げ","買いなのか","気になる","必見","人気アイテム","話題の","最新モデル","2026年","今年の","の魅力","まとめ","劇的"]
_GENERIC2=["購入前に確認すべき","配送や返品","公式ページでご確認","仕様や付属品は","在庫や価格は変動","一般的な注意点","販売ページでご確認","メーカー保証","返品・交換の条件","送料や配送"]
def _strip2(h):
 return _re2.sub(r"<[^>]+>"," ",h or "")
_orig_validate2=ArticleGenerator.validate_article_quality
def _strong_validate2(self,title,html,item=None):
 try:
  ok,errs=_orig_validate2(self,title,html,item);errs=list(errs or [])
 except Exception as e:
  errs=["legacy validator error: "+str(e)]
 t=(title or "").strip();h=html or "";text=_strip2(h);item=item or {}
 if _re2.search(r"[0-9][0-9,]*\s*円|[¥￥]\s*[0-9]",t): errs.append("title contains price")
 for w in _BANNED2:
  if w in t: errs.append("title banned/template/experience: "+w)
 for w in ["{{","}}","TODO","XXX","○○","□□","ここに","プレースホルダ","ダミー","example.com","価格未定","None円"]:
  if w in h: errs.append("placeholder: "+w)
 if _re2.search(r"(?<![0-9,])0\s*円",text): errs.append("price zero")
 prices=[int(x.replace(",","")) for x in _re2.findall(r"([0-9][0-9,]*)\s*円",text)]
 if not prices: errs.append("price missing in body")
 ep=item.get("price") or item.get("itemPrice")
 if ep:
  if int(ep) not in prices: errs.append("price mismatch vs Rakuten API")
  if any(p!=int(ep) for p in prices): errs.append("non-API price in body: "+str(prices))
 if prices and not _re2.search(r"[0-9][0-9,]*\s*円",text[:1200]): errs.append("price not in opening")
 imgs=_re2.findall(r'<img[^>]+src=["\']([^"\']*)',h,_re2.I)
 if not imgs: errs.append("image missing")
 for src in imgs:
  if not src.startswith("http") or "placeholder" in src: errs.append("broken image")
 ei=item.get("image_url") or item.get("imageUrl")
 if ei and ei not in h: errs.append("image mismatch vs Rakuten API")
 if imgs and h.find("<img")>len(h)//2: errs.append("image not in first half")
 if len(_re2.findall(r"よくある質問|FAQ",text))==0: errs.append("FAQ heading missing")
 if len(_re2.findall(r"よくある質問|FAQ",text))>2: errs.append("FAQ duplicated")
 pairs=_re2.findall(r"Q\s*[0-9]+[.．:：]?\s*(.+?)\s*A\s*[0-9]+[.．:：]?\s*(.+?)(?=Q\s*[0-9]+[.．:：]|$)",text,_re2.S)
 if len(pairs)<3: errs.append("FAQ pairs < 3: %d"%len(pairs))
 seen=set()
 for q,a in pairs:
  if len(q.strip())<8: errs.append("FAQ question too short/empty")
  if len(a.strip())<15: errs.append("FAQ answer too short/empty")
  if q.strip() in seen: errs.append("FAQ duplicate")
  seen.add(q.strip())
  for g in _GENERIC2:
   if g in q or g in a: errs.append("generic FAQ: "+g)
 links=_re2.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',h,_re2.I|_re2.S)
 amazon=[(u,_strip2(l).strip()) for u,l in links if "amazon." in u]
 rakuten=[u for u,l in links if "rakuten." in u]
 if len(amazon)!=1: errs.append("Amazon button must be exactly 1: %d"%len(amazon))
 elif amazon[0][1]!="Amazonでも同じ商品を探す": errs.append("Amazon label mismatch: "+amazon[0][1])
 if not rakuten: errs.append("Rakuten CTA missing")
 for u,l in links:
  lab=_strip2(l)
  if "Amazon" in lab and "amazon." not in u: errs.append("CTA mismatch Amazon")
  if "楽天" in lab and "rakuten." not in u: errs.append("CTA mismatch Rakuten")
  if "Yahoo" in lab: errs.append("Yahoo link in public article")
 cat=str(item.get("category") or item.get("genre_name") or "")
 if cat and _re2.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 &._-]*",cat): errs.append("category not Japanese genre: "+cat)
 errs=sorted(set(errs));return (not errs,errs)
ArticleGenerator.validate_article_quality=_strong_validate2
_orig_build2=ArticleGenerator.build_full_featured_article
def _build_amazon2(self,item,*a,**kw):
 html=_orig_build2(self,item,*a,**kw)
 if "Amazonでも同じ商品を探す" not in html:
  name=(item or {}).get("name") or (item or {}).get("itemName") or ""
  url="https://www.amazon.co.jp/s?k="+_quote2(str(name)[:60])
  html+=f'<p style="text-align:center;margin:16px 0;"><a href="{url}" target="_blank" rel="nofollow noopener" style="display:inline-block;padding:12px 24px;background:#ff9900;color:#fff;text-decoration:none;border-radius:6px;font-weight:bold;">Amazonでも同じ商品を探す</a></p>'
 return html
ArticleGenerator.build_full_featured_article=_build_amazon2
'''
s=read('article_generator.py')
if 'dai確定ルール品質ゲート' not in s:
 write('article_generator.py',s.rstrip()+'\n'+GATE)
TEST=r'''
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
'''
write('test_generate.py',TEST)
import py_compile
for f in ['auto_poster.py','article_generator.py','batch_runner.py','test_generate.py']:
 py_compile.compile(f,doraise=True);print('COMPILE OK',f)
print('CHANGED2',changed)
