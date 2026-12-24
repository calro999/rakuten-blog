# -*- coding: utf-8 -*-
"""dai 2026-12-25: title rules (no bracket/season-end/brand/model/price/mall, category+feature+appeal) + PR after first 3 lines. Patch generator gate, fix recent Rakuten non-travel articles."""
import os, re, time, json, html as H, requests

PATCH = r'''
# === dai 2026-12-25 title/PR rules (appended wrapper; supersedes abstract catch_copy) ===
import re as _dai_re, hashlib as _dai_hash
_DAI_NOUN = '電気毛布 敷き毛布 掛け毛布 毛布 布団乾燥機 ふとん乾燥機 乾燥機 加湿器 空気清浄機 ヒーター ストーブ こたつ ホットカーペット 電気カーペット 湯たんぽ カイロ ルームウェア パジャマ ルームソックス 靴下 スリッパ ドライヤー ヘアアイロン シェーバー 電動歯ブラシ 歯ブラシ 美顔器 炊飯器 トースター 電子レンジ オーブン ホットプレート フライパン 鍋 ケトル ポット コーヒーメーカー ミキサー ジューサー フードプロセッサー 掃除機 ロボット掃除機 洗濯機 冷蔵庫 エアコン 扇風機 サーキュレーター 照明 ランプ スタンドライト マットレス 枕 敷きパッド ベッドパッド シーツ 布団 羽毛布団 椅子 チェア ソファ テーブル デスク ラック 収納ボックス 収納ケース ハンガー 物干し 洗濯かご ゴミ箱 バッグ リュック 財布 ポーチ 傘 レインコート スニーカー シューズ サンダル ブーツ コート ジャケット ニット カーディガン ワンピース スカート パンツ シャツ インナー 下着 タイツ レギンス 手袋 マフラー 帽子 日傘 サングラス 腕時計 スマートウォッチ イヤホン ヘッドホン スピーカー 充電器 モバイルバッテリー ケーブル マウス キーボード モニター タブレット スマホケース スマホスタンド ノートパソコン プリンター シュレッダー 加湿空気清浄機 除湿機 衣類スチーマー アイロン ミシン マッサージ器 マッサージガン ストレッチポール ヨガマット ダンベル トレーニングチューブ フォームローラー 体重計 血圧計 体温計 歩数計 自転車 ヘルメット テント チェアテーブル クーラーボックス ランタン バーナー 寝袋 エアーマット 枕カバー クッション 座椅子 ちゃぶ台 ローテーブル テレビ台 本棚 食器棚 キッチンラック 調味料ラック 水切りラック 包丁 まな板 ボウル ザル 計量カップ 保存容器 弁当箱 水筒 タンブラー マグカップ グラス 皿 茶碗 箸 スプーン フォーク 味噌汁 スープ カレー レトルト 米 パン 菓子 チョコレート クッキー ナッツ ドライフルーツ お茶 コーヒー 紅茶 ジュース 化粧水 乳液 美容液 クリーム 日焼け止め ファンデーション リップ シャンプー トリートメント ヘアオイル ボディソープ ハンドクリーム 入浴剤 歯磨き粉 マウスウォッシュ 洗剤 柔軟剤 掃除シート 除菌シート マスク ティッシュ トイレットペーパー おむつ ベビーカー 抱っこ紐 チャイルドシート 知育玩具 ブロック パズル ぬいぐるみ 絵本 ドッグフード キャットフード ペットシーツ 爪とぎ ふるさと納税 返礼品 肉 魚 かに うなぎ フルーツ 野菜 卵 チーズ ヨーグルト はちみつ ジャム オリーブオイル 調味料 麺 パスタ うどん そば ラーメン 餃子 ハンバーグ 唐揚げ 揚げ物 グリルプレート たこ焼き器 ワッフルメーカー サンドメーカー ヨーグルトメーカー 甘酒メーカー 低温調理器 電気圧力鍋 圧力鍋 炊飯ジャー 保温ジャー スープジャー ランチジャー 電気ケトル ドリップケトル エスプレッソマシン 炭酸水メーカー 浄水器 ウォーターサーバー シャワーヘッド バスマット バスタオル フェイスタオル ハンドタオル 歯ブラシスタンド ソープディスペンサー シャンプーボトル 洗面台 鏡 ドレッサー スツール ベンチ ハンガーラック クローゼット 衣装ケース 圧縮袋 布団収納 防虫剤 除湿剤 消臭剤 芳香剤 キャンドル アロマディフューザー 加湿ポット 観葉植物 花瓶 プランター ガーデニング用品 ホース 剪定ばさみ'.split()
_DAI_FEATURE = '人感センサー 自動オフ 温度調節 速乾 静音 大容量 省エネ 節電 洗える 丸洗い コードレス 充電式 軽量 コンパクト 折りたたみ 伸縮 防水 撥水 抗菌 防臭 消臭 ダニ退治 上部給水 水拭き 自動ゴミ収集 大風量 マイナスイオン 遠赤外線 温度センサー タイマー リモコン付き 掛け敷き兼用 マット不要 滑り止め クッション性 通気性 保温 吸湿 発熱 接触冷感 UVカット 遮光 防音 耐熱 食洗機対応 電子レンジ対応 冷凍保存 個包装 常温保存 無添加 国産 手作り 本革 天然素材 オーガニック 低糖質 高たんぱく 大容量パック まとめ買い セット 詰め合わせ ギフト'.split()
_DAI_BRAND = '楽天 Yahoo Amazon アマゾン ヤフー タイガー 象印 パナソニック シャープ 日立 東芝 三菱 ソニー ライフジョイ SALONIA Levoit アイリスオーヤマ 山善 ニトリ 無印良品 ダイソン ルンバ iRobot Anker Belkin ロジクール エレコム バッファロー サンワ コクヨ キングジム ブラザー エプソン キヤノン 富士フイルム オリンパス ニコン Apple Google ダイキン コロナ トヨトミ アラジン バルミューダ デロンギ ティファール フィリップス ブラウン オムロン タニタ ドクターエア マイトレックス MYTREX リファ ReFa ヤーマン BOSS Panasonic SHARP SONY HITACHI TOSHIBA MITSUBISHI DAIKIN ZOJIRUSHI TIGER EPEIOS'.split()
def _dai_plain(h):
    return _dai_re.sub(r'\s+', ' ', _dai_re.sub(r'<[^>]+>', ' ', str(h or ''))).strip()
def _dai_title_bad(title):
    t = str(title or '').strip(); bad = []
    if '【' in t or '】' in t or t.startswith('['): bad.append('bracket')
    if _dai_re.search(r'(真冬|初冬|晩冬|冬|真夏|初夏|晩夏|夏|春|秋)(の(夜|朝|時間|ごはん|旅|支度|暮らし))?[！!。]?$', t): bad.append('season_end')
    if _dai_re.match(r'(冬|春|夏|秋)の', t): bad.append('season_start')
    if _dai_re.search(r'[0-9,]+\s*円', t): bad.append('price')
    if any(b in t for b in _DAI_BRAND): bad.append('brand_mall')
    if _dai_re.search(r'[A-Za-z]{1,4}[- ]?[0-9]{2,}[A-Za-z0-9-]*', t): bad.append('model')
    if not any(n in t for n in _DAI_NOUN): bad.append('abstract_no_category')
    if len(t) < 20 or len(t) > 42: bad.append('length')
    return bad
def _dai_category(text):
    s = _dai_plain(text)
    hits = [(s.find(n), -len(n), n) for n in _DAI_NOUN if n in s]
    return sorted(hits)[0][2] if hits else '暮らしの道具'
def _dai_build_title(item, seed=''):
    src = ''
    if isinstance(item, dict): src = ' '.join(str(item.get(k, '')) for k in ('itemName','item_name','name','title','keyword','category','catchcopy','description'))
    else: src = str(item or '')
    src = src + ' ' + str(seed or '')
    cat = _dai_category(src)
    feats = [f for f in _DAI_FEATURE if f in src][:2]
    feat = '・'.join(feats) if feats else '使いやすさにこだわった'
    tmpl = ['{f}の{c}、毎日の使い心地がぐっと変わる理由', '選んでよかった！{f}の{c}で暮らしが整う', '{c}はここで差がつく、{f}の魅力に注目', '面倒が減る！{f}の{c}が頼れるワケ', '{f}の{c}、使って実感する便利さとは', '毎日の負担を軽くする{f}の{c}の実力']
    i = int(_dai_hash.md5((src + cat).encode()).hexdigest()[:6], 16) % len(tmpl)
    t = tmpl[i].format(f=feat, c=cat)
    return t[:42]
def _dai_move_pr(h, force=False):
    h = str(h or '')
    plain = _dai_plain(h)
    has_pr = '【PR】' in h or '[PR]' in h or plain.startswith('PR')
    if not has_pr and not force: return h
    if not force and 'PR' not in plain[:400]: return h
    h = _dai_re.sub(r'<p[^>]*>\s*(【PR】|\[PR\])[^<]*(アフィリエイト|広告)[^<]*</p>', '', h, flags=_dai_re.I)
    h = _dai_re.sub(r'(【PR】|\[PR\])[^<。]*(アフィリエイト広告を含みます|広告を含みます)。?', '', h)
    h = h.replace('【PR】', '').replace('[PR]', '')
    pr = '<p>【PR】本記事はアフィリエイト広告を含みます。</p>'
    parts = _dai_re.split(r'(</p>|<br[^>]*>)', h)
    out = []; count = 0; inserted = False
    for part in parts:
        if inserted or part.startswith('</') or part.startswith('<br'):
            out.append(part); continue
        text = _dai_plain(part)
        if not text:
            out.append(part); continue
        sents = text.count('。') + text.count('！') + text.count('？')
        if count + sents >= 3 and sents > 3 and count == 0:
            idx = 0; seen = 0
            for m in _dai_re.finditer(r'[。！？]', part):
                seen += 1
                if seen == 3: idx = m.end(); break
            out.append(part[:idx]); out.append(pr); out.append(part[idx:]); inserted = True; continue
        out.append(part); count += max(sents, 1)
        if count >= 3:
            out.append(pr); inserted = True
    if not inserted: out.append(pr)
    return ''.join(out)
_dai_orig_fix_title = fix_title
_dai_orig_gate = gate_reasons
_dai_orig_fix_html = fix_html
def fix_title(title, item=None, *a, **k):
    t = _dai_re.sub(r'^【[^】]*】\s*', '', str(title or '').strip())
    t = _dai_re.sub(r'[0-9,]+\s*円.*$', '', t).strip(' 、')
    for b in _DAI_BRAND: t = t.replace(b, '')
    t = _dai_re.sub(r'[A-Za-z]{1,4}[- ]?[0-9]{2,}[A-Za-z0-9-]*', '', t)
    t = _dai_re.sub(r'\s+', ' ', t).strip()
    if _dai_title_bad(t):
        built = _dai_build_title(item, t)
        return built if not _dai_title_bad(built) else built
    return t
def catch_copy(item=None, *a, **k):
    return _dai_build_title(item)
def gate_reasons(title, html, item=None, price=None):
    reasons = list(_dai_orig_gate(title, html, item, price))
    for b in _dai_title_bad(title): reasons.append('title_' + b)
    plain = _dai_plain(html)
    if plain.startswith('【PR】') or plain.startswith('PR'):
        reasons.append('pr_at_top')
    return reasons
def fix_html(*a, **k):
    h = _dai_orig_fix_html(*a, **k)
    return _dai_move_pr(h, force=True) if isinstance(h, str) else h
'''

def patch_gate():
    p = 'quality_gate_20261217.py'
    s = open(p, encoding='utf-8').read()
    if 'dai 2026-12-25 title/PR rules' not in s:
        open(p, 'w', encoding='utf-8').write(s.rstrip() + '\n' + PATCH + '\n')
        print('PATCHED quality_gate', flush=True)
    else:
        print('PATCH already present', flush=True)
    import importlib, quality_gate_20261217 as q
    importlib.reload(q)
    tests = ['【家電】布団乾燥機で冬', '布団に入っても足が冷たい夜に、眠る前のひんやりをやわらげたい', '人感センサーの電気毛布、毎日の使い心地がぐっと変わる理由']
    for t in tests: print('TITLE_TEST', t, q._dai_title_bad(t), '->', q.fix_title(t, {'itemName': '人感センサー 電気毛布 洗える'}), flush=True)
    print('PR_TEST', q._dai_plain(q.fix_html('<p>【PR】広告です。</p><p>魅力1です。魅力2です。魅力3です。続きです。</p>'))[:120], flush=True)
    return q

def scrape():
    out = []; seen = set()
    for pg in range(3):
        url = 'https://plaza.rakuten.co.jp/jack5555/diaryall/' + (f'?PageId={pg}' if pg else '')
        r = requests.get(url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
        for date, seq, title in re.findall(r'/jack5555/diary/(\d{8})/(\d+)/"[^>]*>([^<]+)</a>', r.text):
            title = H.unescape(title).strip()
            if (date, seq) in seen: continue
            seen.add((date, seq)); out.append((date, int(seq), title))
    print('SCRAPED', len(out), flush=True)
    return out

def is_travel(title):
    return bool(re.search(r'【(旅行|冬旅|旅|宿|温泉|ホテル)】|楽天トラベル|旅館|温泉宿|宿泊予約|旅行予約', title))

def gemini_titles(q, items):
    key = os.environ.get('GEMINI_API_KEY', '')
    if not key or not items: return {}
    try:
        models = requests.get('https://generativelanguage.googleapis.com/v1beta/models', params={'key': key}, timeout=30).json().get('models', [])
        names = [m['name'] for m in models if 'flash' in m['name'] and 'generateContent' in m.get('supportedGenerationMethods', [])]
        model = sorted(names, key=len)[0] if names else 'models/gemini-2.0-flash'
    except Exception as e:
        print('GEMINI models err', e, flush=True); model = 'models/gemini-2.0-flash'
    result = {}
    for i in range(0, len(items), 8):
        chunk = items[i:i+8]
        lines = []
        for j, it in enumerate(chunk):
            lines.append(f"{j}. 旧タイトル:{it['title']}\n本文冒頭:{q._dai_plain(it['body'])[:700]}")
        prompt = ('ブログ記事タイトルを各1つ作り、JSON配列の文字列だけ返してください。条件:22〜38字。商品カテゴリ名を必ず入れ、特徴と魅力が分かる独自キャッチにする。毎回切り口を変えクリックしたくなる表現。禁止:【】接頭辞、末尾の季節語(冬/春/夏/秋)、商品名・ブランド・型番・価格・モール名、抽象的すぎる表現、本文にない性能の断定。\n' + '\n\n'.join(lines))
        try:
            r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/{model}:generateContent', params={'key': key}, json={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0.9}}, timeout=90)
            txt = r.json()['candidates'][0]['content']['parts'][0]['text']
            arr = json.loads(re.search(r'\[.*\]', txt, re.S).group(0))
            for j, t in enumerate(arr[:len(chunk)]):
                t = str(t).strip().strip('"')
                if not q._dai_title_bad(t): result[chunk[j]['key']] = t
                else: print('GEMINI rejected', t, q._dai_title_bad(t), flush=True)
        except Exception as e:
            print('GEMINI err', e, flush=True)
    print('GEMINI ok', len(result), '/', len(items), flush=True)
    return result

def main():
    q = patch_gate()
    arts = scrape()
    bracket = [a for a in arts if a[2].startswith('【')]
    print('BRACKET total', len(bracket), 'travel', sum(is_travel(a[2]) for a in bracket), 'non_travel', sum(not is_travel(a[2]) for a in bracket), flush=True)
    from playwright.sync_api import sync_playwright
    from rakuten_blog_api import RakutenBlogAPI
    api = RakutenBlogAPI(os.environ.get('RAKUTEN_ID', ''), os.environ.get('RAKUTEN_PASSWORD', ''))
    session_file = api._prepare_session_file()
    targets = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
        kwargs = dict(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36')
        if session_file: kwargs['storage_state'] = session_file
        page = browser.new_context(**kwargs).new_page()
        page.goto('https://my.plaza.rakuten.co.jp/', wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(3000)
        print('login check', page.url, page.title(), flush=True)
        for date, seq, title in arts:
            if is_travel(title): continue
            url = f'https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={date}&d_seq={seq}'
            try:
                page.goto(url, wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(1200)
                title_el = page.locator('input[name="title"]').first
                body_el = page.locator('textarea').first
                cur_title = title_el.input_value(); body = body_el.input_value()
            except Exception as e:
                print('READ err', date, seq, e, flush=True); continue
            if 'travel.rakuten.co.jp' in body or '楽天トラベル' in q._dai_plain(body)[:2000]:
                print('SKIP travel body', date, seq, cur_title, flush=True); continue
            bad = q._dai_title_bad(cur_title)
            pr_top = q._dai_plain(body)[:20].startswith('【PR】') or q._dai_plain(body)[:10].startswith('PR')
            if bad or pr_top:
                targets.append({'key': f'{date}/{seq}', 'date': date, 'seq': seq, 'title': cur_title, 'body': body, 'bad': bad, 'pr_top': pr_top})
        print('TARGETS', len(targets), 'title_bad', sum(bool(t['bad']) for t in targets), 'pr_top', sum(t['pr_top'] for t in targets), flush=True)
        for t in targets: print('TARGET', t['key'], t['bad'], 'PR' if t['pr_top'] else '', t['title'], flush=True)
        new_titles = gemini_titles(q, [t for t in targets if t['bad']])
        used = set(a[2] for a in arts)
        fixed = title_fixed = pr_fixed = 0
        for t in targets:
            new_title = t['title']
            if t['bad']:
                new_title = new_titles.get(t['key']) or q.fix_title(t['title'], {'itemName': t['title'] + ' ' + q._dai_plain(t['body'])[:500]})
                if new_title in used:
                    new_title = q._dai_build_title({'itemName': t['title'] + ' ' + q._dai_plain(t['body'])[:500]}, t['key'])
                used.add(new_title)
            new_body = q._dai_move_pr(t['body']) if t['pr_top'] else t['body']
            if new_title == t['title'] and new_body == t['body']: continue
            url = f"https://my.plaza.rakuten.co.jp/diary/update/public/?d_date={t['date']}&d_seq={t['seq']}"
            page.goto(url, wait_until='domcontentloaded', timeout=60000); page.wait_for_timeout(1200)
            page.locator('input[name="title"]').first.fill(new_title)
            if new_body != t['body']: page.locator('textarea').first.fill(new_body)
            page.wait_for_timeout(600)
            btn = page.locator('button:has-text("投稿する"), input[value="投稿する"]').first
            btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(3000)
            print('FIXED', t['key'], t['title'], '=>', new_title, 'pr', t['pr_top'], page.url, flush=True)
            fixed += 1; title_fixed += new_title != t['title']; pr_fixed += new_body != t['body']; time.sleep(1)
        browser.close()
    print(f'RESULT rakuten scraped={len(arts)} targets={len(targets)} fixed={fixed} title_fixed={title_fixed} pr_fixed={pr_fixed}', flush=True)
    after = scrape()
    rem = [a for a in after if a[2].startswith('【') and not is_travel(a[2])]
    print('REMAIN bracket_non_travel', len(rem), rem[:10], flush=True)

if __name__ == '__main__': main()
