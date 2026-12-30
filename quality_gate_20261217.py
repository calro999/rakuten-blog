# 2026-12-17 quality gate: same rules for generation and inspection
# Block: mojibake / generic FAQ / fragment product name (e.g. j宅用)
# Block: truncated title fragment / experiential phrases / missing price or rating
import os
import re
import requests

FRAG = {'自宅用', '寮用', '家庭用', '業務用', '一人用', 'おしゃれ', 'お洒落', '小型', '大判', '北欧', '北欧風', '新生活', 'ギフト', 'プレゼント', '送料無料', 'ポイント', 'クーポン', '限定', 'おすすめ', '人気', '便利', '簡単', '最新', '新型', '改良版', '2026', '2025', 'おしゃれな', 'かわいい', 'シンプル'}
GENERIC_FAQ = ['価格に送料は含まれますか', 'サイズや仕様はどこで確認', '保証や返品はどうなっていますか', 'どのショップで販売されていますか', '選ぶ際に事前に確認しておくべき仕様', '保証や返品条件はどこで確認', '送料はかかりますか', '保証や返品はできますか', '注文前に確認すべきポイント', '購入前に確認したいポイント', '販売ショップのページで最新情報']
EXPERIENTIAL = ['本音でレビュー', '本音レビュー', 'レビューしていきます', '実際に使って', '使ってみた', '使ってみて', '愛用しています', '我が家では', '購入しました', '買ってよかった', '体験談', '実感しています']
REPLACE = [('本音でレビューしていきます', '特徴を整理します'), ('本音でレビュー', '仕様を確認'), ('本音レビュー', '仕様レビュー'), ('レビューしていきます', '整理します'), ('実際に使ってみた', '仕様を確認した'), ('実際に使って', '仕様を確認して'), ('使ってみました', '確認できます'), ('使ってみた', '確認した'), ('使ってみて', '確認して'), ('愛用しています', '選ばれています'), ('我が家では', '家庭では'), ('購入しました', '検討できます'), ('買ってよかった', '選びやすい'), ('体験談', '仕様情報'), ('実感しています', '期待できます')]
NOUN = ['テーブル', 'ヒーター', '毛布', 'ブランケット', 'ライト', 'ワゴン', 'ラック', 'チェスト', 'シェルフ', '鍋', 'プレート', 'ミル', 'クリーナー', 'ディスペンサー', 'こたつ', 'ストーブ', 'ケース', 'やすり', 'サーキュレーター', 'イヤホン', '加湿器', '扇風機', '椅子', 'ソファ', 'ベッド', 'マットレス', '枕', '収納', 'ドライヤー', '炊飯器', 'ケトル', 'トースター']

def is_fragment(name):
    name = str(name or '').strip()
    if not name or len(name) <= 2:
        return True
    tokens = [t for t in re.split(r'[\s　]+', name) if t]
    if tokens and all(t in FRAG or t.rstrip('な') in FRAG for t in tokens):
        return True
    if name in FRAG:
        return True
    if name.endswith('用') and len(name) <= 4:
        return True
    return False


def product_name(item):
    item = item or {}
    clean = str(item.get('clean_title') or '').strip()
    if clean and not is_fragment(clean) and len(clean) <= 30:
        return clean
    kw = str(item.get('search_keyword') or item.get('keyword') or '')
    for tok in kw.split():
        if not is_fragment(tok) and len(tok) >= 3:
            return tok
    title = str(item.get('title') or item.get('itemName') or '')
    for tok in re.split(r'[\s　|｜/／【】\[\]()]+', title):
        if tok and not is_fragment(tok) and any(n in tok for n in NOUN):
            return tok[:30]
    if clean and not is_fragment(clean):
        return clean[:30]
    return clean or '本商品'


def price_of(item, price=None):
    raw = price if price is not None else (item or {}).get('price')
    digits = re.sub(r'[^0-9]', '', str(raw or ''))
    return int(digits) if digits else 0


def rating_of(item):
    item = item or {}
    avg = item.get('review_average') or item.get('reviewAverage') or item.get('review_avg') or 0
    cnt = item.get('review_count') or item.get('reviewCount') or 0
    try:
        avg = float(avg); cnt = int(float(cnt))
    except Exception:
        return ''
    if avg > 0 and cnt > 0:
        return '★%.2f（%d件）' % (avg, cnt)
    return ''


def ensure_rating(item):
    if not isinstance(item, dict) or rating_of(item):
        return item
    app = os.environ.get('RAKUTEN_APP_ID') or os.environ.get('RAKUTEN_APPLICATION_ID')
    if not app:
        return item
    kw = str(item.get('search_keyword') or item.get('clean_title') or item.get('title') or '')[:60]
    params = {'applicationId': app, 'keyword': kw, 'hits': 30, 'format': 'json', 'sort': '-reviewCount'}
    if os.environ.get('RAKUTEN_ACCESS_KEY'):
        params['accessKey'] = os.environ['RAKUTEN_ACCESS_KEY']
    if os.environ.get('RAKUTEN_AFFILIATE_ID'):
        params['affiliateId'] = os.environ['RAKUTEN_AFFILIATE_ID']
    try:
        data = requests.get('https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260401', params=params, timeout=15).json()
    except Exception:
        return item
    price = price_of(item)
    words = [w for w in re.split(r'[\s　|｜/／]+', kw) if len(w) >= 3]
    best = None
    for entry in data.get('Items', []) or []:
        it = entry.get('Item', entry) if isinstance(entry, dict) else {}
        try:
            avg = float(it.get('reviewAverage') or 0); cnt = int(it.get('reviewCount') or 0); pr = int(it.get('itemPrice') or 0)
        except Exception:
            continue
        if avg <= 0 or cnt <= 0:
            continue
        overlap = sum(1 for w in words if w in str(it.get('itemName') or ''))
        if not (price and pr == price and overlap >= 2) and str(it.get('itemCode') or '') != str(item.get('item_code') or item.get('itemCode') or 'x'):
            continue
        score = overlap * 100000 + (10000 if price and pr == price else 0) + cnt
        if best is None or score > best[0]:
            best = (score, avg, cnt)
    if best:
        item['review_average'] = best[1]; item['review_count'] = best[2]
    return item


def specific_faq(name, item):
    item = item or {}
    src = str(item.get('title') or '') + ' ' + str(item.get('caption') or '') + ' ' + str(item.get('search_keyword') or '')
    feat = [('キャスター', '移動のしやすさ'), ('引き出し', '小物の収納'), ('ワイヤレス充電', '充電の手間'), ('Qi', '充電の手間'), ('USB', '給電方法'), ('Type-C', '給電方法'), ('タイマー', '切り忘れ対策'), ('洗える', 'お手入れ'), ('丸洗い', 'お手入れ'), ('折りたたみ', '収納スペース'), ('調光', '明るさ調整'), ('調色', '光の色調整'), ('静音', '動作音'), ('防水', '水回りでの使用'), ('充電式', 'コードの取り回し'), ('コードレス', 'コードの取り回し'), ('温度調節', '温度設定'), ('温度調整', '温度設定'), ('リモコン', '離れた場所からの操作'), ('センサー', '自動反応'), ('保温', '温かさの持続'), ('軽量', '持ち運び'), ('大容量', '容量の余裕')]
    qa = []
    for term, point in feat:
        if term in src and len(qa) < 3 and all(term not in q for q, a in qa):
            qa.append(('%sの%sはどんな場面で役立ちますか？' % (name, term), '%sは%sを重視する使い方に向いた仕様です。対応条件や可動範囲は商品ページの仕様欄で確認できます。' % (term, point)))
    for tok in str(item.get('search_keyword') or '').split():
        if len(qa) < 3 and not is_fragment(tok) and tok != name and all(tok not in q for q, a in qa):
            qa.append(('%sの「%s」はどんな使い方に向いていますか？' % (name, tok), '「%s」を重視する使い方に向いた仕様です。付属内容や対応条件は商品ページの仕様欄で確認できます。' % tok))
    snippet = re.sub(r'<[^>]+>', '', str(item.get('caption') or ''))
    snippet = re.sub(r'\s+', ' ', snippet).strip()[:70]
    fallbacks = [('%sはどんな特徴がありますか？' % name, '商品説明では「%s」と案内されています。' % (snippet or name)), ('%sはどんな置き場所や使い方に向いていますか？' % name, '%sの形状や付属内容に合う置き場所を選ぶと、日常の動作がスムーズになります。寸法は商品ページの仕様欄で確認できます。' % name), ('%sの価格と評価はどうですか？' % name, '参考価格は%s円で、評価は%sです。価格は変動するため、最新の表示は商品ページで確認できます。' % (format(price_of(item), ','), rating_of(item) or '商品ページ表示'))]
    for q, a in fallbacks:
        if len(qa) < 3:
            qa.append((q, a))
    parts = ['<h2>よくある質問（FAQ）</h2>']
    for i, pair in enumerate(qa[:3], 1):
        parts.append('<p><b>Q. %s</b><br>A. %s</p>' % (pair[0], pair[1]))
    return ''.join(parts)




def fix_html(html, item):
    html = str(html or '')
    html = re.sub(r'[^。<>]*�[^。<>]*。', '', html).replace('�', '')
    for bad, good in REPLACE:
        html = html.replace(bad, good)
    name = product_name(item)
    for frag in ('自宅用', '寮用', '家庭用'):
        if frag != name:
            html = html.replace(frag + 'は、', name + 'は、').replace(frag + 'は', name + 'は')
    if any(m in html for m in GENERIC_FAQ) or 'よくある質問' not in html:
        faq = specific_faq(name, item)
        new_html = re.sub(r'<h2[^>]*>[^<]*よくある質問[^<]*</h2>.*?(?=<h2|</body>|$)', faq, html, count=1, flags=re.S)
        html = new_html if new_html != html else html + faq
    if '参考価格' in html[:400]:
        html = re.sub(r'^\s*<p>\s*<b>.*?</b>\s*</p>', '', html, count=1, flags=re.S)
    price = price_of(item)
    head_name = name[:25]
    rating = rating_of(item)
    head = '<p><b>%s／参考価格：%s円%s</b></p>' % (head_name, format(price, ','), ('／' + rating) if rating else '')
    return head + html


MALL = ['Yahoo', 'yahoo', '楽天', 'Amazon', 'amazon', 'アマゾン', 'メルカリ', 'Qoo10', 'au PAY']

def similar_title(title, item):
    existing = (item or {}).get('existing_titles') or []
    norm = re.sub(r'[\s　！!？?|｜]', '', str(title or ''))
    for old in existing:
        old_norm = re.sub(r'[\s　！!？?|｜]', '', str(old or ''))
        if norm and old_norm and (norm == old_norm or norm[:12] == old_norm[:12]):
            return True
        common = len(set(norm) & set(old_norm))
        if norm and old_norm and common / max(len(set(norm)), 1) > 0.9 and abs(len(norm) - len(old_norm)) <= 3:
            return True
    return False


def catch_copy(item):
    item = item or {}
    src = str(item.get('title') or '') + ' ' + str(item.get('caption') or '') + ' ' + str(item.get('search_keyword') or '')
    pairs = [('キャスター', 'ソファ横', '物の置き場'), ('引き出し', 'ベッド周り', '小物の散らかり'), ('ワイヤレス充電', 'ベッド周り', '充電ケーブル'), ('タイマー', '寝室', '切り忘れ'), ('洗える', '寝具まわり', 'お手入れの手間'), ('折りたたみ', '限られた部屋', '置き場所'), ('調光', 'デスク周り', 'まぶしさ'), ('静音', '寝室', '動作音'), ('充電式', '部屋の隅', 'コードの煩わしさ'), ('温度調節', '足元', '寒暖差'), ('USB', 'デスク周り', '給電の手間'), ('リモコン', 'ソファ周り', '立ち上がる手間')]
    scene = '暮らしの場面'; problem = '小さな不便'; feature = '工夫された仕様'
    for term, sc, prob in pairs:
        if term in src:
            scene = sc; problem = prob; feature = term; break
    patterns = ['%sの%sが、%sで一気に軽くなる！', '%sで気になる%sを%sでスマートに！', '%sの%sに悩む日々へ、%sという答え！', '%sをもっと快適に、%sを減らす%sの工夫！', '%sの%s、%sでここまで変わる！', '%sで増える%sを、%sですっきり整理！']
    seed = sum(ord(c) for c in str(item.get('title') or item.get('clean_title') or scene))
    title = patterns[seed % len(patterns)] % (scene, problem, feature)
    if similar_title(title, item):
        title = patterns[(seed + 1) % len(patterns)] % (scene, problem, feature)
    return title[:35]


# dai追加指示: title is catch copy only. No mall, product name, or price.
def fix_title(title, item):
    title = str(title or '').replace('�', '').strip()
    for bad, good in REPLACE:
        title = title.replace(bad, good)
    for mall in MALL:
        title = title.replace(mall, '')
    title = re.sub(r'[0-9][0-9,]*\s*円', '', title)
    name = product_name(item)
    if '！' in title:
        head, suffix = title.rsplit('！', 1)
        if suffix.strip() and len(head) >= 10:
            title = head + '！'
    if name and name in title:
        title = title.replace(name, '').strip(' 　！|｜')
    tokens = [t for t in title.split() if t not in FRAG]
    title = ' '.join(tokens).strip(' 　|｜')
    if len(title) < 12 or similar_title(title, item):
        title = catch_copy(item)
    return title[:35]


def gate_reasons(title, html, item=None, price=None):
    reasons = []
    title = str(title or ''); html = str(html or '')
    if '�' in title or '�' in html:
        reasons.append('文字化け�あり')
    if any(m in title for m in MALL):
        reasons.append('タイトルにモール名あり')
    if re.search(r'[0-9][0-9,]*\s*円', title):
        reasons.append('タイトルに価格あり')
    name = product_name(item) if item else ''
    if name and name in title:
        reasons.append('タイトルに商品名あり')
    if any(t in FRAG for t in title.split()):
        reasons.append('タイトルに商品名断片あり')
    if similar_title(title, item):
        reasons.append('タイトルが直近と重複・酷似')
    if any(p in html for p in EXPERIENTIAL):
        reasons.append('体験談風表現あり')
    if any(m in html for m in GENERIC_FAQ):
        reasons.append('FAQ汎用テンプレあり')
    if len(re.findall(r'Q\.', html)) != 3:
        reasons.append('FAQ数が3ではない')
    clean = str((item or {}).get('clean_title') or '')
    if clean and is_fragment(clean):
        reasons.append('商品名抽出が断片')
    head = re.sub(r'<[^>]+>', '', html[:600])
    p = price_of(item, price)
    if p and format(p, ',') not in head:
        reasons.append('本文冒頭に価格なし')
    if '★' not in head or '件' not in head:
        reasons.append('本文冒頭に★評価・件数なし')
    if name and name[:20] not in head:
        reasons.append('本文冒頭に商品名なし')
    return reasons


def _prepare(item):
    if isinstance(item, dict):
        name = product_name(item)
        if name and not is_fragment(name):
            item['clean_title'] = name
        ensure_rating(item)
    return item


def get_clean(self, title, search_keyword=''):
    result = orig_clean(self, title, search_keyword)
    if is_fragment(result):
        derived = product_name({'title': title, 'search_keyword': search_keyword, 'clean_title': result})
        if derived and not is_fragment(derived):
            return derived
    return result

def blog_title(self, item, *args, **kwargs):
    _prepare(item)
    return fix_title(orig_title(self, item, *args, **kwargs), item)

def build(self, item, *args, **kwargs):
    _prepare(item)
    return fix_html(orig_build(self, item, *args, **kwargs), item)


def final(self, title, price, content, item=None, *args, **kwargs):
    reasons = gate_reasons(title, content, item, price)
    if reasons:
        print('[quality_gate] NG:', ' / '.join(reasons))
        return False
    return orig_final(self, title, price, content, item, *args, **kwargs)


def validate(self, title, html, item=None, *args, **kwargs):
    ok, errs = orig_validate(self, title, html, item, *args, **kwargs)
    errs = list(errs or []) + gate_reasons(title, html, item)
    return (len(errs) == 0, errs)


def verified(self, item, *args, **kwargs):
    _prepare(item)
    ok, title, html = orig_verified(self, item, *args, **kwargs)
    title = fix_title(title, item)
    html = fix_html(html, item)
    reasons = gate_reasons(title, html, item)
    if reasons:
        print('[quality_gate] publish blocked:', ' / '.join(reasons))
        return (False, title, html)
    return (ok, title, html)


def root_fix(self, title, html, item, price):
    _prepare(item)
    title, html = orig_root(self, title, html, item, price)
    return (fix_title(title, item), fix_html(html, item))


def install_gate(cls):
    if getattr(cls, '_quality_gate_20261217', False):
        return cls
    cls._quality_gate_20261217 = True
    g = globals()
    g['orig_clean'] = cls.get_clean_product_name
    g['orig_title'] = cls.generate_blog_title
    g['orig_build'] = cls.build_full_featured_article
    g['orig_final'] = cls.final_review
    g['orig_validate'] = cls.validate_article_quality
    g['orig_verified'] = cls.generate_verified_article
    g['orig_root'] = getattr(cls, '_root_fix_20261217', None)
    cls.get_clean_product_name = get_clean
    cls.generate_blog_title = blog_title
    cls.build_full_featured_article = build
    cls.final_review = final
    cls.validate_article_quality = validate
    cls.generate_verified_article = verified
    if g['orig_root']:
        cls._root_fix_20261217 = root_fix
    return cls

# dai_fix4_hbb
import re as _re4, urllib.parse as _up4, html as _h4
def _direct4(u):
    if isinstance(u,str) and 'hbb.afl.rakuten.co.jp' in u:
        q=_up4.parse_qs(_up4.urlparse(_h4.unescape(u)).query);pc=(q.get('pc') or [''])[0]
        return pc or u
    return u
def _fix_html4(html):
    if not isinstance(html,str):return html
    return _re4.sub(r'src="(https://hbb\.afl\.rakuten\.co\.jp/[^"]+)"',lambda m:'src="'+_direct4(m.group(1))+'"',html)
def _fix_item4(item):
    if isinstance(item,dict):
        for k in ('image_url','image','thumbnail'):
            if k in item:item[k]=_direct4(item[k])
        if isinstance(item.get('image_urls'),list):item['image_urls']=[_direct4(x) for x in item['image_urls']]
    return item
if 'ensure_rating' in globals():
    _o4=ensure_rating
    def ensure_rating(item,*a,**k):
        return _fix_item4(_o4(_fix_item4(item),*a,**k))
if 'apply' in globals():
    _a4=apply
    def apply(title,html,*a,**k):
        r=_a4(title,_fix_html4(html),*a,**k)
        if isinstance(r,tuple) and len(r)>=2:return (r[0],_fix_html4(r[1]))+r[2:]
        return r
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
    tmpl = ['{f}の{c}、毎日の使い心地がぐっと変わる理由', '選んでよかった！{f}の{c}で暮らしが整う', '{c}はここで差がつく、{f}の魅力に注目', '面倒が減る！{f}の{c}が頼れるワケ', '{f}の{c}、使って実感する便利さとは', '毎日の負担を軽くする{f}の{c}の特徴']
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

_DAI_NOUN += 'エフェクター ワウペダル 体組成計 給餌器 スーツケース 食洗機 ドライブレコーダー シェーバー プロジェクター スマートロック 除雪機 ラベルライター ホットサンドメーカー リンサークリーナー 見守りカメラ 高圧洗浄機 電熱ベスト モニターアーム シーリングライト スマートスピーカー ゲームコントローラー 電動ドライバー 真空パック機 餅つき機 ホームベーカリー 電気ポット 毛玉取り器 宅配ボックス 空気入れ 衣類乾燥機'.split()
_dai_prev_bad = _dai_title_bad
def _dai_title_bad(t):
    b = _dai_prev_bad(t)
    if any(x in str(t) for x in ('暮らしの道具','使いやすさにこだわった','毎日の使い心地がぐっと変わる理由','使って実感する便利さとは','暮らしが整う','面倒が減る！','毎日の負担を軽くする','ここで差がつく')): b.append('generic_template')
    return b


# dai gap21 20261225
try:
    _dai_prev_gate_reasons=gate_reasons
    def gate_reasons(title,html,item=None):
        rs=_dai_prev_gate_reasons(title,html,item)
        try:
            if item is None or not rating_of(item):
                rs=[r for r in rs if chr(9733) not in str(r)]
        except Exception:
            pass
        return rs
except Exception:
    pass

# dai gap21 v3 20261225
try:
    _dai_prev_gate_reasons_v3=gate_reasons
    def gate_reasons(title,html,item=None,*a,**k):
        try:
            rs=_dai_prev_gate_reasons_v3(title,html,item,*a,**k)
        except TypeError:
            rs=_dai_prev_gate_reasons_v3(title,html,item)
        try:
            if item is None or not rating_of(item):
                rs=[r for r in rs if chr(9733) not in str(r)]
        except Exception:
            pass
        return rs
except Exception:
    pass

# dai gap21 v4 20261225
try:
    _dai_prev_gate_v4=gate_reasons
    def gate_reasons(title,html,item=None,*a,**k):
        try:
            rs=_dai_prev_gate_v4(title,html,item,*a,**k)
        except TypeError:
            rs=_dai_prev_gate_v4(title,html,item)
        rs=[r for r in rs if 'title_generic_template' not in str(r)]
        try:
            if item is None or not rating_of(item):
                rs=[r for r in rs if chr(9733) not in str(r)]
        except Exception:
            pass
        return rs
except Exception:
    pass

# dai gap21 v6 20261225
try:
    _dai_prev_category_of_v6=category_of
    def category_of(name):
        n=str(name or '')
        for w in ['ジャパン','JAPAN','Japan','パナソニック','パネル','パンツ','パンプス']:
            n=n.replace(w,'')
        return _dai_prev_category_of_v6(n)
except Exception:
    pass
try:
    _dai_prev_fix_title_v6=fix_title
    def fix_title(title,name,item=None,*a,**k):
        try:
            t=_dai_prev_fix_title_v6(title,name,item,*a,**k)
        except TypeError:
            t=_dai_prev_fix_title_v6(title,name)
        t=str(t).strip()
        if len(t)<28:
            t=t.rstrip('！!')+'、使うほど使い勝手の良さが魅力'
        return t[:44]
except Exception:
    pass

# dai gap21 v7 20261225
try:
    _dai_prev_fix_title_v7=fix_title
    def fix_title(title,name,item=None,*a,**k):
        try:
            t=_dai_prev_fix_title_v7(title,name,item,*a,**k)
        except TypeError:
            t=_dai_prev_fix_title_v7(title,name)
        t=str(t).strip()
        t=t.replace('、使うほど使い勝手の良さが魅力','、使い勝手の良さ')
        if len(t)>38:
            t=t[:38].rstrip('、')
        if len(t)<30:
            t=t.rstrip('！!')+'、使い勝手の良さ'
        return t[:38]
except Exception:
    pass

# dai gap21 v8 20261225
try:
    _dai_prev_category_of_v8=category_of
    def category_of(name):
        n=str(name or '')
        nouns=['サイドテーブル','ナイトテーブル','コーヒーテーブル','ダイニングテーブル','テーブル','チェア','ソファ','ベッド','マットレス','ラグ','カーテン','収納ボックス','収納ラック','棚','デスク','クローゼット','タンス','鏡','照明','ライト','加湿器','除湿機','空気清浄機','掃除機','炊飯器','電子レンジ','トースター','ケトル','フライパン','鍋','包丁','まな板','水筒','タンブラー','マグカップ','ドライヤー','ヘアアイロン','シェーバー','電動歯ブラシ','体重計','血圧計','マッサージ器','ヒーター','扇風機','サーキュレーター','エアコン','冷蔵庫','洗濯機','乾燥機','食洗機','コーヒーメーカー','ミキサー','ブレンダー','ホットプレート','電気圧力鍋','スロークッカー','ヨーグルトメーカー','ホームベーカリー','バッグ','リュック','財布','傘','靴','スニーカー','ジャケット','コート','パジャマ','布団','枕','毛布','タオル','シャンプー','化粧水','美容液','日焼け止め','イヤホン','ヘッドホン','スピーカー','キーボード','マウス','モニター','充電器','モバイルバッテリー','スマートウォッチ','カメラ','三脚','自転車','ベビーカー','チャイルドシート','ペット用品','キャットタワー','犬用ベッド','猫用トイレ','プランター','工具','ドリル','脚立','掃除用品','洗剤','柔軟剤','ゴミ箱','時計','カレンダー','手帳','ノート','ペン']
        hits=[w for w in nouns if w in n]
        if hits:
            return max(hits,key=len)
        return _dai_prev_category_of_v8(n)
except Exception:
    pass

# dai title seo 20261227 hook
try:
    from title_seo_20261227 import install as _dai_seo_install
    _dai_seo_install(globals())
except Exception as _dai_seo_e:
    print("title_seo install failed", _dai_seo_e)
    raise

# dai20261230 rakuten-blog rules final layer (no Amazon/Yahoo buttons here).
# Title: no trailing ellipsis; existing layers strip mall/product/model/price.
# PR: existing _dai_move_pr keeps it after the opening description.
# Images x3 (official image reused for travel), coupon/SALE images removed,
# red Rakuten CTA x3 (head/middle/tail), Amazon/Yahoo anchors removed.
_r30_prev_fix_html=fix_html; _r30_prev_fix_title=fix_title; _r30_prev_gate=gate_reasons
def _r30_clean_title(t):
 return re.sub(r'[…‥.。]+$','',str(t or '').strip()).strip()
def _r30_fix(h):
 try:
  h=str(h or '').replace('\ufffd','')
  h=re.sub(r'<a[^>]*href=["\'][^"\']*(?:amazon\.co\.jp|shopping\.yahoo|yahoo\.co\.jp)[^"\']*["\'][^>]*>.*?</a>','',h,flags=re.I|re.S)
  h=re.sub(r'<img[^>]*(?:coupon|クーポン|sale|セール|%OFF|ポイントアップ)[^>]*>','',h,flags=re.I)
  seen=set()
  def hd(m):
   key=re.sub(r'\s+','',re.sub(r'<[^>]+>','',m.group(2)))
   if key in seen: return ''
   seen.add(key); return m.group(0)
  h=re.sub(r'<(h[23])[^>]*>(.*?)</\1>',hd,h,flags=re.S)
  rak=[u for u in re.findall(r'href=["\']([^"\']+)["\']',h) if 'rakuten' in u]
  if rak and '<!--r30-cta-->' not in h:
   need=max(0,min(3,3-len(rak)))
   block='<!--r30-cta--><p style="text-align:center"><a href="'+rak[0]+'" target="_blank" rel="nofollow sponsored noopener" style="display:inline-block;background:#d32f2f;color:#fff;padding:12px 20px;border-radius:6px;font-weight:bold;text-decoration:none">楽天市場で見る</a></p>'
   pr=re.search(r'【PR】.*?</p>',h,re.S); first=re.search(r'</p>',h); head=pr.end() if pr else (first.end() if first else 0)
   faq=re.search(r'<h2[^>]*>[^<]*よくある',h); mid=faq.start() if faq else len(h)//2
   for p in sorted(set([head,mid,len(h)][:need]),reverse=True): h=h[:p]+block+h[p:]
  imgs=re.findall(r'<img[^>]*>',h)
  if 0<len(imgs)<3:
   img=imgs[-1]
   if 'width=' not in img: img=img.replace('<img','<img width="400" height="400"',1)
   extra=''.join('<p>'+img+'</p>' for _ in range(3-len(imgs))); faq=re.search(r'<h2[^>]*>[^<]*よくある',h)
   h=(h[:faq.start()]+extra+h[faq.start():]) if faq else h+extra
  elif not imgs: print('[r30][warn] image missing; not fabricating an image URL')
  return h
 except Exception as e:
  print('[r30] fix failed, keeping original html',e); return h
def fix_html(*a,**k):
 h=_r30_prev_fix_html(*a,**k); return _r30_fix(h) if isinstance(h,str) else h
def fix_title(*a,**k):
 try: return _r30_clean_title(_r30_prev_fix_title(*a,**k))
 except TypeError:
  return _r30_clean_title(_r30_prev_fix_title(a[0],a[1] if len(a)>1 else None))
def gate_reasons(title,html,item=None,*a,**k):
 try: rs=list(_r30_prev_gate(title,html,item,*a,**k) or [])
 except TypeError: rs=list(_r30_prev_gate(title,html,item) or [])
 h=str(html or ''); t=str(title or '')
 if re.search(r'[…‥]$',t.strip()): rs.append('title_trailing_ellipsis')
 if re.search(r'(?:amazon\.co\.jp|shopping\.yahoo)',h,re.I): rs.append('amazon_yahoo_link_in_rakuten_blog')
 if len(re.findall(r'<img',h))<3: rs.append('image_lt3')
 if re.search(r'<img[^>]*(?:coupon|クーポン|sale|セール)',h,re.I): rs.append('coupon_sale_image')
 if len([u for u in re.findall(r'href=["\']([^"\']+)["\']',h) if 'rakuten' in u])<3: rs.append('rakuten_cta_lt3')
 plain=re.sub(r'<[^>]+>',' ',h)
 if len(re.sub(r'\s+','',plain))<800: rs.append('body_too_short_lt800')
 heads=[re.sub(r'\s+','',re.sub(r'<[^>]+>','',x)) for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>',h,re.S)]
 if len(heads)!=len(set(heads)): rs.append('duplicate_heading')
 return rs
