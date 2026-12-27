# -*- coding: utf-8 -*-
"""Fix today's PRODUCT articles in place. Travel seq are never touched."""
import os, re, time
from playwright.sync_api import sync_playwright
from rakuten_blog_api import RakutenBlogAPI
DATE = os.environ.get('FIX_DATE', '20261216')
SEQS = [1,2,3,4,5,6,7,8,9,10,12,13,14,16,18]
TITLE_SUFFIX = {8:' 着る毛布 ルームウェア',9:' 減煙グリルプレート',10:' オイルヒーター',12:' ハンガーラック',13:' 生チョコレート',14:' ローテーブル',16:' 電気ケトル',18:' アイリスオーヤマ 布団乾燥機カラリエ ツインノズル'}
def fmt_price(m): return f"{int(m.group(1)):,}円"
def fix_body(body):
    orig = body
    body = re.sub(r'(?<![0-9,])([0-9]{4,})\s*円', fmt_price, body)
    pm = re.search(r'価格：\s*([0-9][0-9,]*)\s*円', re.sub(r'<[^>]+>', ' ', body))
    price = pm.group(1) if pm else None
    if price and '価格は' + price not in re.sub(r'<[^>]+>', '', body)[:1500]:
        sentence = f'<p>価格は{price}円～（税込、2026年12月16日確認）です。</p>'
        idx = body.find('【PR】')
        if idx >= 0:
            end = body.find('</p>', idx)
            body = body[:end+4] + sentence + body[end+4:] if end >= 0 else body[:idx] + sentence + body[idx:]
        else:
            body = sentence + body
    return body, body != orig
def main():
    api = RakutenBlogAPI(os.environ.get('RAKUTEN_ID',''), os.environ.get('RAKUTEN_PASSWORD',''))
    session_file = api._prepare_session_file()
    fixed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
        kwargs = dict(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36', viewport={'width':1280,'height':900}, locale='ja-JP')
        if session_file: kwargs['storage_state'] = session_file
        context = browser.new_context(**kwargs)
        page = context.new_page()
        page.goto('https://my.plaza.rakuten.co.jp/', wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(2500)
        print('login check', page.url, page.title(), flush=True)
        for seq in SEQS:
            url = f'https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={DATE}&d_seq={seq}'
            page.goto(url, wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(2500)
            title_el = page.locator('input[name="title"], input[type="text"]').first
            body_el = page.locator('textarea').first
            title = title_el.input_value(); body = body_el.input_value()
            new_title = title + TITLE_SUFFIX[seq] if len(title) < 40 and seq in TITLE_SUFFIX and TITLE_SUFFIX[seq].strip() not in title else title
            new_body, changed = fix_body(body)
            print(seq, len(title), '->', len(new_title), 'body_changed', changed, new_title[:80], flush=True)
            if new_title == title and not changed: continue
            title_el.fill(new_title); body_el.fill(new_body); page.wait_for_timeout(800)
            btn = page.locator('button:has-text("投稿する"), input[value="投稿する"]').first
            btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(3500)
            print(seq, 'saved', page.url, flush=True); fixed += 1; time.sleep(1)
        browser.close()
    print(f'FIXED={fixed}/{len(SEQS)}')

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass

if __name__ == '__main__': main()
