import os

# Force flush all prints for real-time logging in CI/GitHub Actions
import builtins
print = lambda *args, **kwargs: builtins.print(*args, flush=True, **kwargs)

import sys
import json
import random
import re
import time
import base64
import tempfile
import urllib.request
import urllib.parse
import urllib.error
import requests
from playwright.sync_api import sync_playwright
from article_generator import ArticleGenerator
from rakuten_blog_api import RakutenBlogAPI

CACHE_FILE = "posted_cache.txt"
RECENT_CATEGORIES_FILE = "recent_categories.json"
RECENT_KEYWORDS_FILE = "recent_keywords.json"
DAILY_POSTS_FILE = "daily_posts.json"
DAILY_MAX_PUBLIC_POSTS = min(13, int(os.environ.get('DAILY_MAX_POSTS', '15')))
MIN_POST_INTERVAL_SEC = 1800
POST_JITTER_MAX_SEC = 600
# dai gap21 guard 20261225
if os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_EVENT_NAME')!='workflow_dispatch' and os.environ.get('GITHUB_EVENT_NAME')!='workflow_dispatch' and os.environ.get('GITHUB_EVENT_NAME')!='workflow_dispatch':
    import datetime as _dt
    _now=_dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9)))
    _slots=[(0,30),(2,0),(3,30),(5,0),(6,30),(8,0),(9,0),(11,0),(14,0),(16,0),(18,0),(20,0),(22,0)]
    if _now.date().isoformat()=='2026-12-25':
        _slots.append((12,30))
    _mins=_now.hour*60+_now.minute
    if not any(0<=_mins-(h*60+m)<=59 for h,m in _slots):
        print('dai gap21: outside gap slot', _now, 'skip')
        raise SystemExit(0)
    print('dai gap21: gap slot ok', _now)

# 高需要・高成約率 厳選11カテゴリー（1日23件の中で同じジャンルが重ならないよう細分化＆幅拡大）
EXPANDED_CATEGORIES = {
    # 1. デスク下・足元暖房（一人用ヒーター・足元）
    "heating_desk": [
        "デスク下 パネルヒーター 省エネ", "足元ヒーター デスク下 静音 タイマー",
        "着る こたつ 一人用 足元暖房", "足温器 フットウォーマー デスク下 電気"
    ],

    # 2. 一人用こたつ・小型ストーブ
    "heating_room": [
        "一人用 こたつ テーブル コンパクト", "セラミックファンヒーター 人感センサー 速暖 小型",
        "フラットヒーター こたつ 正方形 北欧", "カーボンヒーター 首振り 省エネ 速暖 小型",
        "グラファイトヒーター 即暖 アラジン風 小型", "一人用 ミニこたつ 天板付き"
    ],

    # 3. 電気ブランケット・電気毛布
    "blanket_electric": [
        "電気ブランケット USB 洗える ひざ掛け 大判", "電気ひざ掛け フランネル タイマー付き 丸洗い",
        "極暖 マイクロファイバー 電気毛布 敷き 掛け"
    ],

    # 4. 着る毛布・極暖ブランケット
    "blanket_wearable": [
        "着る毛布 ルームウェア もこもこ メンズ レディース", "着る毛布 ロング丈 フード付き 静電気防止",
        "発熱 コットン ブランケット 綿100% 洗える", "ダウンブランケット 羽毛 洗える ひざ掛け 防寒"
    ],

    # 5. 卓上鍋・おでん・自動調理器
    "cooking_nabe": [
        "電気おでん鍋 卓上 おでん 仕切り付き 保温", "自動調理鍋 電気圧力鍋 レシピ付き 時短",
        "卓上 電気鍋 一人鍋 小型 マルチクッカー", "スロークッカー 電気調理鍋 煮込み料理 保温"
    ],

    # 6. 卓上焼き・揚げ調理家電
    "cooking_grill": [
        "卓上 串揚げ機 フライヤー 卓上 電気 家庭用", "減煙 焼肉プレート 卓上 無煙 ホットプレート",
        "コンパクト ホットプレート たこ焼き プレート付き", "卓上 焼き鳥器 網焼き 晩酌 おうち居酒屋"
    ],

    # 7. 小型テーブル・キッチンワゴン（通年便利家具）
    "furniture_table": [
        "サイドテーブル キャスター付き コの字 ソファ横", "ネストテーブル ローテーブル 円形 北欧 木製",
        "キッチンワゴン スリム キャスター付き 3段 天板付き", "折りたたみ ローテーブル 木目調 ミニテーブル"
    ],

    # 8. 省スペース収納・ラック（通年便利家具）
    "furniture_storage": [
        "隙間収納 幅15cm 幅20cm 洗面所 スリムチェスト", "ハンガーラック スリム 木製 省スペース コートハンガー",
        "ベッドサイドテーブル ワイヤレス充電 引き出し付き", "壁掛け 飾り棚 ウォールシェルフ 賃貸 石膏ボード 無痕"
    ],

    # 9. ふるさと納税（お肉・鍋セット）
    "furusato_meat": [
        "ふるさと納税 黒毛和牛 すき焼き 切り落とし", "ふるさと納税 もつ鍋セット 博多 本場 3〜4人前",
        "ふるさと納税 豚肉 切り落とし 国産 4kg 大容量"
    ],

    # 10. ふるさと納税（海鮮・お米・スイーツ）
    "furusato_seafood_rice": [
        "ふるさと納税 訳あり ホタテ 貝柱 1kg", "ふるさと納税 お米 20kg 新米 食べ比べ",
        "ふるさと納税 カニ カット生ずわいがに 1kg 鍋",
        "ふるさと納税 バスクチーズケーキ 濃厚 スイーツ",
        "ふるさと納税 アイス ジェラート 詰め合わせ",
        "ふるさと納税 生チョコ ガトーショコラ ケーキ"
    ],

    # 11. 暮らしを快適にする便利家電・時短雑貨（幅拡大）
    "lifestyle_gadgets": [
        "電動コーヒーミル コードレス 臼式 挽きたて", "ハンディクリーナー コードレス 車用 卓上 強力",
        "LEDデスクライト クランプ 目に優しい 調光", "自動 ソープディスペンサー 泡 充電式 防水"
    ]
}

CATEGORY_NAMES = {
    "heating_desk": "足元・デスク下暖房",
    "heating_room": "一人用こたつ・小型ヒーター",
    "blanket_electric": "電気ブランケット・電気毛布",
    "blanket_wearable": "着る毛布・極暖ブランケット",
    "cooking_nabe": "自動調理鍋・卓上おでん鍋",
    "cooking_grill": "卓上焼肉・串揚げ・たこ焼き器",
    "furniture_table": "小型サイドテーブル・ワゴン",
    "furniture_storage": "省スペース隙間収納・ラック",
    "furusato_meat": "ふるさと納税 お肉・鍋返礼品",
    "furusato_seafood_rice": "ふるさと納税 海鮮・お米・スイーツ返礼品",
    "lifestyle_gadgets": "暮らしの時短・便利家電雑貨"
}

CATEGORY_THEME_GENRES = {
    "heating_desk": "200",
    "heating_room": "200",
    "blanket_electric": "200",
    "blanket_wearable": "600",
    "cooking_nabe": "200",
    "cooking_grill": "200",
    "furniture_table": "600",
    "furniture_storage": "600",
    "furusato_meat": "300",
    "furusato_seafood_rice": "300",
    "lifestyle_gadgets": "200"
}

# 関連ジャンルID
GENRE_IDS = ["100804", "215787"]

def load_cache() -> set:
    if not os.path.exists(CACHE_FILE):
        return set()
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}

def save_cache(item_number: str):
    with open(CACHE_FILE, "a", encoding="utf-8") as f:
        f.write(f"{item_number}\n")

def load_json_history(filepath: str) -> list:
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def save_json_history(filepath: str, item: str, max_items: int = 5):
    history = load_json_history(filepath)
    if item in history:
        history.remove(item)
    history.append(item)
    if len(history) > max_items:
        history = history[-max_items:]
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Notice: Failed to save history to {filepath}: {e}")

def get_today_jst_str() -> str:
    """日本標準時（JST, UTC+9）の現在日付（YYYY-MM-DD）を取得する"""
    from datetime import datetime, timezone, timedelta
    jst = timezone(timedelta(hours=9))
    return datetime.now(jst).strftime("%Y-%m-%d")

def get_today_post_count() -> int:
    """
    本日の公開投稿数を取得する。
    1. daily_posts.json から本日の記録を取得
    2. daily_posts.json の日付が過去、または存在しない場合は本日は 0 件からスタート
    """
    today_str = get_today_jst_str()
    if os.path.exists(DAILY_POSTS_FILE):
        try:
            with open(DAILY_POSTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and data.get("date") == today_str:
                    return int(data.get("count", 0))
                else:
                    return 0
        except Exception as e:
            print(f"Notice: Could not read {DAILY_POSTS_FILE}: {e}")
    return 0

def increment_today_post_count() -> int:
    """本日の公開投稿数を1増やして保存する"""
    today_str = get_today_jst_str()
    count = get_today_post_count() + 1
    try:
        with open(DAILY_POSTS_FILE, "w", encoding="utf-8") as f:
            json.dump({"date": today_str, "count": count}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Notice: Failed to save {DAILY_POSTS_FILE}: {e}")
    return count

# 各カテゴリーの出現確率比率（1日23件の中で全11ジャンルがバランス良く散らばる配分）
CATEGORY_WEIGHTS = {
    "heating_desk": 0.14,
    "heating_room": 0.16,
    "blanket_electric": 0.10,
    "blanket_wearable": 0.08,
    "cooking_nabe": 0.09,
    "cooking_grill": 0.09,
    "furniture_table": 0.09,
    "furniture_storage": 0.09,
    "furusato_meat": 0.05,
    "furusato_seafood_rice": 0.05,
    "lifestyle_gadgets": 0.06
}

def generate_diverse_keyword(excluded_categories: list = None) -> tuple:
    """
    1日23件の中で同じ商品ジャンルが重ならないよう、直近のカテゴリー履歴（最大9件）を除外して
    全11カテゴリーを順番に散らしながら最適なジャンルとキーワードを選定する。
    戻り値: (category_id, keyword)
    """
    all_categories = [c for c in EXPANDED_CATEGORIES.keys() if not c.startswith('furusato')]
    recent_cats = load_json_history(RECENT_CATEGORIES_FILE)
    
    # 直近9件のカテゴリーを除外対象とする（ほぼ全ジャンルを1周するまで同じジャンルを出さない）
    exclude_count = max(1, len(all_categories) - 2)
    exclude_set = set(recent_cats[-exclude_count:]) if recent_cats else set()
    if excluded_categories:
        exclude_set.update(excluded_categories)
        
    candidates = [c for c in all_categories if c not in exclude_set]
    if not candidates:
        last_cat = recent_cats[-1] if recent_cats else ""
        candidates = [c for c in all_categories if c != last_cat]
        if not candidates:
            candidates = all_categories

    # 重み付け確率による選択
    weights = [CATEGORY_WEIGHTS.get(c, 0.1) for c in candidates]
    total_w = sum(weights)
    norm_weights = [w / total_w for w in weights]
    
    selected_cat = random.choices(candidates, weights=norm_weights, k=1)[0]
    
    # カテゴリー内のキーワードから、直近使われていないキーワードを優先選択
    recent_kws = load_json_history(RECENT_KEYWORDS_FILE)
    kw_candidates = [kw for kw in EXPANDED_CATEGORIES[selected_cat] if kw not in recent_kws[-15:]]
    if not kw_candidates:
        kw_candidates = EXPANDED_CATEGORIES[selected_cat]
        
    selected_kw = random.choice(kw_candidates)
    cat_label = CATEGORY_NAMES.get(selected_cat, selected_cat)
    print(f"Selected Genre: [{cat_label}] -> Keyword: '{selected_kw}'")
    return selected_cat, selected_kw

def generate_keyword() -> str:
    """後方互換用ラッパー"""
    _, kw = generate_diverse_keyword()
    return kw

def fetch_rakuten_items(app_id: str, access_key: str, affiliate_id: str, keyword: str) -> list:
    """楽天市場の商品検索APIからインテリア・雑貨商品を取得。"""
    if not app_id or app_id.startswith("DUMMY"):
        raise ValueError("Error: RAKUTEN_APP_ID environment variable is not set. Please set a valid RAKUTEN_APP_ID in your environment or .env file.")

    print(f"Searching with Keyword: {keyword}")

    base_url = "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260401"
    params = {
        "applicationId": app_id,
        "affiliateId": affiliate_id,
        "keyword": keyword,
        "sort": "standard",
        "hits": 30,
        "format": "json"
    }

    if access_key:
        params["accessKey"] = access_key

    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    try:
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
            items = []
            for entry in data.get("Items", []):
                item_data = entry.get("Item", {})
                if item_data:
                    # 高解像度画像URLの収集（?_ex=... を除去して原寸高解像度化）
                    api_images = []
                    for img_obj in item_data.get("mediumImageUrls", []):
                        u = img_obj.get("imageUrl", "")
                        if u:
                            clean_u = u.split("?")[0]
                            if clean_u not in api_images:
                                api_images.append(clean_u)
                    for img_obj in item_data.get("smallImageUrls", []):
                        u = img_obj.get("imageUrl", "")
                        if u:
                            clean_u = u.split("?")[0]
                            if clean_u not in api_images:
                                api_images.append(clean_u)
                    
                    items.append({
                        "title": item_data.get("itemName"),
                        "itemCaption": item_data.get("itemCaption", ""),
                        "affiliateUrl": item_data.get("affiliateUrl"),
                        "itemUrl": item_data.get("itemUrl", ""),
                        "itemCode": item_data.get("itemCode"),
                        "price": f"{item_data.get('itemPrice', '')}円",
                        "imageUrl": api_images[0] if api_images else "",
                        "imageUrls": api_images
                    })
            return items
    except urllib.error.HTTPError as e:
        try:
            error_body = e.read().decode("utf-8")
            print(f"Failed to fetch from Rakuten Ichiba API (HTTPError): {e}")
            print(f"Error Response Body: {error_body}")
        except Exception:
            print(f"Failed to fetch from Rakuten Ichiba API (HTTPError): {e}")
        return []
    except Exception as e:
        print(f"Failed to fetch from Rakuten Ichiba API: {e}")
        return []

def extract_rakuten_highres_images(item: dict, max_images: int = 6) -> list:
    """
    楽天APIおよび商品ページから高解像度の商品画像（3〜6枚）を確実に抽出する。
    バナー・ロゴ・アイコン等を除外し、クリーンな原寸画像URLのリストを返す。
    """
    images = []
    
    # 1. 楽天APIから取得済みの画像（?_ex=... を除去した原寸画像）
    for img in item.get("imageUrls", []):
        clean_img = img.split("?")[0]
        if clean_img and clean_img not in images:
            images.append(clean_img)
            
    # 2. 商品ページのURLを取得して詳細・スライダー画像を追加抽出
    item_url = item.get("itemUrl") or item.get("affiliateUrl") or ""
    pc_url = ""
    if "pc=" in item_url:
        try:
            parsed = urllib.parse.urlparse(item_url)
            qs = urllib.parse.parse_qs(parsed.query)
            if "pc" in qs and qs["pc"]:
                pc_url = qs["pc"][0]
        except Exception:
            pass
    elif "item.rakuten.co.jp" in item_url:
        pc_url = item_url

    if pc_url and len(images) < max_images:
        print(f"Scraping high-res slider images from product page: {pc_url}...")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--disable-blink-features=AutomationControlled"]
                )
                page = browser.new_page(
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page.goto(pc_url, timeout=20000, wait_until="domcontentloaded")
                time.sleep(2)
                
                img_elements = page.locator('img').all()
                for el in img_elements:
                    src = el.get_attribute("src") or ""
                    # 楽天のスライダー画像・キャビネット画像をターゲットにする
                    if any(domain in src for domain in ["tshop.r10s.jp", "thumbnail.image.rakuten.co.jp", "image.rakuten.co.jp"]):
                        clean_src = src.split("?")[0]
                        # 拡張子チェック（jpg, jpeg, png, webp のみ許可、gifや無拡張子は除外）
                        ext = clean_src.lower().split(".")[-1]
                        if ext not in ["jpg", "jpeg", "png", "webp"]:
                            continue
                        # バナー・ロゴ・キャンペーン・アイコン画像を除外
                        ignore_keywords = [
                            "logo", "banner", "campaign", "ranking", "eco_", "outlet",
                            "icon", "btn", "point", "coupon", "review",
                            "bn_", "bn.", "bntop", "ui1", "ui2", "ui3", "spacer",
                            "link_pro", "other/ui", "common", "header", "footer"
                        ]
                        if any(kw in clean_src.lower() for kw in ignore_keywords):
                            continue
                        if clean_src not in images:
                            images.append(clean_src)
                            if len(images) >= max_images:
                                break
                browser.close()
        except Exception as e:
            print(f"Notice: Product page high-res image extraction skipped or timed out: {e}")

    # 最低3枚、最大6枚に調整
    if not images:
        images = ["https://images.unsplash.com/photo-1513694203232-719a280e022f?w=800&auto=format&fit=crop&q=80"]
    while len(images) < 3:
        # 3枚未満の場合は既存画像を再利用
        images.append(images[len(images) % len(images)])

    print(f"Successfully prepared {len(images[:max_images])} high-resolution images for article.")
    return images[:max_images]

def get_mock_items(keyword: str) -> list:
    """ドライラン用のモックデータを生成。"""
    mock_id = f"mock_{random.randint(100000, 999999)}"
    return [
        {
            "title": f"【北欧風】{keyword} ウッド調ナチュラルデザイン",
            "itemCaption": f"毎日の暮らしを豊かにするモダンな『{keyword}』です。温かみのある木目調デザインで、リビングや寝室に置くだけでQOLが向上し、上質な空間を演出してくれます。使いやすさにこだわり、シンプルでありながら飽きのこない美しいフォルムを実現しました。",
            "affiliateUrl": "https://r18.afl.rakuten.co.jp/mock_interior",
            "itemCode": mock_id,
            "price": "4,980円",
            "imageUrl": "https://images.unsplash.com/photo-1513694203232-719a280e022f?w=800&auto=format&fit=crop&q=80"
        }
    ]

def generate_room_comment_with_llm(item) -> str:
    title = item.get("title")
    price = item.get("price")
    
    prompt = f"""以下の商品情報を基にして、思わず欲しくなる・目を引く「楽天ROOM用の魅力的な1〜3行の短い紹介文（キャッチコピー・煽り文）」を作成してください。
【商品名】: {title[:60]}
【価格】: {price}

【必須ルール】
1. 長さは改行を含めて厳格に1〜3行（60〜130文字程度）。長文やブログのコピペのような説明調は一切禁止。
2. 読んだ瞬間に「これ欲しい！」「使ってみたい！」と直感的に思わせる魅力的なフック・感情を動かす煽りやベネフィットを入れること。
3. 「詳細は楽天市場で」「こちらからチェック」などの案内文やURL誘導は一切入れないこと。
4. 自然な絵文字を1〜3個使用。ハッシュタグは関連するものを2〜3個（末尾に #楽天市場 を含める）。
5. 出力はコメント本文のみ（前置きや解説、引用符などは不要）。
"""

    system_message = (
        "あなたは楽天ROOMで抜群の購買意欲をそそるカリスマインフルエンサーです。"
        "無駄な説明を削ぎ落とし、商品の最大の魅力や使うことで得られる感動を凝縮した、"
        "思わず欲しくなるような心惹かれる1〜3行のキャッチコピー・紹介文を作成してください。"
    )

    def clean_room_text(text):
        cleaned = text.replace("```", "").strip().strip("\'\"")
        for ban in ["詳細は楽天市場", "楽天市場でチェック", "詳細はこちら", "こちらからチェック", "チェックしてみてください"]:
            cleaned = cleaned.replace(ban, "")
        return cleaned.strip()

    # 1. GitHub Models API
    github_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if github_token:
        try:
            print("Attempting to generate ROOM comment with GitHub Models API...")
            headers = {
                "Authorization": f"Bearer {github_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.85,
                "max_tokens": 200
            }
            response = requests.post("https://models.github.ai/inference/chat/completions", headers=headers, json=payload, timeout=25)
            if response.status_code == 200:
                text = clean_room_text(response.json()["choices"][0]["message"]["content"])
                if len(text) >= 15:
                    return text
        except Exception as e:
            print(f"GitHub Models API ROOM generation failed: {e}")

    # 2. Pollinations AI
    try:
        print("Attempting to generate ROOM comment with Pollinations AI...")
        response = requests.post(
            "https://text.pollinations.ai/",
            json={
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                "model": "openai-fast"
            },
            timeout=25
        )
        if response.status_code == 200:
            text = clean_room_text(response.text)
            if len(text) >= 15:
                return text
    except Exception as e:
        print(f"Pollinations AI ROOM failed: {e}")

    # Fallback
    short_hooks = [
        f"これひとつでお部屋や日常の気分が一気に上がる…！✨\n実用性もデザインも満点な注目アイテムです💫\n#おすすめ #楽天市場",
        f"持っているだけで気分が高まる可愛さと機能性🤍\n自分へのご褒美やギフトにも間違いなく喜ばれます🎁\n#お気に入り #楽天市場",
        f"日常がちょっと特別になる、大満足のクオリティ✨\n見つけたら即買いレベルの可愛さ＆使い勝手です！\n#買ってよかった #楽天市場"
    ]
    return random.choice(short_hooks)

def post_to_rakuten_room(item_code: str, comment: str, session_b64: str) -> bool:
    """楽天ROOMへの自動投稿 (コレ！)"""
    # [コレ！停止 2026-12-05] 社長指示により自動コレ！のみ停止中（記事投稿など他の処理は継続）。再開時はこの3行を削除する
    print("[ROOM] 自動コレ！停止中のため、コレ！のみスキップします")
    return False
    if not session_b64:
        print("No session b64 provided for Rakuten Room. Skipping.")
        return False
        
    session_file_path = None
    try:
        decoded_str = base64.b64decode(session_b64).decode('utf-8')
        json.loads(decoded_str)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False, suffix=".json") as temp_file:
            temp_file.write(decoded_str)
            session_file_path = temp_file.name
    except Exception as e:
        print(f"Session decode for Room failed: {e}")
        return False

    print(f"Posting to Rakuten Room (Item: {item_code}) using Playwright...")
    success = False
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--disable-blink-features=AutomationControlled"]
            )
            context = browser.new_context(
                storage_state=session_file_path,
                viewport={"width": 1280, "height": 800},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            warp_url = f"https://room.rakuten.co.jp/mix?itemcode={item_code}&scid=we_room_upc60"
            page.goto(warp_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(4)

            if "login.rakuten.co.jp" in page.url or "login" in page.url.lower():
                print("Error: Session expired or invalid for Rakuten Room.")
                return False

            page_html = page.content()
            if any(term in page_html for term in ["すでにコレ", "すでに登録されています", "すでに登録"]):
                print("This item has already been posted to Rakuten Room. Skipping.")
                return True

            comment_area = page.locator('textarea[placeholder*="コメント"], textarea[placeholder*="オススメ"], textarea[placeholder*="魅力"], textarea').first
            comment_area.wait_for(state="visible", timeout=15000)
            comment_area.fill(comment)
            time.sleep(1)

            submit_btn = page.locator('button:has-text("投稿"), button:has-text("完了"), button:has-text("コレ！"), button[class*="submit"]').first
            submit_btn.scroll_into_view_if_needed()
            time.sleep(1)
            submit_btn.click(force=True)
            print("Clicked Rakuten Room submit button.")
            
            time.sleep(5)
            print("Successfully posted to Rakuten Room!")
            success = True
    except Exception as e:
        print(f"Error posting to Rakuten Room: {e}")
    finally:
        if session_file_path and os.path.exists(session_file_path):
            os.remove(session_file_path)
    return success

FORBIDDEN_TERMS = [
    "ランチョンマット", "クッションカバー", "サボテン", "多肉植物",
    "トイレットペーパー", "ティッシュペーパー", "みかん", "ミカン", "蜜柑",
    "リンゴ", "りんご", "林檎", "シャインマスカット", "ぶどう", "葡萄",
    "いちご", "イチゴ", "苺", "メロン", "スイカ", "桃", "もも", "フルーツ詰め合わせ", "果物"
]

def is_forbidden_item(title: str, caption: str = "") -> bool:
    """指定されたNG商品（ランチョンマット、クッションカバー、サボテン、トイレットペーパー、みかん等）を除外する。"""
    text = (title + " " + caption).lower()
    return any(term.lower() in text for term in FORBIDDEN_TERMS)

def post_single_article(rakuten_app_id: str, rakuten_access_key: str, rakuten_affiliate_id: str, rakuten_blog_id: str, session_b64: str, article_gen: ArticleGenerator, blog_api: RakutenBlogAPI, posted_cache: set, attempted_cats: list) -> bool:
    """
    1記事を検索・生成・投稿（または下書き保存）するコア処理関数。
    """
    selected_cat, keyword = generate_diverse_keyword(excluded_categories=attempted_cats)
    attempted_cats.append(selected_cat)
    if len(attempted_cats) >= len(EXPANDED_CATEGORIES):
        attempted_cats.clear()

    # 楽天市場から商品を検索
    target_item = None
    
    for attempt in range(15):
        if attempt > 0:
            time.sleep(1)
            selected_cat, keyword = generate_diverse_keyword(excluded_categories=attempted_cats)
            attempted_cats.append(selected_cat)
            if len(attempted_cats) >= len(EXPANDED_CATEGORIES):
                attempted_cats.clear()
        
        items = fetch_rakuten_items(rakuten_app_id, rakuten_access_key, rakuten_affiliate_id, keyword)
        if items:
            for item in items:
                code = item["itemCode"]
                title = item.get("title", "")
                caption = item.get("itemCaption", "")
                if code not in posted_cache and not is_forbidden_item(title, caption):
                    target_item = item
                    break
        if target_item:
            break

    if not target_item:
        print("Warning: Standard search limit reached. Executing emergency diverse fall-through search...")
        fallback_kws = [
            ("heating_room", "一人用 こたつ テーブル コンパクト"),
            ("heating_desk", "デスク下 パネルヒーター 省エネ"),
            ("blanket_electric", "電気ブランケット USB 洗える ひざ掛け 大判"),
            ("cooking_nabe", "電気おでん鍋 卓上 おでん 仕切り付き 保温"),
            ("cooking_grill", "減煙 焼肉プレート 卓上 無煙 ホットプレート"),
            ("furniture_table", "サイドテーブル キャスター付き コの字 ソファ横"),
            ("furniture_storage", "隙間収納 幅15cm 幅20cm 洗面所 スリムチェスト"),
            ("furusato_meat", "ふるさと納税 黒毛和牛 すき焼き 切り落とし"),
            ("lifestyle_gadgets", "電動コーヒーミル コードレス 臼式 挽きたて")
        ]
        for fb_cat, fb_kw in fallback_kws:
            items = fetch_rakuten_items(rakuten_app_id, rakuten_access_key, rakuten_affiliate_id, fb_kw)
            for item in items:
                if item["itemCode"] not in posted_cache and not is_forbidden_item(item.get("title", "")):
                    target_item = item
                    selected_cat = fb_cat
                    keyword = fb_kw
                    break
            if target_item:
                break

    if not target_item:
        print("Error: Could not retrieve target item from API.")
        return False

    print(f"Target Item: {target_item['title']} (Code: {target_item['itemCode']})")

    cat_label = CATEGORY_NAMES.get(selected_cat, "暮らし・インテリア")
    
    # 通常の単一商品レビュー記事（1記事1商品で魅力を徹底深掘り）
    # アフィリエイトURL適用
    affiliate_url = target_item["affiliateUrl"]
    if rakuten_affiliate_id and not rakuten_affiliate_id.startswith("DUMMY"):
        prefix = "hb.afl.rakuten.co.jp/hgc/"
        if prefix in affiliate_url:
            parts = affiliate_url.split(prefix)
            subparts = parts[1].split("/", 1)
            if len(subparts) == 2:
                affiliate_url = parts[0] + prefix + rakuten_affiliate_id + "/" + subparts[1]

    # 画像抽出
    highres_images = extract_rakuten_highres_images(target_item, max_images=3)

    # 記事・タイトル生成
    title_raw = target_item["title"]
    clean_title = article_gen.get_clean_product_name(title_raw, keyword)
    generator_input_item = {
        "title": target_item["title"],
        "clean_title": clean_title,
        "price": target_item["price"],
        "caption": target_item["itemCaption"],
        "search_keyword": keyword
    }
    
    _price = str(target_item.get('price', '')).strip()
    _review_ok, blog_title, article_content = article_gen.generate_verified_article(
        item=generator_input_item,
        image_urls=highres_images,
        affiliate_url=affiliate_url,
        posted_cache=posted_cache if 'posted_cache' in locals() else None,
        max_retries=3
    )
    print(f"Generated Title: {blog_title}")
    if not _review_ok:
        print('[FinalReview] 修復ループでもNG: 別候補で再試行します')
        return False

    # 1日23件上限チェック ＆ 下書き50件上限判定
    today_posts = get_today_post_count()
    print(f"Daily Post Check: {today_posts}/{DAILY_MAX_PUBLIC_POSTS} posts made today ({get_today_jst_str()} JST).")

    if today_posts < DAILY_MAX_PUBLIC_POSTS:
        post_mode = "publish"
        allow_publish_fallback = True
        print(f"Daily post slot available ({today_posts+1}/{DAILY_MAX_PUBLIC_POSTS}). Mode: 【公開 (Publish)】")
    else:
        print(f"⚠️ 本日の公開上限（{DAILY_MAX_PUBLIC_POSTS}件）に到達済みです。下書き枠を確認します...")
        draft_count = blog_api.get_draft_count()
        if draft_count >= 50:
            print(f"🚫 下書き件数が{draft_count}件（上限50件以上）に達しているため、本日の追加処理を終了します。")
            return "DRAFT_LIMIT_REACHED"
        else:
            print(f"📝 下書き件数: {draft_count}/50件（50件未満のため、下書き保存モードで追加します）。")
            post_mode = "draft"
            allow_publish_fallback = False

    print(f"Posting to Rakuten Blog (Target Mode: {post_mode}, Allow Fallback: {allow_publish_fallback})...")
    cat_label = CATEGORY_NAMES.get(selected_cat, "暮らし・インテリア")
    theme_genre_id = CATEGORY_THEME_GENRES.get(selected_cat, "600")
    success = blog_api.post_entry(
        title=blog_title,
        html_content=article_content,
        post_mode=post_mode,
        category_name=cat_label,
        theme_keyword=keyword,
        genre_id=theme_genre_id,
        allow_publish_fallback=allow_publish_fallback
    )
    if not success:
        print("Post failed; retrying once with strict Rakuten sanitization...")
        sanitized_content = blog_api._sanitize_for_rakuten(article_content, strict=True)
        success = blog_api.post_entry(
            title=blog_title,
            html_content=sanitized_content,
            post_mode=post_mode,
            category_name=cat_label,
            theme_keyword=keyword,
            genre_id=theme_genre_id,
            allow_publish_fallback=allow_publish_fallback
        )

    if success:
        print("Successfully posted/saved to Rakuten Blog!")
        if blog_api.last_post_type == "publish":
            new_count = increment_today_post_count()
            print(f"📈 Total public posts today updated to: {new_count}/{DAILY_MAX_PUBLIC_POSTS}")
        else:
            print(f"📝 Article safely saved as draft (Total public posts today remains: {get_today_post_count()})")

        save_cache(target_item["itemCode"])
        posted_cache.add(target_item["itemCode"])
        save_json_history(RECENT_CATEGORIES_FILE, selected_cat, max_items=10)
        save_json_history(RECENT_KEYWORDS_FILE, keyword, max_items=25)
        print(f"Updated genre rotation history: logged [{CATEGORY_NAMES.get(selected_cat, selected_cat)}]")
        return True
    else:
        print("Failed to post entry to Rakuten Blog.")
        return False

def main():
    print("=== Starting Rakuten Interior/Goods Blog & Room Poster ===")
    
    # ローカルの .env ファイルがあれば読み込む
    if os.path.exists(".env"):
        print("Loading environment variables from .env file...")
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip().strip('"').strip("'")
    
    rakuten_app_id = os.environ.get("RAKUTEN_APP_ID", "DUMMY_APP_ID")
    rakuten_access_key = os.environ.get("RAKUTEN_ACCESS_KEY", "")
    rakuten_affiliate_id = os.environ.get("RAKUTEN_AFFILIATE_ID", "DUMMY_AFFILIATE_ID")
    rakuten_blog_id = os.environ.get("RAKUTEN_BLOG_ID", "")
    
    session_b64 = (
        os.environ.get("RAKUTEN_BLOG_SESSION_B64") or 
        os.environ.get("ROOM_SESSION_B64") or 
        os.environ.get("HATENA_SESSION_B64")
    )

    posted_cache = load_cache()
    print(f"Loaded {len(posted_cache)} posted items from cache.")

    article_gen = ArticleGenerator()
    article_gen.load_model()
    blog_api = RakutenBlogAPI(blog_id=rakuten_blog_id, session_b64=session_b64)

    # 日本時間（JST）の現在時刻を取得
    from datetime import datetime, timezone, timedelta
    jst = timezone(timedelta(hours=9))
    now_jst = datetime.now(jst)
    print(f"Current JST Time: {now_jst.strftime('%Y-%m-%d %H:%M:%S')}")

    today_posts = get_today_post_count()
    print(f"Today's posted count: {today_posts}/{DAILY_MAX_PUBLIC_POSTS}")

    # 毎日0時台で今日の投稿が2本未満の場合は、確実に2本に達するまで連続投稿
    if now_jst.hour == 0 and today_posts < 2:
        target_articles_in_run = 2 - today_posts
        print(f" Midnight 00:00 JST schedule detected! Posting {target_articles_in_run} article(s) to reach 2 posts in hour 0.")
    else:
        target_articles_in_run = 1

    attempted_cats = []
    _dai_posted = 0
    for art_idx in range(1, target_articles_in_run * 8 + 1):
        if target_articles_in_run > 1:
            print(f"\n--- Running Article {art_idx}/{target_articles_in_run} for this session ---")

        res = post_single_article(
            rakuten_app_id=rakuten_app_id,
            rakuten_access_key=rakuten_access_key,
            rakuten_affiliate_id=rakuten_affiliate_id,
            rakuten_blog_id=rakuten_blog_id,
            session_b64=session_b64,
            article_gen=article_gen,
            blog_api=blog_api,
            posted_cache=posted_cache,
            attempted_cats=attempted_cats
        )

        if res == "DRAFT_LIMIT_REACHED":
            print("Draft limit reached (>=50). Exiting gracefully.")
            break
        elif not res:
            print(f'[AutoPoster] candidate {art_idx} 不合格/失敗 -> 別候補を生成して再試行')
            continue
        _dai_posted += 1
        if _dai_posted >= target_articles_in_run:
            break

        if art_idx < target_articles_in_run:
            wait_sec = random.randint(15, 25)
            print(f"Waiting {wait_sec} seconds before next post in midnight run...")
            time.sleep(wait_sec)

    if _dai_posted < target_articles_in_run and not locals().get("_dai_limit_reached") and _dai_posted == 0:
        print('[AutoPoster] 全候補で目標本数に届かず')
        sys.exit(1)
    print("=== Auto Post Process Completed! ===")


# dai_fix4_extract
try:
    _orig_extract4=extract_rakuten_highres_images
    def extract_rakuten_highres_images(*a,**k):
        import urllib.parse as _up,html as _h
        out=[]
        for u in (_orig_extract4(*a,**k) or []):
            if isinstance(u,str) and 'hbb.afl.rakuten.co.jp' in u:
                q=_up.parse_qs(_up.urlparse(_h.unescape(u)).query);u=(q.get('pc') or [u])[0]
            if u not in out:out.append(u)
        return out
except Exception:
    pass

if __name__ == "__main__":
    main()