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
        if overlap == 0 and not (price and pr == price):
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
        parts.append('<h3>Q%d. %s</h3><p>A. %s</p>' % (i, pair[0], pair[1]))
    return ''.join(parts)


def fix_title(title, item):
    title = str(title or '').replace('�', '').strip()
    for bad, good in REPLACE:
        title = title.replace(bad, good)
    name = product_name(item)
    if '！' in title:
        head, suffix = title.rsplit('！', 1)
        if suffix.strip() and is_fragment(suffix.strip()):
            title = head + '！' + name
    tokens = title.split()
    while len(tokens) > 1 and tokens[-1] in FRAG:
        tokens.pop()
    title = ' '.join(tokens)
    if name and name not in title and len(title) + len(name) + 1 <= 35:
        title = title + ' ' + name
    if len(title) > 35:
        base = title[:max(1, 34 - len(name))].rstrip(' ！|｜')
        title = base if name in base else base + ' ' + name
    return title[:35]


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
        if suffix.strip() and (is_fragment(suffix.strip()) or name in suffix or any(n in suffix for n in NOUN)):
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
    if len(re.findall(r'Q[1-9][.．]', html)) != 3:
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


def install_gate(cls):
    if getattr(cls, '_quality_gate_20261217', False):
        return cls
    cls._quality_gate_20261217 = True
    orig_clean = cls.get_clean_product_name
    orig_title = cls.generate_blog_title
    orig_build = cls.build_full_featured_article
    orig_final = cls.final_review
    orig_validate = cls.validate_article_quality
    orig_verified = cls.generate_verified_article
    orig_root = getattr(cls, '_root_fix_20261217', None)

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
    
