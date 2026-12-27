# dai title seo fix2 20261227: correct hatena blog id + rakuten session/edit UI
import os, re, time
import requests
import dai_title_seo_fix_20261227 as base

def hatena_collect():
    from xml.etree import ElementTree as ET
    hid, key = os.environ['HATENA_ID'], os.environ['HATENA_API_KEY']
    auth = (hid, key)
    ns = {'atom': 'http://www.w3.org/2005/Atom', 'app': 'http://www.w3.org/2007/app'}
    items, url = [], 'https://blog.hatena.ne.jp/%s/mono-repo.hatenablog.jp/atom/entry' % hid
    for page in range(15):
        r = requests.get(url, auth=auth, timeout=60)
        print('hatena list', page, r.status_code)
        if r.status_code != 200:
            print(r.text[:500]); break
        root = ET.fromstring(r.content)
        stop = False
        for e in root.findall('atom:entry', ns):
            title = e.findtext('atom:title', '', ns)
            body = e.findtext('atom:content', '', ns) or ''
            pub = e.findtext('atom:published', '', ns) or e.findtext('atom:updated', '', ns)
            draft = e.findtext('app:control/app:draft', '', ns)
            links = {l.get('rel'): l.get('href') for l in e.findall('atom:link', ns)}
            cats = [c.get('term') for c in e.findall('atom:category', ns)]
            # AtomPub timestamps may be JST (+09:00) or UTC; take JST date via URL
            m = re.search(r'/entry/(\d{4})/(\d{2})/(\d{2})/', links.get('alternate', ''))
            date = '%s-%s-%s' % m.groups() if m else pub[:10]
            if date < base.DATES[0]: stop = True
            if date in base.DATES and draft != 'yes' and not base.skip(title, body):
                items.append({'id': links.get('edit', ''), 'title': title, 'body': body, 'date': date, 'url': links.get('alternate', ''), 'cats': cats})
        nxt = None
        for l in root.findall('atom:link', ns):
            if l.get('rel') == 'next': nxt = l.get('href')
        if stop or not nxt: break
        url = nxt
    return items, auth

base.hatena_collect = hatena_collect

def rakuten_page(page, entry):
    d_date, d_seq = entry['id'][:8], int(entry['id'][8:])
    url = 'https://my.plaza.rakuten.co.jp/diary/update/public/?d_date=%s&d_seq=%d' % (d_date, d_seq)
    page.goto(url, wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(2500)
    for sel in ['a:text-is("編集")', 'button:text-is("編集")', 'a:has-text("編集する")']:
        try:
            loc = page.locator(sel).first
            if loc.count() and loc.is_visible():
                loc.click(); page.wait_for_timeout(2500); break
        except Exception:
            pass
    return url

def title_input(page):
    for sel in ['input[name="title"]', 'input#title', 'input[name="diary_title"]', 'input[placeholder*="タイトル"]']:
        try:
            loc = page.locator(sel).first
            if loc.count() and loc.is_visible(): return loc
        except Exception:
            pass
    return None

def rakuten_fix():
    entries = base.rakuten_scrape()
    print('rakuten scope articles:', len(entries))
    from rakuten_blog_api import RakutenBlogAPI
    api = RakutenBlogAPI(os.environ.get('RAKUTEN_BLOG_ID', 'jack5555'), os.environ.get('RAKUTEN_BLOG_SESSION_B64', ''))
    session_file = api._prepare_session_file()
    if not session_file:
        raise SystemExit('rakuten session failed')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        context = browser.new_context(storage_state=session_file, viewport={'width': 1400, 'height': 1000})
        page = context.new_page()
        items = []
        for e in entries:
            rakuten_page(page, e)
            ti = title_input(page)
            if not ti:
                print('title input not found', e['id'], page.url); continue
            title = ti.input_value()
            body = ''
            for sel in ['textarea#diary_write_d_text', 'textarea[name="body"]', 'textarea[name="diary_text"]', 'textarea']:
                try:
                    loc = page.locator(sel).first
                    if loc.count():
                        body = loc.input_value(); break
                except Exception:
                    pass
            if base.skip(title, body):
                print('SKIP travel/reservation', title); continue
            e['title'], e['body'] = title, body
            items.append(e)
        targets, used = base.pick_targets(items)
        print('rakuten targets:', len(targets))
        titles = base.new_titles(targets, list(used)) if targets else {}
        fixed = 0
        for it in targets:
            new = titles[it['id']]
            rakuten_page(page, it)
            ti = title_input(page)
            if not ti:
                print('EDIT NG no title input', it['title']); continue
            ti.fill(new)
            clicked = False
            for sel in ['button#diary_write_public_submit', 'button:text-is("公開する")', 'button:text-is("更新する")', 'input[type="submit"][value="投稿する"]', 'button:has-text("投稿")']:
                try:
                    loc = page.locator(sel).first
                    if loc.count() and loc.is_visible():
                        loc.click(); clicked = True; break
                except Exception:
                    pass
            if not clicked:
                print('EDIT NG no submit', it['title'], page.url); continue
            page.wait_for_timeout(3500)
            try:
                modal = page.locator("button:has-text('OK')").first
                if modal.count() and modal.is_visible():
                    modal.click(); page.wait_for_timeout(2500)
            except Exception:
                pass
            rakuten_page(page, it)
            ti = title_input(page)
            now = ti.input_value() if ti else ''
            ok = (now == new)
            print('EDIT', 'OK' if ok else 'NG', it['title'], '=>', new, it['url'])
            if ok: fixed += 1
            time.sleep(1)
        browser.close()
    print('RESULT rakuten fixed=%d scope=%d targets=%d' % (fixed, len(items), len(targets)))

if __name__ == '__main__':
    if base.PLATFORM == 'rakuten':
        rakuten_fix()
    else:
        base.hatena_fix()
