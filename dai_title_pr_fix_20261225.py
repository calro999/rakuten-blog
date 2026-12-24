# -*- coding: utf-8 -*-
"""dai 2026-12-25 v6 rakuten title/PR fix"""
import os, re, time, json, html as H, requests
PATCH = open('dai_patch_snippet_20261225.py', encoding='utf-8').read()
OVERRIDE = '''
_DAI_NOUN += 'エフェクター ワウペダル 体組成計 給餌器 スーツケース 食洗機 ドライブレコーダー シェーバー プロジェクター スマートロック 除雪機 ラベルライター ホットサンドメーカー リンサークリーナー 見守りカメラ 高圧洗浄機 電熱ベスト モニターアーム シーリングライト スマートスピーカー ゲームコントローラー 電動ドライバー 真空パック機 餅つき機 ホームベーカリー 電気ポット 毛玉取り器 宅配ボックス 空気入れ 衣類乾燥機'.split()
_dai_prev_bad = _dai_title_bad
def _dai_title_bad(t):
    b = _dai_prev_bad(t)
    if any(x in str(t) for x in ('暮らしの道具','使いやすさにこだわった','毎日の使い心地がぐっと変わる理由','使って実感する便利さとは','暮らしが整う','面倒が減る！','毎日の負担を軽くする','ここで差がつく')): b.append('generic_template')
    return b
'''

def patch_gate():
    p = 'quality_gate_20261217.py'
    s = open(p, encoding='utf-8').read().split('# === dai 2026-12-25 title/PR rules')[0].rstrip() + '\n'
    open(p, 'w', encoding='utf-8').write(s + PATCH + OVERRIDE + '\n'); print('PATCHED quality_gate', flush=True)
    import quality_gate_20261217 as q
    print('PR_TEST', q._dai_plain(q.fix_html('<p>【PR】広告です。</p><p>魅力1です。魅力2です。魅力3です。続きです。</p>'))[:140], flush=True)
    return q

def scrape():
    out = []; seen = set()
    for pg in range(3):
        url = 'https://plaza.rakuten.co.jp/jack5555/diaryall/' + (f'?PageId={pg}' if pg else '')
        r = requests.get(url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
        print('SCRAPE_PAGE', pg, r.status_code, len(r.text), flush=True)
        for date, seq, title in re.findall(r'diary/(\d{8})(\d{4})/"[^>]*>(?:<[^>]+>\s*)*([^<]{3,})', r.text):
            title = H.unescape(title).strip()
            if (date, seq) in seen or title in ('続きを読む', 'コメント'): continue
            seen.add((date, seq)); out.append((date, int(seq), title))
    print('SCRAPED', len(out), out[:3], flush=True)
    return out

def is_travel(title):
    return bool(re.search(r'【(旅行|冬旅|旅|宿|温泉|ホテル)】|楽天トラベル|旅館|温泉宿|宿泊予約|旅行予約', title))

def gemini_titles(q, items):
    key = os.environ.get('GEMINI_API_KEY', '')
    if not key or not items: return {}
    result = {}
    for i in range(0, len(items), 8):
        chunk = items[i:i+8]
        lines = [f"{j}. 旧タイトル:{it['title']}\n本文冒頭:{q._dai_plain(it['body'])[:700]}" for j, it in enumerate(chunk)]
        prompt = ('ブログ記事タイトルを各1つ作り、JSON配列の文字列だけ返してください。条件:22〜38字。商品カテゴリ名を必ず入れ、本文から分かる特徴と魅力が伝わる独自キャッチにする。毎回切り口を変えクリックしたくなる表現。禁止:【】接頭辞、末尾の季節語(冬/春/夏/秋)、商品名・ブランド・型番・価格・モール名、抽象的すぎる表現、定型句、本文にない性能の断定。\n' + '\n\n'.join(lines))
        for model in ('models/gemini-2.5-flash', 'models/gemini-2.0-flash-001', 'models/gemini-2.0-flash'):
            try:
                r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/{model}:generateContent', params={'key': key}, json={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0.9}}, timeout=90)
                if r.status_code != 200:
                    print('GEMINI http', model, r.status_code, r.text[:300], flush=True); continue
                txt = r.json()['candidates'][0]['content']['parts'][0]['text']
                arr = json.loads(re.search(r'\[.*\]', txt, re.S).group(0))
                for j, t in enumerate(arr[:len(chunk)]):
                    t = str(t).strip().strip('"')
                    if not q._dai_title_bad(t): result[chunk[j]['key']] = t
                    else: print('GEMINI rejected', t, q._dai_title_bad(t), flush=True)
                break
            except Exception as e: print('GEMINI err', model, e, flush=True)
    print('GEMINI ok', len(result), '/', len(items), flush=True)
    return result

def main():
    q = patch_gate(); arts = scrape()
    bracket = [a for a in arts if a[2].startswith('【')]
    print('BRACKET total', len(bracket), 'travel', sum(is_travel(a[2]) for a in bracket), 'non_travel', sum(not is_travel(a[2]) for a in bracket), flush=True)
    from playwright.sync_api import sync_playwright
    from rakuten_blog_api import RakutenBlogAPI
    api = RakutenBlogAPI('jack5555', os.environ.get('RAKUTEN_BLOG_SESSION_B64', ''))
    session_file = api._prepare_session_file(); targets = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
        kwargs = dict(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36')
        if session_file: kwargs['storage_state'] = session_file
        page = browser.new_context(**kwargs).new_page()
        page.goto('https://my.plaza.rakuten.co.jp/', wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(3000)
        print('login check', page.url, page.title(), flush=True)
        for date, seq, title in arts:
            if is_travel(title): continue
            try:
                page.goto(f'https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={date}&d_seq={seq}', wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(1000)
                cur_title = page.locator('input[name="title"]').first.input_value(); body = page.locator('textarea').first.input_value()
            except Exception as e:
                print('READ err', date, seq, str(e)[:200], flush=True); continue
            if 'travel.rakuten.co.jp' in body or '楽天トラベル' in q._dai_plain(body)[:2000]:
                print('SKIP travel body', date, seq, cur_title, flush=True); continue
            bad = q._dai_title_bad(cur_title); plain = q._dai_plain(body)
            pr_top = plain[:20].startswith('【PR】') or plain[:10].startswith('PR')
            if bad or pr_top: targets.append({'key': f'{date}/{seq}', 'date': date, 'seq': seq, 'title': cur_title, 'body': body, 'bad': bad, 'pr_top': pr_top})
        print('TARGETS', len(targets), 'title_bad', sum(bool(t['bad']) for t in targets), 'pr_top', sum(t['pr_top'] for t in targets), flush=True)
        for t in targets: print('TARGET', t['key'], t['bad'], 'PR' if t['pr_top'] else '', t['title'], flush=True)
        new_titles = gemini_titles(q, [t for t in targets if t['bad']])
        used = set(a[2] for a in arts); fixed = title_fixed = pr_fixed = 0
        for t in targets:
            new_title = t['title']
            if t['bad']:
                new_title = new_titles.get(t['key']) or q.fix_title(t['title'], {'itemName': t['title'] + ' ' + q._dai_plain(t['body'])[:300]})
                if new_title in used: new_title = q._dai_build_title({'itemName': t['title'] + ' ' + q._dai_plain(t['body'])[:300]}, t['key'])
                used.add(new_title)
            new_body = q._dai_move_pr(t['body']) if t['pr_top'] else t['body']
            if new_title == t['title'] and new_body == t['body']: continue
            page.goto(f"https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={t['date']}&d_seq={t['seq']}", wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(1000)
            page.locator('input[name="title"]').first.fill(new_title)
            if new_body != t['body']: page.locator('textarea').first.fill(new_body)
            page.wait_for_timeout(500)
            btn = page.locator('button:has-text("投稿する"), input[value="投稿する"]').first
            btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(3000)
            print('FIXED', t['key'], t['title'], '=>', new_title, 'pr', t['pr_top'], page.url, flush=True)
            fixed += 1; title_fixed += new_title != t['title']; pr_fixed += new_body != t['body']; time.sleep(1)
        browser.close()
    print(f'RESULT rakuten scraped={len(arts)} targets={len(targets)} fixed={fixed} title_fixed={title_fixed} pr_fixed={pr_fixed}', flush=True)
    after = scrape(); rem = [a for a in after if a[2].startswith('【') and not is_travel(a[2])]
    print('REMAIN bracket_non_travel', len(rem), rem[:10], flush=True)

if __name__ == '__main__': main()
