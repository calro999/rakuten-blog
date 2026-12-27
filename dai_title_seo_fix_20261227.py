# dai title seo fix 20261227: fix recent (2026-12-26/27) generated article
# titles that are duplicate/template/abstract/brand/model/price/mall.
# Skip Rakuten Travel / reservation-origin articles. Gemini regenerates,
# seo gate validates; rejected titles are regenerated, never fail-end.
import os, re, json, time, html as htmlmod
import requests
import title_seo_20261227 as seo

PLATFORM = os.environ.get('PLATFORM', 'hatena')
DATES = ('2026-12-26', '2026-12-27')
TRAVEL = ('travel.rakuten', '楽天トラベル', '宿泊予約', '旅行予約', '予約由来', '【旅行', '【宿', '【温泉', '【ホテル')

def plain(x):
    x = re.sub(r'<script.*?</script>', ' ', str(x or ''), flags=re.S)
    x = re.sub(r'<style.*?</style>', ' ', x, flags=re.S)
    return re.sub(r'\s+', ' ', htmlmod.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

def skip(title, body):
    return any(m in (title + ' ' + body[:3000]) for m in TRAVEL)

def source_of(item):
    return (item['title'] + ' ' + plain(item.get('body', ''))[:1500])

def gemini(prompt):
    key = os.environ.get('GEMINI_API_KEY', '')
    if not key: return ''
    for model in ('gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-1.5-flash'):
        try:
            r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s' % (model, key), json={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0.7}}, timeout=120)
            if r.status_code == 200:
                return r.json()['candidates'][0]['content']['parts'][0]['text']
            print('gemini', model, r.status_code, r.text[:200])
        except Exception as e:
            print('gemini err', model, e)
    return ''

def new_titles(targets, used):
    result, pending = {}, list(targets)
    feedback = {}
    for round_no in range(4):
        if not pending: break
        still = []
        for i in range(0, len(pending), 6):
            chunk = pending[i:i + 6]
            lines = []
            for j, it in enumerate(chunk):
                lines.append('[%d] 旧タイトル: %s\n本文冒頭: %s\n前回不合格: %s' % (j, it['title'], plain(it.get('body', ''))[:700], feedback.get(it['id'], 'なし')))
            prompt = ('次の各記事にSEOタイトルを1つずつ作ってください。JSON配列の文字列だけを返してください。\n'
                '基準: 検索需要のある悩み・用途クエリ＋商品カテゴリ＋商品名・本文に実在する特徴＋魅力。24〜42文字。商品ごとに固有。\n'
                '禁止: ブランド名・型番・価格・モール名（楽天/Amazon等）・「○○の実力」等のテンプレ・話題の・詳しくレビュー・おすすめ・人気・ランキング・抽象的な詩的表現・【】。\n'
                '特徴は本文に実在するものだけを使い、捏造しないこと。カテゴリ名を必ず含めること。\n'
                '次の既存タイトルと重複・酷似させないこと: ' + ' / '.join(used[-40:]) + '\n\n' + '\n\n'.join(lines))
            text = gemini(prompt)
            cand = []
            m = re.search(r'\[.*\]', text, re.S)
            if m:
                try: cand = json.loads(m.group(0))
                except Exception: cand = []
            for j, it in enumerate(chunk):
                t = str(cand[j]).strip() if j < len(cand) else ''
                iss = seo.title_issues(t, {'title': source_of(it), 'existing_titles': used}) if t else ['empty']
                if t and not iss:
                    result[it['id']] = t; used.append(t)
                else:
                    feedback[it['id']] = '%s (%s)' % (t, ','.join(iss))
                    still.append(it)
            time.sleep(2)
        pending = still
        print('gemini round', round_no, 'accepted', len(result), 'pending', len(pending))
    for it in pending:
        t = seo.build_title({'title': source_of(it), 'existing_titles': used})
        result[it['id']] = t; used.append(t)
        print('fallback title:', it['title'], '=>', t)
    return result

def pick_targets(items):
    used = [it['title'] for it in items]
    targets = []
    for it in items:
        others = [t for t in used if t != it['title']]
        iss = seo.title_issues(it['title'], {'title': source_of(it), 'existing_titles': others})
        dup = used.count(it['title']) > 1
        print('CHECK', it.get('date'), it['title'], '| issues:', ','.join(iss) or 'none', '| dup:', dup)
        if iss or dup:
            it['issues'] = iss + (['duplicate'] if dup else [])
            targets.append(it)
    return targets, used

# ---------------- Hatena ----------------
def hatena_collect():
    from xml.etree import ElementTree as ET
    hid, key = os.environ['HATENA_ID'], os.environ['HATENA_API_KEY']
    blog = os.environ.get('HATENA_BLOG_ID', 'mono-repo.hatenablog.jp')
    auth = (hid, key)
    ns = {'atom': 'http://www.w3.org/2005/Atom', 'app': 'http://www.w3.org/2007/app'}
    items, url = [], 'https://blog.hatena.ne.jp/%s/%s/atom/entry' % (hid, blog)
    for page in range(15):
        r = requests.get(url, auth=auth, timeout=60)
        print('hatena list', page, r.status_code)
        if r.status_code != 200: break
        root = ET.fromstring(r.content)
        stop = False
        for e in root.findall('atom:entry', ns):
            title = e.findtext('atom:title', '', ns)
            body = e.findtext('atom:content', '', ns) or ''
            pub = e.findtext('atom:published', '', ns) or e.findtext('atom:updated', '', ns)
            draft = e.findtext('app:control/app:draft', '', ns)
            links = {l.get('rel'): l.get('href') for l in e.findall('atom:link', ns)}
            cats = [c.get('term') for c in e.findall('atom:category', ns)]
            date = pub[:10]
            if date < DATES[0]: stop = True
            if date in DATES and draft != 'yes' and not skip(title, body):
                items.append({'id': links.get('edit', ''), 'title': title, 'body': body, 'date': date, 'url': links.get('alternate', ''), 'cats': cats})
        nxt = None
        for l in root.findall('atom:link', ns):
            if l.get('rel') == 'next': nxt = l.get('href')
        if stop or not nxt: break
        url = nxt
    return items, auth

def hatena_fix():
    from xml.sax.saxutils import escape
    items, auth = hatena_collect()
    print('hatena scope articles:', len(items))
    targets, used = pick_targets(items)
    print('hatena targets:', len(targets))
    titles = new_titles(targets, list(used)) if targets else {}
    fixed = 0
    for it in targets:
        new = titles[it['id']]
        cats = ''.join('<category term="%s"/>' % escape(c, {'"': '&quot;'}) for c in it['cats'])
        xml = '<?xml version="1.0" encoding="utf-8"?><entry xmlns="http://www.w3.org/2005/Atom" xmlns:app="http://www.w3.org/2007/app"><title>%s</title><content type="text/x-markdown">%s</content>%s<app:control><app:draft>no</app:draft></app:control></entry>' % (escape(new), escape(it['body']), cats)
        r = requests.put(it['id'], auth=auth, data=xml.encode('utf-8'), headers={'Content-Type': 'application/xml'}, timeout=60)
        print('PUT', r.status_code, it['title'], '=>', new, it['url'])
        if r.status_code in (200, 201): fixed += 1
        time.sleep(1)
    items2, _ = hatena_collect()
    remain, _ = pick_targets(items2)
    print('RESULT hatena fixed=%d scope=%d remain_bad=%d' % (fixed, len(items), len(remain)))
    for it in remain: print('REMAIN', it['title'], it['url'])

# ---------------- Rakuten ----------------
def rakuten_scrape():
    entries = []
    for p in range(8):
        r = requests.get('https://plaza.rakuten.co.jp/jack5555/diaryall/%d/' % p, headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
        found = re.findall(r'href="(?:https://plaza\.rakuten\.co\.jp)?/jack5555/(\d{14})/"[^>]*>([^<]+)</a>', r.text)
        print('rakuten diaryall', p, r.status_code, len(found))
        for did, title in found:
            date = did[:4] + '-' + did[4:6] + '-' + did[6:8]
            if date in DATES and not any(e['id'] == did for e in entries):
                entries.append({'id': did, 'title': htmlmod.unescape(title).strip(), 'date': date, 'url': 'https://plaza.rakuten.co.jp/jack5555/%s/' % did})
    return entries

def rakuten_fix():
    from rakuten_poster import RakutenBlogAPI
    entries = rakuten_scrape()
    print('rakuten scope articles:', len(entries))
    api = RakutenBlogAPI(os.environ['RAKUTEN_USERNAME'], os.environ['RAKUTEN_PASSWORD'])
    if not api._ensure_session():
        raise SystemExit('rakuten login failed')
    page = api._page
    items = []
    for e in entries:
        page.goto('https://my.plaza.rakuten.co.jp/diary/edit/%s/' % e['id'], wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(1500)
        try:
            title = page.locator('input[name="diary_title"]').first.input_value()
            body = page.locator('textarea[name="diary_text"]').first.input_value()
        except Exception as ex:
            print('read fail', e['id'], ex); continue
        if skip(title, body):
            print('SKIP travel/reservation', title); continue
        e['title'], e['body'] = title, body
        items.append(e)
    targets, used = pick_targets(items)
    print('rakuten targets:', len(targets))
    titles = new_titles(targets, list(used)) if targets else {}
    fixed = 0
    for it in targets:
        new = titles[it['id']]
        page.goto('https://my.plaza.rakuten.co.jp/diary/edit/%s/' % it['id'], wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(1500)
        page.locator('input[name="diary_title"]').first.fill(new)
        page.locator('input[type="submit"][value="投稿する"]').first.click()
        page.wait_for_timeout(3000)
        page.goto('https://my.plaza.rakuten.co.jp/diary/edit/%s/' % it['id'], wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(1500)
        now = page.locator('input[name="diary_title"]').first.input_value()
        ok = (now == new)
        print('EDIT', 'OK' if ok else 'NG', it['title'], '=>', new, it['url'])
        if ok: fixed += 1
    print('RESULT rakuten fixed=%d scope=%d targets=%d' % (fixed, len(items), len(targets)))

if __name__ == '__main__':
    if PLATFORM == 'rakuten':
        rakuten_fix()
    else:
        hatena_fix()
