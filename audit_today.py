import os, re, sys, requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
DATE = os.environ.get('TARGET_DATE') or datetime.now(JST).strftime('%Y%m%d')
BLOG = os.environ.get('RAKUTEN_BLOG_ID', 'jack5555')
UA = {'User-Agent': 'Mozilla/5.0'}

def audit(url):
    r = requests.get(url, headers=UA, timeout=30)
    if r.status_code != 200:
        return None
    soup = BeautifulSoup(r.text, 'html.parser')
    title = (soup.title.get_text(strip=True) if soup.title else '')
    title = title.split('|')[0].strip()
    art = soup.find('article') or soup
    text = art.get_text('\n')
    text = re.sub(r'\n{2,}', '\n', text)
    p = []
    if len(text) < 1200: p.append(f'short:{len(text)}')
    head = text[:600]
    if not re.search(r'PR|広告|アフィリエイト', head): p.append('no-PR-head')
    if '0円' in text: p.append('price-0yen')
    if not re.search(r'[1-9][0-9,]{2,}円', text): p.append('no-price')
    if not re.search(r'20\d\d年\d{1,2}月\d{1,2}日|取得日|時点', text): p.append('no-price-date')
    for label, pat in [('spec', r'スペック|仕様|サイズ|重量|素材'), ('fit', r'向く人|向いている|おすすめな人|おすすめの方'), ('unfit', r'向かない|おすすめしない|合わない'), ('demerit', r'デメリット|注意点|気になる点'), ('faq', r'FAQ|よくある質問')]:
        if not re.search(pat, text): p.append('no-'+label)
    faq = text.split('よくある質問')[-1] if 'よくある質問' in text else text.split('FAQ')[-1] if 'FAQ' in text else ''
    qs = len(re.findall(r'Q\s*\d*\s*[.．:：]|？|\?', faq))
    ans = len(re.findall(r'A\s*\d*\s*[.．:：]|回答', faq))
    if qs < 2: p.append(f'faq-q:{qs}')
    if ans < 1: p.append(f'faq-a:{ans}')
    for bad in ['{{', '}}', 'プレースホルダ', 'TODO', 'XXX', '〇〇', '実際に使ってみ', '使ってみました', '購入して試し', '検証しました', '実測しました']:
        if bad in text: p.append('bad:'+bad)
    if re.search(r'(?m)^\s*[・\-•]\s*$', text): p.append('empty-bullet')
    cta = len(re.findall(r'楽天市場で(見る|チェック|購入)|価格をチェック|商品ページ', text))
    if cta > 3: p.append(f'cta:{cta}')
    imgs = []
    for im in art.find_all('img'):
        src = im.get('src') or ''
        if src and any(k in src for k in ('r10s.jp', 'image.rakuten', 'unsplash', 'shop.r10s')):
            imgs.append(src)
    if not imgs: p.append('no-image')
    broken = 0
    for src in imgs[:6]:
        try:
            h = requests.head(src, headers=UA, timeout=15, allow_redirects=True)
            if h.status_code >= 400:
                g = requests.get(src, headers=UA, timeout=15, stream=True)
                if g.status_code >= 400: broken += 1
        except Exception:
            broken += 1
    if broken: p.append(f'broken-img:{broken}/{len(imgs[:6])}')
    links = [a.get('href','') for a in art.find_all('a') if 'rakuten' in (a.get('href') or '')]
    if not links: p.append('no-rakuten-link')
    return title, p, len(imgs), cta

total = passed = 0
missing = 0
for seq in range(1, 81):
    url = f'https://plaza.rakuten.co.jp/{BLOG}/diary/{DATE}{seq:04d}/'
    try:
        res = audit(url)
    except Exception as e:
        print(f'{seq:04d} ERROR {e} {url}', flush=True); continue
    if res is None:
        missing += 1
        if total and missing >= 12: break
        continue
    missing = 0
    total += 1
    title, probs, nimgs, cta = res
    ok = not probs
    passed += 1 if ok else 0
    print(f"{seq:04d} {'PASS' if ok else 'FAIL'} imgs={nimgs} cta={cta} {title} :: {','.join(probs) or 'ok'} :: {url}", flush=True)
print(f'SUMMARY date={DATE} total={total} pass={passed} fail={total-passed}')
if os.environ.get('STRICT') == '1' and (total != 20 or passed != total):
    sys.exit(1)
