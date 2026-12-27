# dai title seo fix3 20261227: current Gemini models, correct rakuten scrape,
# force-regenerate hatena fallback titles from fix2 run.
import os, re, html as htmlmod
import requests
import dai_title_seo_fix_20261227 as base
import dai_title_seo_fix2_20261227 as fix2

def gemini(prompt):
    key = os.environ.get('GEMINI_API_KEY', '')
    if not key: return ''
    for model in ('gemini-3.8-flash', 'gemini-3.5-flash-lite'):
        try:
            r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s' % (model, key), json={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0.7}}, timeout=120)
            print('gemini', model, r.status_code)
            if r.status_code == 200:
                return r.json()['candidates'][0]['content']['parts'][0]['text']
            print(r.text[:300])
        except Exception as e:
            print('gemini err', model, e)
    return ''

base.gemini = gemini

FALLBACK = ('買い替えを考えるときに', '一人暮らしの選びに', '置き場所や使い方で選ぶときに', '毎日の暮らしで使う場面に', '選びで失敗したくない人へ', '長く使いたい人へ', '家族みんなで使う場面に', 'に注目したい', '選びで迷ったら')
_orig_pick = base.pick_targets
def pick_targets(items):
    targets, used = _orig_pick(items)
    ids = {it['id'] for it in targets}
    for it in items:
        if it['id'] not in ids and any(m in it['title'] for m in FALLBACK):
            print('FORCE regenerate fallback title:', it['title'])
            targets.append(it)
    return targets, used
base.pick_targets = pick_targets

def rakuten_scrape():
    entries = []
    for pg in range(8):
        url = 'https://plaza.rakuten.co.jp/jack5555/diaryall/' + ('?PageId=%d' % pg if pg else '')
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
        found = re.findall(r'diary/(\d{8})(\d{4})/"[^>]*>(?:<[^>]+>\s*)*([^<]{3,})', r.text)
        print('rakuten diaryall', pg, r.status_code, len(found))
        for d, seq, title in found:
            date = d[:4] + '-' + d[4:6] + '-' + d[6:8]
            did = d + seq
            if date in base.DATES and not any(e['id'] == did for e in entries):
                entries.append({'id': did, 'title': htmlmod.unescape(title).strip(), 'date': date, 'url': 'https://plaza.rakuten.co.jp/jack5555/diary/%s/' % did})
    return entries
base.rakuten_scrape = rakuten_scrape

if __name__ == '__main__':
    if base.PLATFORM == 'rakuten':
        fix2.rakuten_fix()
    else:
        base.hatena_fix()
