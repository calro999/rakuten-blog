# === dai 2026-12-25 title/PR rules ===
import re as _dai_re, hashlib as _dai_hash
_DAI_NOUN = '電気毛布 敷き毛布 掛け毛布 布団乾燥機 ふとん乾燥機 乾燥機 加湿器 空気清浄機 ヒーター ストーブ こたつ ホットカーペット 電気カーペット 湯たんぽ カイロ ルームウェア パジャマ ルームソックス 靴下 スリッパ ドライヤー ヘアアイロン シェーバー 電動歯ブラシ 歯ブラシ 美顔器 炊飯器 トースター 電子レンジ オーブン ホットプレート フライパン ケトル ポット コーヒーメーカー ミキサー ジューサー フードプロセッサー 掃除機 ロボット掃除機 洗濯機 冷蔵庫 エアコン 扇風機 サーキュレーター 照明 ランプ スタンドライト マットレス 枕 敷きパッド ベッドパッド シーツ 羽毛布団 チェア ソファ デスク ラック 収納ボックス 収納ケース ハンガー 物干し 洗濯かご ゴミ箱 バッグ リュック 財布 ポーチ 傘 レインコート スニーカー シューズ サンダル ブーツ コート ジャケット ニット カーディガン ワンピース スカート パンツ シャツ インナー 下着 タイツ レギンス 手袋 マフラー 帽子 日傘 サングラス 腕時計 スマートウォッチ イヤホン ヘッドホン スピーカー 充電器 モバイルバッテリー ケーブル マウス キーボード モニター タブレット スマホケース スマホスタンド ノートパソコン プリンター シュレッダー 加湿空気清浄機 除湿機 衣類スチーマー アイロン ミシン マッサージ器 マッサージガン ストレッチポール ヨガマット ダンベル トレーニングチューブ フォームローラー 体重計 血圧計 体温計 歩数計 自転車 ヘルメット テント クーラーボックス ランタン バーナー 寝袋 エアーマット 枕カバー クッション 座椅子 ちゃぶ台 ローテーブル テレビ台 本棚 食器棚 キッチンラック 調味料ラック 水切りラック 包丁 まな板 ボウル ザル 計量カップ 保存容器 弁当箱 水筒 タンブラー マグカップ グラス 茶碗 箸 スプーン フォーク 味噌汁 スープ カレー レトルト 米 パン 菓子 チョコレート クッキー ナッツ ドライフルーツ お茶 コーヒー 紅茶 ジュース 化粧水 乳液 美容液 クリーム 日焼け止め ファンデーション リップ シャンプー トリートメント ヘアオイル ボディソープ ハンドクリーム 入浴剤 歯磨き粉 マウスウォッシュ 洗剤 柔軟剤 掃除シート 除菌シート マスク ティッシュ トイレットペーパー おむつ ベビーカー 抱っこ紐 チャイルドシート 知育玩具 ブロック パズル ぬいぐるみ 絵本 ドッグフード キャットフード ペットシーツ 爪とぎ ふるさと納税 返礼品 かに うなぎ フルーツ 野菜 チーズ ヨーグルト はちみつ ジャム オリーブオイル 調味料 パスタ うどん そば ラーメン 餃子 ハンバーグ 唐揚げ グリルプレート たこ焼き器 ワッフルメーカー サンドメーカー ヨーグルトメーカー 甘酒メーカー 低温調理器 電気圧力鍋 圧力鍋 炊飯ジャー 保温ジャー スープジャー ランチジャー 電気ケトル ドリップケトル エスプレッソマシン 炭酸水メーカー 浄水器 ウォーターサーバー シャワーヘッド バスマット バスタオル フェイスタオル ハンドタオル ソープディスペンサー シャンプーボトル 鏡 ドレッサー スツール ベンチ ハンガーラック クローゼット 衣装ケース 圧縮袋 布団収納 防虫剤 除湿剤 消臭剤 芳香剤 キャンドル アロマディフューザー 加湿ポット 観葉植物 花瓶 プランター ガーデニング用品 ホース 剪定ばさみ'.split()
_DAI_FEATURE = '人感センサー 自動オフ 温度調節 速乾 静音 大容量 省エネ 節電 洗える 丸洗い コードレス 充電式 軽量 コンパクト 折りたたみ 伸縮 防水 撥水 抗菌 防臭 消臭 ダニ退治 上部給水 水拭き 自動ゴミ収集 大風量 マイナスイオン 遠赤外線 温度センサー タイマー リモコン付き 掛け敷き兼用 マット不要 滑り止め クッション性 通気性 保温 吸湿 発熱 接触冷感 UVカット 遮光 防音 耐熱 食洗機対応 電子レンジ対応 冷凍保存 個包装 常温保存 無添加 国産 手作り 本革 天然素材 オーガニック 低糖質 高たんぱく まとめ買い セット 詰め合わせ ギフト'.split()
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
    s = _dai_plain(text); hits = [(s.find(n), -len(n), n) for n in _DAI_NOUN if n in s]
    return sorted(hits)[0][2] if hits else '暮らしの道具'
def _dai_build_title(item, seed=''):
    if isinstance(item, dict): src = ' '.join(str(item.get(k, '')) for k in ('itemName','item_name','name','title','keyword','category','catchcopy','description'))
    else: src = str(item or '')
    src = src + ' ' + str(seed or ''); cat = _dai_category(src)
    feats = [f for f in _DAI_FEATURE if f in src][:2]
    feat = '・'.join(feats) if feats else '使いやすさにこだわった'
    tmpl = ['{f}の{c}、毎日の使い心地がぐっと変わる理由', '選んでよかった！{f}の{c}で暮らしが整う', '{c}はここで差がつく、{f}の魅力に注目', '面倒が減る！{f}の{c}が頼れるワケ', '{f}の{c}、使って実感する便利さとは', '毎日の負担を軽くする{f}の{c}の実力']
    i = int(_dai_hash.md5((src + cat).encode()).hexdigest()[:6], 16) % len(tmpl)
    return tmpl[i].format(f=feat, c=cat)[:42]
def _dai_move_pr(h, force=False):
    h = str(h or ''); plain = _dai_plain(h)
    has_pr = '【PR】' in h or '[PR]' in h or plain.startswith('PR')
    if not has_pr and not force: return h
    if not force and 'PR' not in plain[:400]: return h
    h = _dai_re.sub(r'<p[^>]*>\s*(【PR】|\[PR\])[^<]*(アフィリエイト|広告)[^<]*</p>', '', h, flags=_dai_re.I)
    h = _dai_re.sub(r'(【PR】|\[PR\])[^<。]*(アフィリエイト広告を含みます|広告を含みます)。?', '', h)
    h = h.replace('【PR】', '').replace('[PR]', '')
    pr = '<p>【PR】本記事はアフィリエイト広告を含みます。</p>'
    parts = _dai_re.split(r'(</p>|<br[^>]*>)', h); out = []; count = 0; inserted = False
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
_dai_orig_fix_title = globals().get('fix_title')
_dai_orig_gate = globals().get('gate_reasons')
_dai_orig_fix_html = globals().get('fix_html')
def fix_title(title, item=None, *a, **k):
    t = _dai_re.sub(r'^【[^】]*】\s*', '', str(title or '').strip())
    t = _dai_re.sub(r'[0-9,]+\s*円.*$', '', t).strip(' 、')
    for b in _DAI_BRAND: t = t.replace(b, '')
    t = _dai_re.sub(r'[A-Za-z]{1,4}[- ]?[0-9]{2,}[A-Za-z0-9-]*', '', t)
    t = _dai_re.sub(r'\s+', ' ', t).strip()
    if _dai_title_bad(t): return _dai_build_title(item, t)
    return t
def catch_copy(item=None, *a, **k):
    return _dai_build_title(item)
def gate_reasons(title, html, item=None, price=None):
    reasons = list(_dai_orig_gate(title, html, item, price)) if _dai_orig_gate else []
    for b in _dai_title_bad(title): reasons.append('title_' + b)
    plain = _dai_plain(html)
    if plain.startswith('【PR】') or plain.startswith('PR'): reasons.append('pr_at_top')
    return reasons
def fix_html(*a, **k):
    try:
        h = _dai_orig_fix_html(*a, **k) if _dai_orig_fix_html else (a[0] if a else k.get('html', ''))
    except TypeError:
        h = a[0] if a else k.get('html', '')
    return _dai_move_pr(h, force=True) if isinstance(h, str) else h
def _dai_wrap(name):
    orig = globals().get(name)
    if not callable(orig) or getattr(orig, '_dai_wrapped', False): return
    def wrapped(*a, **k):
        r = orig(*a, **k)
        try:
            if isinstance(r, tuple) and len(r) >= 2 and isinstance(r[0], str) and isinstance(r[1], str):
                return (fix_title(r[0], a[2] if len(a) > 2 else None), _dai_move_pr(r[1], force=True)) + r[2:]
            if isinstance(r, dict):
                r = dict(r)
                if 'title' in r: r['title'] = fix_title(r['title'])
                for key in ('html', 'content', 'body'):
                    if key in r and isinstance(r[key], str): r[key] = _dai_move_pr(r[key], force=True)
                return r
            if isinstance(r, list) and a and isinstance(a[0], str):
                return r + ['title_' + b for b in _dai_title_bad(a[0])]
        except Exception:
            return r
        return r
    wrapped._dai_wrapped = True; globals()[name] = wrapped
for _dai_name in ('apply', 'gate', 'gate_article', 'apply_gate', 'process'):
    _dai_wrap(_dai_name)
