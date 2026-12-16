# -*- coding: utf-8 -*-
"""Audit today's Rakuten Blog PRODUCT articles only. Travel skipped silently."""
import os, re, time, datetime, requests
from bs4 import BeautifulSoup
BLOG = os.environ.get('BLOG_ID', 'jack5555')
DATE = os.environ.get('AUDIT_DATE') or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y%m%d')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
BANNED = ['実際に使って','使ってみました','使ってみた','試してみました','試してみた','買ってみました','買ってみた','愛用しています','愛用中','我が家では','我が家で','自宅で使','体験談','使用感は','使った感想']
TRAVEL_MARKERS = ['楽天トラベル', 'travel.rakuten.co.jp']
def main():
    total = 0; passed = 0; missing = 0
    for seq in range(1, 61):
        url = f'https://plaza.rakuten.co.jp/{BLOG}/diary/{DATE}{seq:04d}/'
        try:
            r = requests.get(url, headers=UA, timeout=25)
        except Exception as e:
            print(seq, url, 'FETCH_ERROR', e); continue
        if r.status_code != 200 or 'diary' not in r.url:
            missing += 1
            if total and missing >= 8: break
            continue
        missing = 0
        soup = BeautifulSoup(r.text, 'html.parser')
        art = soup.select_one('div.diary, td.diary, div.entry, article') or soup
        h2 = soup.find('h2')
        title = re.sub(r'\s+', ' ', h2.get_text(' ') if h2 else '').strip()
        text_all = art.get_text('\n')
        cat_m = re.search(r'カテゴリ：([^\n]+)', text_all)
        category = cat_m.group(1).strip() if cat_m else ''
        pr_body = text_all.split('【PR】',1)[-1].split('Last updated')[0]
        if 'トラベル' in category or any(m in pr_body for m in TRAVEL_MARKERS):
            continue
        total += 1
        body = pr_body.split('Last updated')[0].split('----Blo-katsu')[0]
        lines = [x.strip() for x in body.split('\n') if x.strip()]
        clean = '\n'.join(lines)
        prose = '\n'.join([x for x in lines if '商品価格に関しまして' not in x and not x.startswith('価格：') and '楽天で購入' not in x])
        problems = []
        if len(title) < 40: problems.append(f'title_no_2nd_line_len={len(title)}')
        if title.endswith(('…','...','、')): problems.append('title_truncated')
        prices = [(m.start(), m.group(0)) for m in re.finditer(r'[0-9][0-9,]*\s*円', prose)]
        pos = prices[0][0] if prices else -1
        ratio = round(pos / max(len(prose), 1), 2) if prices else -1
        if not prices: problems.append('price_none_in_prose')
        elif ratio > 0.5: problems.append(f'price_in_second_half@{pos}({ratio})')
        nc = re.findall(r'(?<![0-9,])[0-9]{4,}\s*円', prose)
        if nc: problems.append('price_no_comma:' + ','.join(nc[:3]))
        fq = len(re.findall(r'(?m)^Q[\.．]', clean)); fa = len(re.findall(r'(?m)^A[\.．]', clean))
        if fq != 3 or fa != 3: problems.append(f'faq_not_3(Q{fq}/A{fa})')
        for x in [x for x in lines if re.match(r'^[QA][\.．]', x)]:
            if x.endswith(('…','...','、','を','に','は','が')): problems.append('faq_truncated:' + x[:40])
        hits = [b for b in BANNED if b in clean]
        if hits: problems.append('experience:' + ','.join(hits))
        amazon = len([a for a in art.find_all('a', href=True) if 'amazon.' in a['href']])
        if amazon: problems.append(f'amazon_links={amazon}')
        imgs = [i.get('src') or i.get('data-src') or '' for i in art.find_all('img')]
        imgs = [i for i in imgs if 'thumbnail.image.rakuten' in i or 'image.rakuten' in i]
        broken = 0
        for src in imgs[:6]:
            try:
                if requests.head(src, headers=UA, timeout=10, allow_redirects=True).status_code >= 400: broken += 1
            except Exception: broken += 1
        if not imgs: problems.append('image_none')
        if broken: problems.append(f'image_broken={broken}')
        cta = clean.count('チェックする')
        if cta == 0: problems.append('cta_none')
        if 'よくある質問' not in clean: problems.append('section_missing:よくある質問')
        if len(clean) < 800: problems.append(f'text_short={len(clean)}')
        cuts = [lines[i][:40] for i, x in enumerate(lines[:-1]) if x.endswith(('を','に','は','が','の','へ','と')) and len(x) > 8 and lines[i+1].startswith(('▶','▲'))]
        if cuts: problems.append('paragraph_cut:' + ' | '.join(cuts[:3]))
        ok = not problems; passed += 1 if ok else 0
        print(f"{seq:04d} {'PASS' if ok else 'FAIL'} {url} cat={category} title_len={len(title)} price_pos={pos}/{len(prose)}({ratio}) faq=Q{fq}/A{fa} imgs={len(imgs)} cta={cta} len={len(clean)} problems={problems} title={title[:110]}", flush=True)
        time.sleep(0.4)
    print(f'PRODUCT_TOTAL={total} PASS={passed} FAIL={total-passed} DATE={DATE}')
if __name__ == '__main__': main()
