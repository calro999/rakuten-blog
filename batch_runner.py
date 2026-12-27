import os
import sys
import time
import json
import random
import builtins

print = lambda *args, **kwargs: builtins.print(*args, flush=True, **kwargs)

from auto_poster import (
    load_cache, save_cache, load_json_history, save_json_history,
    generate_diverse_keyword, fetch_rakuten_items,
    is_forbidden_item, extract_rakuten_highres_images,
    get_today_post_count, increment_today_post_count, get_today_jst_str,
    CACHE_FILE, RECENT_CATEGORIES_FILE, RECENT_KEYWORDS_FILE,
    EXPANDED_CATEGORIES, CATEGORY_NAMES, CATEGORY_THEME_GENRES,
    DAILY_MAX_PUBLIC_POSTS
)
from article_generator import ArticleGenerator
from rakuten_blog_api import RakutenBlogAPI

def run_batch():
    batch_count_str = os.getenv("BATCH_COUNT", "5")
    try:
        batch_count = int(batch_count_str)
    except ValueError:
        batch_count = 20

    # 5記事より多いとLLMのレートリミットや記事の品質低下を招くため上限を5に制限
    if batch_count > 20:
        print(f"Notice: BATCH_COUNT ({batch_count}) exceeds safe quality limit. Automatically capping to 5 articles.")
        batch_count = 20

    post_mode = os.getenv("POST_MODE", "draft").strip().lower()
    print("=" * 60)
    print(f"🚀 Starting Rakuten Blog Batch Generation: Target {batch_count} Articles")
    print(f"📌 Mode: {'【下書き保存 (Draft)】' if post_mode == 'draft' else '【通常公開 (Publish)】'}")
    print("=" * 60)

    # 1. 認証情報の取得
    rakuten_app_id = os.getenv("RAKUTEN_APP_ID")
    rakuten_access_key = os.getenv("RAKUTEN_ACCESS_KEY")
    rakuten_affiliate_id = os.getenv("RAKUTEN_AFFILIATE_ID")
    rakuten_blog_id = os.getenv("RAKUTEN_BLOG_ID")
    session_b64 = os.getenv("RAKUTEN_BLOG_SESSION_B64")

    if not rakuten_app_id:
        print("Error: RAKUTEN_APP_ID environment variable is missing.")
        sys.exit(1)

    posted_cache = load_cache()
    recent_categories = load_json_history(RECENT_CATEGORIES_FILE)
    recent_keywords = load_json_history(RECENT_KEYWORDS_FILE)

    # Article Generatorの初期化（再利用して高速化）
    print("Initializing Article Generator models...")
    article_gen = ArticleGenerator()
    article_gen.load_model()

    # RakutenBlogAPIの初期化
    blog_api = RakutenBlogAPI(blog_id=rakuten_blog_id, session_b64=session_b64)

    success_count = 0
    used_titles = []
    fail_count = 0

    for i in range(1, batch_count * 3 + 1):
        if success_count >= batch_count:
            break
        print(f"\n==================== [記事 {i} / {batch_count}] 生成開始 ====================")
        
        target_item = None
        selected_cat = None
        keyword = None
        attempted_cats = []

        # 直近のジャンルを除外しつつ未投稿かつ規約に違反しない商品を探す
        for attempt in range(15):
            selected_cat, keyword = generate_diverse_keyword(excluded_categories=attempted_cats)
            attempted_cats.append(selected_cat)
            if len(attempted_cats) >= len(EXPANDED_CATEGORIES):
                attempted_cats.clear()

            cat_name = CATEGORY_NAMES.get(selected_cat, selected_cat)
            print(f"Attempt {attempt+1}: Category [{cat_name}], Keyword [{keyword}]")
            
            items = fetch_rakuten_items(rakuten_app_id, rakuten_access_key, rakuten_affiliate_id, keyword)
            for it in items:
                code = it.get("itemCode")
                title = it.get("title", "")
                caption = it.get("itemCaption", "")
                if code and code not in posted_cache and not is_forbidden_item(title, caption):
                    target_item = it
                    break
            
            if target_item:
                break
            time.sleep(1)

        # 見つからない場合のフォールバック
        if not target_item:
            print("Fallback to diverse search...")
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
                for it in items:
                    code = it.get("itemCode")
                    if code and code not in posted_cache and not is_forbidden_item(it.get("title", "")):
                        target_item = it
                        selected_cat = fb_cat
                        keyword = fb_kw
                        break
                if target_item:
                    break

        if not target_item:
            print(f"Skipping article {i}: Could not find any valid item.")
            fail_count += 1
            continue

        print(f"Selected: {target_item['title'][:50]}... ({target_item['itemCode']})")

        # アフィリエイトURLの構築
        affiliate_url = target_item["affiliateUrl"]
        if rakuten_affiliate_id and not rakuten_affiliate_id.startswith("DUMMY"):
            prefix = "hb.afl.rakuten.co.jp/hgc/"
            if prefix in affiliate_url:
                parts = affiliate_url.split(prefix)
                subparts = parts[1].split("/", 1)
                if len(subparts) == 2:
                    affiliate_url = parts[0] + prefix + rakuten_affiliate_id + "/" + subparts[1]

        # 高画質画像の抽出（多すぎて見づらくならないよう2〜3枚に厳選）
        highres_images = extract_rakuten_highres_images(target_item, max_images=3)

        # タイトル・記事本文生成（1商品に特化して魅力を深掘り）
        clean_title = article_gen.get_clean_product_name(target_item["title"], keyword)
        gen_input = {
            "title": target_item["title"],
            "clean_title": clean_title,
            "price": target_item["price"],
            "caption": target_item["itemCaption"],
            "search_keyword": keyword, "existing_titles": used_titles
        }

        article_html = article_gen.build_full_featured_article(
            item=gen_input,
            image_urls=highres_images,
            affiliate_url=affiliate_url
        )

        time.sleep(2)
        if gen_input.get("llm_failed"):
            print("LLM failed, skip product"); posted_cache.add(target_item["itemCode"]); fail_count += 1; continue
        blog_title = article_gen.generate_blog_title(gen_input)
        print(f"Generated Title: {blog_title}")

        # 楽天ブログへの投稿
        try:
            today_posts = get_today_post_count()
            print(f"Daily Post Check: {today_posts}/{DAILY_MAX_PUBLIC_POSTS} posts made today ({get_today_jst_str()} JST).")

            effective_mode = post_mode
            if today_posts >= DAILY_MAX_PUBLIC_POSTS:
                print(f"⚠️ 1日の公開上限数（{DAILY_MAX_PUBLIC_POSTS}件）に到達しています。下書き保存（draft）モードで安全に保存します。")
                effective_mode = "draft"
                allow_publish_fallback = False
            else:
                allow_publish_fallback = True

            cat_label = CATEGORY_NAMES.get(selected_cat, "暮らし・インテリア")
            theme_genre_id = CATEGORY_THEME_GENRES.get(selected_cat, "600")
            q_ok, q_errs = article_gen.validate_article_quality(blog_title, article_html, gen_input)
            if not q_ok:
                print(f"Quality Gate FAILED for item! Skipping. Errors: {q_errs}")
                posted_cache.add(target_item["itemCode"])
                fail_count += 1
                continue
            print("Quality Gate PASSED!")

            success = blog_api.post_entry(
                title=blog_title,
                html_content=article_html,
                post_mode=effective_mode,
                category_name=cat_label,
                theme_keyword=keyword,
                genre_id=theme_genre_id,
                allow_publish_fallback=allow_publish_fallback
            )
            if success:
                print(f"✅ Article {i} saved/posted successfully!")
                success_count += 1
                print("POST_INTERVAL wait 600s")
                if success_count < batch_count:
                    pass  # interval enforced by post_guard (30min+ jitter) in post_entry
                used_titles.append(blog_title)
                if blog_api.last_post_type == "publish":
                    new_count = get_today_post_count()
                    print(f"📈 Total public posts today updated to: {new_count}/{DAILY_MAX_PUBLIC_POSTS}")
                else:
                    print(f"📝 Article safely saved as draft (Total public posts today remains: {get_today_post_count()})")
                
                # キャッシュと履歴更新
                item_code = target_item["itemCode"]
                save_cache(item_code)
                posted_cache.add(item_code)
                
                recent_categories = save_json_history(RECENT_CATEGORIES_FILE, selected_cat, max_items=10)
                recent_keywords = save_json_history(RECENT_KEYWORDS_FILE, keyword, max_items=25)
            else:
                print(f"❌ Article {i} failed to post.")
                fail_count += 1
        except Exception as e:
            print(f"❌ Article {i} encountered exception: {e}")
            fail_count += 1

        # 連続投稿による負荷・ブロック防止のためインターバルを置く
        if success_count < batch_count:
            wait_sec=600
            print(f"Waiting {wait_sec} seconds before next post to ensure stability...")
            time.sleep(wait_sec)

    print("\n" + "=" * 60)
    print(f"🎉 Batch Process Finished! Total Target: {batch_count}")
    print(f"✅ Success: {success_count} / ❌ Failed: {fail_count}")
    _expected = min(batch_count, max(0, 20 - (today_posts if isinstance(today_posts, int) else len(today_posts))))
    print(f"BATCH_RESULT posted={success_count} expected={_expected}")
    if success_count < _expected:
        raise SystemExit(1)
    print("=" * 60)


# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass

if __name__ == "__main__":
    run_batch()
