# dai title seo 20261227: SEO title generation + duplicate/template gate.
# Title = search-need/use query + product category + real feature (only from
# product name/data) + appeal. No brand/model/price/mall/template phrases.
# A bad/duplicate/similar title is rejected by the gate and regenerated with
# a different combination; generation never ends in failure for a title.
import re, hashlib, difflib, itertools

CATS = ('LEDランタン 充電式ランタン ランタン 電動歯ブラシ 歯ブラシ 抱っこ紐 ベビーキャリア ペット用自動給水器 自動給水器 給水器 布団圧縮袋 圧縮袋 収納袋 収納ケース 収納ボックス 収納ワゴン ワゴン ラック シェルフ チェスト サイドテーブル テーブル チェア ソファ ベッドフレーム ベッド マットレス 敷きパッド 毛布 ブランケット 掛け布団 布団 枕 クッション ラグ カーテン スリッパ ルームシューズ ワイヤレスイヤホン イヤホン ヘッドホン スピーカー コントローラー レバーレスコントローラー トラックボール マウス キーボード モニター ケーブル 充電器 モバイルバッテリー バッテリー スマートウォッチ 腕時計 電気ケトル ケトル コーヒーミル コーヒーメーカー 炊飯器 電子レンジ トースター ホットプレート フライパン 鍋 包丁 まな板 水筒 タンブラー マグカップ 弁当箱 食洗機 掃除機 ロボット掃除機 洗濯機 乾燥機 布団乾燥機 加湿器 除湿機 空気清浄機 ヒーター ストーブ こたつ ホットカーペット 電気毛布 湯たんぽ 扇風機 サーキュレーター エアコン 照明 ライト スタンドライト デスクライト ドライヤー ヘアアイロン シェーバー 美顔器 体組成計 体重計 血圧計 温度計 湿度計 ハンガー 物干し 洗濯かご ゴミ箱 傘立て 玄関マット バスマット タオル シャワーヘッド 浄水器 オートソープディスペンサー ソープディスペンサー ディスペンサー ハンドソープ エフェクター ワウペダル ギター ベース アンプ スーツケース リュック バッグ 財布 靴 スニーカー サンダル ジャケット コート 手袋 マフラー 帽子 給餌器 ペットカメラ ドライブレコーダー プロジェクター スマートロック ラベルライター ホットサンドメーカー ヨガマット ダンベル テント タープ クーラーボックス 保冷バッグ 自転車 ヘルメット ベビーカー チャイルドシート おむつ トイレシート キャットタワー 爪とぎ 犬用ベッド 猫用ベッド ペットベッド 水槽 フィルター 観葉植物 プランター 工具箱 ドライバー レンチ 脚立 はしご 延長コード 電源タップ USBハブ SSD 外付けHDD ルーター ウェブカメラ マイク 三脚 ジンバル アクションカメラ デジタルカメラ 双眼鏡 望遠鏡 電子書籍リーダー タブレット スマートフォン スマホケース スマホスタンド イヤホンケース 充電スタンド ワイヤレス充電器 懐中電灯 ヘッドライト 防災セット 非常食 保存食 レトルト コーヒー豆 お茶 米 麺 パン 菓子 調味料 オリーブオイル はちみつ ナッツ ドライフルーツ 化粧水 乳液 美容液 日焼け止め シャンプー トリートメント ボディソープ 入浴剤 歯磨き粉 マウスウォッシュ コンタクトレンズ メガネ サングラス ネックレス ブレスレット イヤリング 指輪 香水 アロマディフューザー ディフューザー キャンドル お香 線香 花瓶 鏡 姿見 掛け時計 置き時計 目覚まし時計 カレンダー 手帳 ノート ペン 万年筆 色鉛筆 絵の具 スケッチブック パズル ボードゲーム カードゲーム フィギュア プラモデル ぬいぐるみ 絵本 児童書 漫画 小説 雑誌 参考書 問題集').split()
FEATS = ('充電式 USB充電 Type-C ワイヤレス Bluetooth ノイズキャンセリング 防水 撥水 防塵 抗菌 防臭 消臭 静音 大容量 軽量 コンパクト 折りたたみ 伸縮 高さ調節 角度調節 温度調節 タイマー 自動オフ 人感センサー 明るさ調節 調光 調色 連続点灯 長時間 速乾 洗える 丸洗い カバー付き 取り外し可能 組み立て簡単 工具不要 省スペース スリム 薄型 厚手 ふわふわ もちもち ひんやり あったか 保温 保冷 真空断熱 漏れない 密閉 圧縮 真空 防カビ 防ダニ 通気性 吸水 滑り止め クッション性 低反発 高反発 体圧分散 腰痛 肩こり 首こり 蒸れにくい 肌触り 綿100% 麻 ウール 羽毛 ダウン フェザー レザー 本革 ステンレス 木製 竹製 ガラス 陶器 磁器 ホーロー 鉄製 アルミ チタン カーボン 強化ガラス 飛散防止 UVカット 遮光 遮熱 防寒 防風 透湿 ストレッチ 冷感素材 温感素材 抗ウイルス 花粉対策 PM2.5 HEPAフィルター 脱臭 除菌 殺菌 浄水 節水 節電 省エネ インバーター 自動運転 おやすみモード 強力吸引 サイクロン 紙パック不要 水拭き リバーシブル 2WAY 3WAY 多機能 高機能 高性能 高音質 低音 重低音 空間オーディオ マイク付き 通話可能 マルチペアリング 自動接続 片耳 両耳 骨伝導 開放型 密閉型 カナル型 インナーイヤー オーバーイヤー 耳を塞がない 痛くなりにくい 落ちにくい フィット感 装着感 操作しやすい 誤操作防止 ロック機能 子供用 ペット用 猫用 犬用 赤ちゃん 新生児 幼児 高齢者 介護 防災 停電対策 キャンプ アウトドア 登山 釣り 車中泊 旅行 出張 通勤 通学 在宅ワーク テレワーク オンライン会議 ゲーム ゲーミング 動画視聴 音楽鑑賞 読書 勉強 仕事 家事 育児 授乳 離乳食 お弁当 一人暮らし 新生活 引っ越し 模様替え 片付け 掃除 洗濯 料理 時短 簡単 手軽 便利 快適 安全 安心 丈夫 頑丈 耐久性 長持ち コスパ お手頃 プレゼント ギフト 贈り物 自分用 家庭用 業務用 屋外 屋内 室内 車内 デスク周り ベッド周り キッチン リビング 寝室 玄関 洗面所 お風呂 トイレ ベランダ 庭 ガーデニング').split()
BANNED = ('の実力','実力とは','話題の','詳しくレビュー','毎日の暮らしが快適','暮らしが整う','面倒が減る','手放せなくなる','使い心地がぐっと','ここで差がつく','選んでよかった','使って実感','便利さとは','の魅力に注目','一気に軽くなる','という答え','快適になる','おすすめ','人気','ランキング','徹底比較','完全ガイド','必見','驚きの','衝撃の','神アイテム','最強','究極','絶対','No.1','ナンバーワン','暮らしの道具','使いやすさにこだわった','工夫された仕様','小さな不便','暮らしの場面','スマートに','レビューします','紹介します','チェックしてみて','気になる方は','【PR】','[PR]','送料無料','ポイント','クーポン','セール','割引','円','¥','￥')
BRANDS = ('楽天','Amazon','アマゾン','Yahoo','ヤフー','メルカリ','Qoo10','au PAY','パナソニック','シャープ','日立','東芝','三菱','ソニー','象印','タイガー','アイリスオーヤマ','Anker','Apple','アップル','Google','グーグル','Microsoft','マイクロソフト','Nintendo','任天堂','PlayStation','KINUJO','SALONIA','Levoit','レコルト','recolte','バルミューダ','ダイソン','Dyson','ルンバ','iRobot','山善','ニトリ','無印良品','IKEA','イケア','Francfranc','KEYUCA','tower','山崎実業')
NEEDS = {'ランタン':'停電やキャンプの明かりに','懐中電灯':'停電や夜の外出に','電動歯ブラシ':'毎日の歯磨きを丁寧に','抱っこ紐':'赤ちゃんとのお出かけに','ベビーキャリア':'赤ちゃんとのお出かけに','自動給水器':'ペットの留守番中の水に','布団圧縮袋':'季節布団の収納に','圧縮袋':'衣類や布団の収納に','収納ケース':'散らかる小物の片付けに','収納ボックス':'散らかる物の片付けに','ワイヤレスイヤホン':'通勤や動画視聴の音に','イヤホン':'通勤や動画視聴の音に','ヘッドホン':'音楽や動画の没入感に','コントローラー':'ゲームの操作感に','トラックボール':'長時間のデスクワークに','マウス':'長時間のデスクワークに','キーボード':'長時間のタイピングに','モニター':'在宅ワークの作業効率に','充電器':'スマホやタブレットの充電に','モバイルバッテリー':'外出先の電池切れ対策に','スマートウォッチ':'健康管理と通知確認に','電気ケトル':'朝のコーヒーやお茶に','コーヒーミル':'自宅で挽きたてコーヒーに','炊飯器':'毎日のごはん炊きに','ホットプレート':'家族で囲む食卓に','フライパン':'毎日の炒め物や焼き物に','水筒':'通勤や外出先の水分補給に','食洗機':'食器洗いの手間を減らす','掃除機':'毎日の床掃除に','ロボット掃除機':'掃除の手間を減らす','布団乾燥機':'布団の湿気とダニ対策に','加湿器':'乾燥する季節の喉と肌に','除湿機':'部屋干しと湿気対策に','空気清浄機':'花粉やほこり対策に','ヒーター':'寒い季節の暖房に','こたつ':'冬のリビングのくつろぎに','電気毛布':'寒い夜の寝床に','毛布':'寒い夜の寝床に','扇風機':'暑い季節の風通しに','サーキュレーター':'部屋の空気循環に','ドライヤー':'お風呂上がりの髪乾かしに','シェーバー':'毎朝のひげ剃りに','体組成計':'体重と体脂肪の管理に','ハンガー':'洗濯物の干し方に','ゴミ箱':'キッチンや部屋のゴミ捨てに','タオル':'毎日の洗顔や入浴後に','シャワーヘッド':'毎日のシャワー時間に','オートソープディスペンサー':'手洗いの衛生管理に','エフェクター':'ギターの音作りに','スーツケース':'旅行の荷物運びに','リュック':'通勤やお出かけの荷物に','スリッパ':'室内での足元の冷えに','ベッド':'毎日の睡眠環境に','マットレス':'腰に負担の少ない睡眠に','枕':'首や肩に合う睡眠に','ソファ':'リビングでのくつろぎに','テーブル':'食事や作業の場に','チェア':'長時間座る作業に','ラグ':'床の冷えとくつろぎに','カーテン':'日差しと視線の対策に','照明':'部屋の明るさ調整に','ライト':'手元や部屋の明かりに','給餌器':'ペットの留守番中の食事に','ドライブレコーダー':'運転中の記録と安心に','プロジェクター':'自宅での映画鑑賞に','スマートロック':'玄関の鍵の開け閉めに','ヨガマット':'自宅でのストレッチに','テント':'キャンプでの寝床に','クーラーボックス':'アウトドアの食材保冷に','ベビーカー':'赤ちゃんとの外出に','キャットタワー':'猫の運動とくつろぎに','化粧水':'毎日のスキンケアに','シャンプー':'毎日の髪洗いに','日焼け止め':'外出時の紫外線対策に','メガネ':'毎日の視界と見た目に','サングラス':'外出時のまぶしさ対策に','香水':'気分を変える香り付けに','アロマディフューザー':'部屋の香りとリラックスに','手帳':'予定とメモの管理に','ノート':'勉強や仕事のメモに'}
SPEC_RE = re.compile(r'\d+(?:\.\d+)?\s*(?:ml|L|cm|mm|kg|g|W|mAh|個|枚|本|段|畳|インチ|時間|分|日|年|%|倍|段階|モード|色|サイズ|人用|人乗り|ドア|口|連|灯|球|羽根|層|重)')
MODEL_RE = re.compile(r'[A-Za-z]{1,5}[- ]?\d{2,}[A-Za-z0-9-]*')

def _plain(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', str(x or ''))).strip()

def _source(args, kwargs):
    parts, existing = [], []
    def eat(v):
        if isinstance(v, dict):
            for k in ('itemName','item_name','name','title','clean_title','search_keyword','keyword','caption','description','category','genre','catchcopy','itemCaption'):
                if v.get(k): parts.append(str(v[k]))
            for k in ('existing_titles','recent_titles','titles','existing','recent'):
                if isinstance(v.get(k), (list, tuple)): existing.extend(str(x) for x in v[k])
        elif isinstance(v, (list, tuple)):
            for x in v:
                if isinstance(x, str) and len(x) >= 8: existing.append(x)
        elif isinstance(v, str) and v:
            parts.append(_plain(v)[:600])
    for v in args: eat(v)
    for k, v in kwargs.items():
        if k in ('existing_titles','recent_titles','titles') and isinstance(v,(list,tuple)):
            existing.extend(str(x) for x in v)
        else: eat(v)
    return ' '.join(parts), existing

def _category(src):
    hits = [c for c in CATS if c in src]
    if hits: return max(hits, key=len)
    for tok in re.split(r'[\s　|｜/／【】\[\]()（）・,、]+', src):
        tok = tok.strip()
        if 3 <= len(tok) <= 12 and not MODEL_RE.search(tok) and not any(b in tok for b in BRANDS) and tok not in FEATS:
            return tok
    return '生活用品'

def _features(src, cat):
    feats = []
    for f in FEATS:
        if f in src and f not in cat and f not in feats: feats.append(f)
    for m in SPEC_RE.finditer(src):
        s = m.group(0).replace(' ', '')
        if s not in feats: feats.append(s)
    return feats

def _norm(t):
    return re.sub(r'[\s　！!？?|｜・,、。:：;；「」『』【】\[\]()（）〜~\-ー]', '', str(t or ''))

def _similar(a, b):
    na, nb = _norm(a), _norm(b)
    if not na or not nb: return False
    if na == nb: return True
    if len(na) >= 12 and len(nb) >= 12 and na[:12] == nb[:12]: return True
    return difflib.SequenceMatcher(None, na, nb).ratio() >= 0.72

def title_issues(title, *args, **kwargs):
    t = str(title or '').strip()
    src, existing = _source(args, kwargs)
    issues = []
    if not (24 <= len(t) <= 42): issues.append('title_length')
    if any(b in t for b in BANNED): issues.append('title_template_or_banned')
    if any(b in t for b in BRANDS): issues.append('title_brand_or_mall')
    if MODEL_RE.search(t): issues.append('title_model')
    if re.search(r'\d[\d,]*\s*円', t): issues.append('title_price')
    if '【' in t or '】' in t: issues.append('title_bracket')
    cats = [c for c in CATS if c in t]
    if not cats: issues.append('title_no_category')
    if src:
        real = [f for f in _features(src, cats[0] if cats else '') if f in t]
        if not real: issues.append('title_no_real_feature')
        if cats and not any(c in src for c in cats): issues.append('title_category_not_in_product')
    if any(_similar(t, old) for old in existing): issues.append('title_duplicate_or_similar')
    return issues



# --- diversification layer: need variants + spec-first features ---
def _features(src, cat):
    specs, feats = [], []
    for m in SPEC_RE.finditer(src):
        s = m.group(0).replace(' ', '')
        if s not in specs: specs.append(s)
    for f in FEATS:
        if f in src and f not in cat and f not in feats: feats.append(f)
    return specs + feats

def _need_variants(cat):
    base = NEEDS.get(cat) or next((v for k, v in NEEDS.items() if k in cat or cat in k), '毎日の使い勝手を良くする')
    return [base, cat + '選びで失敗したくない人へ', '毎日の暮らしで使う' + cat + 'に', cat + 'の買い替えを考えるときに', '置き場所や使い方で選ぶ' + cat + 'に', cat + 'を長く使いたい人へ', '家族みんなで使う' + cat + 'に', '一人暮らしの' + cat + '選びに']

def _candidates(cat, feats, src):
    needs = _need_variants(cat)
    f = feats or ['使い勝手']
    combos = list(itertools.permutations(f[:7], 2)) or [(f[0], '')]
    pats = [
        '{need}{cat}、{f1}と{f2}が選ぶ決め手になる理由',
        '{f1}の{cat}は{need}、{f2}も見逃せない魅力',
        '{need}選びたい{f1}の{cat}、{f2}で差がつく使い心地',
        '{cat}選びで迷ったら{f1}、{need}うれしい{f2}付き',
        '{f1}・{f2}の{cat}、{need}頼れる一台の魅力',
        '{need}{f1}の{cat}、{f2}まで考えられた設計',



        '{cat}の{f1}が便利、{need}活きる{f2}の工夫',
        '{f1}と{f2}を備えた{cat}、{need}使いたくなる理由',
        '{need}、{f1}と{f2}を備えた{cat}の使い心地',
        '{cat}は{f1}で選ぶ、{need}役立つ{f2}のポイント',
        '{f2}に注目したい{cat}、{f1}と合わせて{need}',
        '{need}比べたい{cat}の{f1}、{f2}も確認したい仕様',
    ]
    seed = int(hashlib.md5((src + cat).encode()).hexdigest()[:6], 16)
    out = []
    total = len(pats) * len(combos) * len(needs)
    for i in range(total):
        p = pats[(seed + i) % len(pats)]
        f1, f2 = combos[(seed + i // len(pats)) % len(combos)]
        need = needs[(seed + i // (len(pats) * 3)) % len(needs)]
        t = p.format(need=need, cat=cat, f1=f1, f2=f2 or f1).strip()
        t = t.replace('人へ' + cat, '人の' + cat).replace('人へ、', '人に、')
        if t not in out: out.append(t)
    return out

def build_title(*args, **kwargs):
    src, existing = _source(args, kwargs)
    cat = _category(src)
    feats = _features(src, cat)
    best, best_issues = None, None
    for t in _candidates(cat, feats, src):
        iss = title_issues(t, {'title': src, 'existing_titles': existing})
        if not iss: return t
        if best_issues is None or len(iss) < len(best_issues): best, best_issues = t, iss
    tails = ('選び方のポイント','使い方の工夫','比較したい仕様','日常での活かし方','置き場所の考え方','お手入れのしやすさ','家族で使う場面','一人で使う場面','季節ごとの使い方','長く使うための確認点','買い替え時の見直し点','置き場所ごとの使い分け')
    for need in _need_variants(cat):
        for tail in tails:
            for f1 in (feats[:4] or ['']):
                t = ('%s%s、%s%s' % (need, cat, (f1 + 'の') if f1 else '', tail))[:42]
                if not title_issues(t, {'title': src, 'existing_titles': existing}): return t
    return best or (cat + 'の選び方、毎日の使い勝手で比べたいポイント')
def _candidates(cat, feats, src):
    need = NEEDS.get(cat) or next((v for k, v in NEEDS.items() if k in cat or cat in k), '毎日の使い勝手を良くする')
    f = feats or ['使い勝手']
    combos = list(itertools.permutations(f[:6], 2)) or [(f[0], '')]
    pats = [
        '{need}{cat}、{f1}と{f2}が選ぶ決め手になる理由',
        '{f1}の{cat}は{need}、{f2}も見逃せない魅力',
        '{need}なら{f1}の{cat}、{f2}で差がつく使い心地',
        '{cat}選びで迷ったら{f1}、{need}うれしい{f2}付き',
        '{f1}・{f2}の{cat}、{need}頼れる一台の魅力',
        '{need}{f1}の{cat}、{f2}まで考えられた設計',
        '{cat}の{f1}が便利、{need}活きる{f2}の工夫',
        '{f2}も魅力の{f1}な{cat}、{need}使いたくなる理由',
        '{need}、{f1}と{f2}を備えた{cat}の使い心地',
        '{cat}は{f1}で選ぶ、{need}役立つ{f2}のポイント',
    ]
    seed = int(hashlib.md5((src + cat).encode()).hexdigest()[:6], 16)
    out = []
    for i in range(len(pats) * max(1, len(combos))):
        p = pats[(seed + i) % len(pats)]
        f1, f2 = combos[(seed + i // len(pats)) % len(combos)]
        t = p.format(need=need, cat=cat, f1=f1, f2=f2 or f1).strip()
        if t not in out: out.append(t)
    return out

def build_title(*args, **kwargs):
    src, existing = _source(args, kwargs)
    cat = _category(src)
    feats = _features(src, cat)
    best, best_issues = None, None
    for t in _candidates(cat, feats, src):
        iss = title_issues(t, {'title': src, 'existing_titles': existing})
        if not iss: return t
        if best_issues is None or len(iss) < len(best_issues): best, best_issues = t, iss
    tails = ('選び方のポイント','使い方の工夫','比較したい仕様','日常での活かし方','置き場所の考え方','お手入れのしやすさ','家族で使う場面','一人で使う場面','季節ごとの使い方','長く使うための確認点')
    for tail in tails:
        t = ('%s%s、%s%s' % (NEEDS.get(cat, '毎日の使い勝手に'), cat, (feats[0] + 'の') if feats else '', tail))[:42]
        if not title_issues(t, {'title': src, 'existing_titles': existing}): return t
    return best or (cat + 'の選び方、毎日の使い勝手で比べたいポイント')

def fix_title(title, *args, **kwargs):
    t = str(title or '').strip()
    if t and not title_issues(t, *args, **kwargs): return t
    return build_title(*args, **kwargs)

def install(g):
    if g.get('_dai_title_seo_20261227'): return
    g['_dai_title_seo_20261227'] = True
    orig = {k: g.get(k) for k in ('apply','apply_item','gate','gate_reasons','check','title_issues','fix_title','catch_copy','_dai_build_title','build_title')}
    def item_of(args, kwargs):
        for v in list(args) + list(kwargs.values()):
            if isinstance(v, dict): return v
        return args[1] if len(args) > 1 else kwargs.get('item')
    def seo_fix_title(title=None, *args, **kwargs):
        if isinstance(title, dict): return build_title(title, *args, **kwargs)
        return fix_title(title, *args, **kwargs)
    def seo_title_issues(title=None, *args, **kwargs):
        iss = title_issues(title, *args, **kwargs)
        if callable(orig.get('title_issues')):
            try:
                r = orig['title_issues'](title, *args, **kwargs)
                if isinstance(r, (list, tuple)): iss = list(r) + [x for x in iss if x not in r]
            except Exception: pass
        return iss
    def seo_gate(title=None, *args, **kwargs):
        iss = title_issues(title, *args, **kwargs)
        name = 'gate_reasons' if callable(orig.get('gate_reasons')) else 'gate'
        if callable(orig.get(name)):
            try:
                r = orig[name](title, *args, **kwargs)
                if isinstance(r, (list, tuple)): return list(r) + [x for x in iss if x not in r]
                if isinstance(r, bool): return r and not iss
                return r
            except TypeError:
                try:
                    r = orig[name](title, args[0] if args else '', item_of(args, kwargs))
                    if isinstance(r, (list, tuple)): return list(r) + [x for x in iss if x not in r]
                except Exception: pass
            except Exception: pass
        return iss
    def seo_apply(*args, **kwargs):
        r = orig['apply'](*args, **kwargs) if callable(orig.get('apply')) else (args[0] if args else '', args[1] if len(args) > 1 else '')
        item = item_of(args, kwargs)
        html = args[1] if len(args) > 1 and isinstance(args[1], str) else ''
        if isinstance(r, tuple) and len(r) >= 1 and isinstance(r[0], str):
            return (fix_title(r[0], item, html),) + r[1:]
        if isinstance(r, dict) and 'title' in r:
            r = dict(r); r['title'] = fix_title(r['title'], item, html); return r
        return r
    def seo_apply_item(item=None, *args, **kwargs):
        r = orig['apply_item'](item, *args, **kwargs) if callable(orig.get('apply_item')) else item
        if isinstance(r, dict):
            r = dict(r)
            if 'title' in r: r['title'] = fix_title(r['title'], r)
            return r
        if isinstance(r, tuple) and r and isinstance(r[0], str):
            return (fix_title(r[0], item),) + r[1:]
        return r
    g['fix_title'] = seo_fix_title
    g['catch_copy'] = lambda *a, **k: build_title(*a, **k)
    g['_dai_build_title'] = lambda *a, **k: build_title(*a, **k)
    g['build_title'] = lambda *a, **k: build_title(*a, **k)
    g['title_issues'] = seo_title_issues
    g['gate'] = seo_gate
    g['gate_reasons'] = seo_gate
    g['check'] = seo_gate
    g['apply'] = seo_apply
    g['apply_item'] = seo_apply_item
    g['seo_title_issues'] = title_issues
    g['seo_build_title'] = build_title

# --- diversification layer v2 (final definitions win) ---
def _need_variants(cat):
    base = NEEDS.get(cat) or next((v for k, v in NEEDS.items() if k in cat or cat in k), '毎日の使い勝手を良くする')
    return [base, cat + '選びで失敗したくない人へ', '毎日の暮らしで使う' + cat + 'に', cat + 'の買い替えを考えるときに', '置き場所や使い方で選ぶ' + cat + 'に', cat + 'を長く使いたい人へ', '家族みんなで使う' + cat + 'に', '一人暮らしの' + cat + '選びに']

def _candidates(cat, feats, src):
    needs = _need_variants(cat)
    f = feats or ['使い勝手']
    combos = list(itertools.permutations(f[:7], 2)) or [(f[0], '')]
    pats = [
        '{need}{cat}、{f1}と{f2}が選ぶ決め手になる理由',
        '{f1}の{cat}は{need}、{f2}も見逃せない魅力',
        '{need}選びたい{f1}の{cat}、{f2}で差がつく使い心地',
        '{cat}選びで迷ったら{f1}、{need}うれしい{f2}付き',
        '{f1}・{f2}の{cat}、{need}頼れる一台の魅力',
        '{need}{f1}の{cat}、{f2}まで考えられた設計',
        '{cat}の{f1}が便利、{need}活きる{f2}の工夫',
        '{f1}と{f2}を備えた{cat}、{need}使いたくなる理由',
        '{need}、{f1}と{f2}を備えた{cat}の使い心地',
        '{cat}は{f1}で選ぶ、{need}役立つ{f2}のポイント',
        '{f2}に注目したい{cat}、{f1}と合わせて{need}',
        '{need}比べたい{cat}の{f1}、{f2}も確認したい仕様',
    ]
    seed = int(hashlib.md5((src + cat).encode()).hexdigest()[:6], 16)
    out = []
    for i in range(len(pats) * len(combos) * len(needs)):
        p = pats[(seed + i) % len(pats)]
        f1, f2 = combos[(seed + i // len(pats)) % len(combos)]
        need = needs[(seed + i // (len(pats) * 3)) % len(needs)]
        t = p.format(need=need, cat=cat, f1=f1, f2=f2 or f1).strip()
        t = t.replace('人へ' + cat, '人の' + cat).replace('人へ、', '人に、')
        if t not in out: out.append(t)
    return out

def build_title(*args, **kwargs):
    src, existing = _source(args, kwargs)
    cat = _category(src)
    feats = _features(src, cat)
    best, best_issues = None, None
    for t in _candidates(cat, feats, src):
        iss = title_issues(t, {'title': src, 'existing_titles': existing})
        if not iss: return t
        if best_issues is None or len(iss) < len(best_issues): best, best_issues = t, iss
    tails = ('選び方のポイント','使い方の工夫','比較したい仕様','日常での活かし方','置き場所の考え方','お手入れのしやすさ','家族で使う場面','一人で使う場面','季節ごとの使い方','長く使うための確認点','買い替え時の見直し点','置き場所ごとの使い分け')
    for need in _need_variants(cat):
        for tail in tails:
            for f1 in (feats[:4] or ['']):
                t = ('%s%s、%s%s' % (need, cat, (f1 + 'の') if f1 else '', tail))[:42]
                if not title_issues(t, {'title': src, 'existing_titles': existing}): return t
    return best or (cat + 'の選び方、毎日の使い勝手で比べたいポイント')

# --- v3 final: clean need variants + defensive apply ---
def _need_variants(cat):
    base = NEEDS.get(cat) or next((v for k, v in NEEDS.items() if k in cat or cat in k), '毎日の使い勝手を良くする')
    return [base, '選びで失敗したくない人へ', '毎日の暮らしで使う場面に', '買い替えを考えるときに', '置き場所や使い方で選ぶときに', '長く使いたい人へ', '家族みんなで使う場面に', '一人暮らしの選びに']

_orig_install_final = install
def install(g):
    _orig_install_final(g)
    _apply, _apply_item = g.get('apply'), g.get('apply_item')
    def safe_apply(*args, **kwargs):
        item = next((v for v in list(args) + list(kwargs.values()) if isinstance(v, dict)), None)
        html = args[1] if len(args) > 1 and isinstance(args[1], str) else ''
        try:
            return _apply(*args, **kwargs)
        except Exception as e:
            print('title_seo safe_apply fallback:', e)
            return (fix_title(args[0] if args else '', item, html), html)
    def safe_apply_item(item=None, *args, **kwargs):
        try:
            return _apply_item(item, *args, **kwargs)
        except Exception as e:
            print('title_seo safe_apply_item fallback:', e)
            r = dict(item) if isinstance(item, dict) else {}
            if 'title' in r: r['title'] = fix_title(r['title'], r)
            return r
    if callable(_apply): g['apply'] = safe_apply
    if callable(_apply_item): g['apply_item'] = safe_apply_item

# --- v4 all-flows gate: comparison/separate generation flows too ---
try:
    CATS = list(CATS) + [c for c in ('電動除雪機','除雪機','電熱ベスト','羽毛布団','ゲームコントローラー','レバーレスコントローラー','トラックボール','電気スリッパ','ペット用給水器','枕') if c not in CATS]
    FEATS = list(FEATS) + [f for f in ('手押し型','除雪幅','コード式','電動','物理ボタン','ホットスワップ') if f not in FEATS]
    BRANDS = tuple(BRANDS) + tuple(b for b in ('ハイガー',) if b not in BRANDS)
    BANNED = tuple(BANNED) + tuple(b for b in ('ランキング','おすすめ比較','徹底比較') if b not in BANNED)
    NEEDS.update({'除雪機':'駐車場の雪かきを楽にしたい家庭に','電動除雪機':'駐車場の雪かきを楽にしたい家庭に','電熱ベスト':'寒い日の外出や作業に','枕':'眠りの質を上げたい人に'})
except Exception:
    pass
_orig_install_v4 = install
def install(g):
    if g.get('_dai_title_gate_all_v4'):
        return
    g['_dai_title_gate_all_v4'] = True
    _orig_install_v4(g)
    import re as _re
    def _jp(s):
        return isinstance(s, str) and bool(_re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', s))
    for _name, _fn in list(g.items()):
        if not callable(_fn) or isinstance(_fn, type) or getattr(_fn, '_dai_wrapped_v4', False):
            continue
        _ln = _name.lower()
        if any(x in _ln for x in ('reservation','travel','yoyaku','bluesky','tweet','sns')):
            continue
        _is_title = 'title' in _ln and any(v in _ln for v in ('generate','build','make','create','catch','seo')) and _name not in ('build_title','fix_title','seo_build_title')
        _is_post = any(k in _ln for k in ('post','publish','upload','create_entry','update_entry','edit_entry','submit_entry','create_post','new_entry'))
        if not (_is_title or _is_post):
            continue
        def _wrap(_fn=_fn, _is_title=_is_title):
            def _inner(*args, **kwargs):
                if _is_title:
                    _r = _fn(*args, **kwargs)
                    if isinstance(_r, str) and _r:
                        return fix_title(_r, _r, *args, **kwargs)
                    if isinstance(_r, dict) and 'title' in _r:
                        _r = dict(_r); _r['title'] = fix_title(_r['title'], _r, *args, **kwargs)
                    return _r
                args = list(args); kwargs = dict(kwargs)
                _body = max([a for a in args if isinstance(a, str)] + [v for v in kwargs.values() if isinstance(v, str)] + [''], key=len)
                if _jp(kwargs.get('title')):
                    kwargs['title'] = fix_title(kwargs['title'], kwargs['title'], _body)
                elif args and isinstance(args[0], dict) and _jp(args[0].get('title')):
                    _d = dict(args[0]); _d['title'] = fix_title(_d['title'], _d, _body); args[0] = _d
                else:
                    for _i, _a in enumerate(args):
                        if _jp(_a) and 8 <= len(_a) <= 80 and not _a.startswith('http'):
                            args[_i] = fix_title(_a, _a, _body); break
                return _fn(*args, **kwargs)
            _inner._dai_wrapped_v4 = True
            return _inner
        g[_name] = _wrap()
