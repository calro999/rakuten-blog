# -*- coding: utf-8 -*-
"""Audit today's Rakuten Blog PRODUCT articles only.
Travel articles are skipped silently: never counted, never reported.
"""
import os, re, time, datetime, requests
from bs4 import BeautifulSoup

BLOG = os.environ.get('BLOG_ID', 'jack5555')
DATE = os.environ.get('AUDIT_DATE') or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y%m%d')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
BANNED = ['実際に使って','使ってみました','使ってみた','試してみました','試してみた','買ってみました','買ってみた','愛用しています','愛用中','我が家では','我が家で','自宅で使','体験談','使用感は','使った感想']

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
            if total and missing >= 8:
                break
            continue
        missing = 0
        soup = BeautifulSoup(r.text, 'html.parser')
        art = soup.select_one('div.diary, td.diary, div.entry, article') or soup
        h2 = soup.find('h2')
        title_lines = [x.strip() for x in (h2.get_text('\n') if h2 else '').split('\n') if x.strip()]
        title = ' / '.join(title_lines)
        text_all = art.get_text('\n')
        cat_m = re.search(r'カテゴリ：([^\n]+)', text_all)
        category = cat_m.group(1).strip() if cat_m else ''
        if 'トラベル' in category or 'トラベル' in title:
            continue
        total += 1
        body = text_all
        if '【PR】' in body:
            body = body.split('【PR】', 1)[1]
        body = body.split('Last updated')[0].split('----Blo-katsu')[0]
        lines = [x.strip() for x in body.split('\n') if x.strip()]
        clean = '\n'.join(lines)
        # price in prose only: drop affiliate-card lines
        prose_lines = [x for x in lines if '商品価格に関しまして' not in x and not x.startswith('価格：') and '楽天で購入' not in x]
        prose = '\n'.join(prose_lines)
        problems = []
        if len(title_lines) < 2:
            problems.append('title_no_2nd_line')
        if title.endswith(('…','...','、')):
            problems.append('title_truncated')
        prices = [(m.start(), m.group(0)) for m in re.finditer(r'[0-9][0-9,]*\s*円', prose)]
        first_price_pos = prices[0][0] if prices else -1
        if not prices:
            problems.append('price_none_in_prose')
        elif first_price_pos > 700:
            problems.append(f'price_not_early@{first_price_pos}')
        if re.search(r'(?<![0-9,])[0-9]{4,}\s*円', prose):
            problems.append('price_no_comma')
        faq_q = len(re.findall(r'(?m)^Q[\.．]', clean))
        faq_a = len(re.findall(r'(?m)^A[\.．]', clean))
        if faq_q != 3 or faq_a != 3:
            problems.append(f'faq_not_3(Q{faq_q}/A{faq_a})')
        faq_lines = [x for x in lines if re.match(r'^[QA][\.．]', x)]
        for x in faq_lines:
            if x.endswith(('…','...','、','を','に','は','が')):
                problems.append('faq_truncated:' + x[:40])
        banned_hits = [b for b in BANNED if b in clean]
        if banned_hits:
            problems.append('experience:' + ','.join(banned_hits))
        amazon = len([a for a in art.find_all('a', href=True) if 'amazon.' in a['href']])
        if amazon:
            problems.append(f'amazon_links={amazon}')
        imgs = [i.get('src') or i.get('data-src') or '' for i in art.find_all('img')]
        imgs = [i for i in imgs if 'thumbnail.image.rakuten' in i or 'image.rakuten' in i]
        broken = 0
        for src in imgs[:6]:
            try:
                if requests.head(src, headers=UA, timeout=10, allow_redirects=True).status_code >= 400:
                    broken += 1
            except Exception:
                broken += 1
        if not imgs:
            problems.append('image_none')
        if broken:
            problems.append(f'image_broken={broken}')
        cta = clean.count('チェックする')
        buy = clean.count('楽天で購入')
        if cta == 0:
            problems.append('cta_none')
        for sec in ['よくある質問']:
            if sec not in clean:
                problems.append('section_missing:' + sec)
        if len(clean) < 800:
            problems.append(f'text_short={len(clean)}')
        # suspicious paragraph cut: line ends mid-phrase and next line is a heading/card
        cuts = []
        for i, x in enumerate(lines[:-1]):
            if x.endswith(('を','に','は','が','の','へ','と')) and len(x) > 8 and (lines[i+1].startswith('▶') or lines[i+1].startswith('▲')):
                cuts.append(x[:40])
        if cuts:
            problems.append('paragraph_cut:' + ' | '.join(cuts[:3]))
        ok = not problems
        passed += 1 if ok else 0
        print(f"{seq:04d} {'PASS' if ok else 'FAIL'} {url} title_lines={len(title_lines)} price_pos={first_price_pos}/{len(prose)} faq=Q{faq_q}/A{faq_a} imgs={len(imgs)} cta={cta} buy={buy} len={len(clean)} problems={problems} title={title[:110]}", flush=True)
        time.sleep(0.4)
    print(f'PRODUCT_TOTAL={total} PASS={passed} FAIL={total-passed} DATE={DATE}')

if __name__ == '__main__':
    main()
