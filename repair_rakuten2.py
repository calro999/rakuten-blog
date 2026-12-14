# -*- coding: utf-8 -*-
"""楽天ブログ既存記事の監査・自動修正（削除しない）実物API版
本日分を監査し、不合格記事は管理画面の編集画面から再生成タイトル・本文に差し替える。
MODE=audit は監査のみ。
"""
import os, re, sys, time
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
DATE = os.environ.get("TARGET_DATE") or datetime.now(JST).strftime("%Y%m%d")
MODE = os.environ.get("MODE", "repair")

def collect_today():
    import audit_rakuten
    rows = []; missing = 0; seen = {}
    for seq in range(0, 81):
        url = f"https://plaza.rakuten.co.jp/{audit_rakuten.BLOG}/diary/{DATE}{seq:04d}/"
        try:
            res = audit_rakuten.audit(url)
        except Exception as e:
            print(f"{seq:04d} ERROR {e}"); continue
        if res is None:
            missing += 1
            if rows and missing >= 12: break
            continue
        missing = 0
        title, probs, nimgs, cta = res
        s = audit_rakuten.sig(title)
        if s in seen:
            probs = probs + [f"title-pattern-duplicate-of-{seen[s]:04d}"]
        else:
            seen[s] = seq
        rows.append({"seq": seq, "url": url, "title": title, "probs": probs})
        print(f"{seq:04d} {'PASS' if not probs else 'FAIL'} {title} :: {','.join(probs) or 'ok'}")
    return rows

def generate_replacement(existing_titles, seed):
    from auto_poster import EXPANDED_CATEGORIES, fetch_rakuten_items, extract_rakuten_highres_images
    from article_generator import ArticleGenerator
    gen = ArticleGenerator()
    cats = list(EXPANDED_CATEGORIES.items())
    for ci in range(len(cats)):
        genre, keywords = cats[(seed + ci) % len(cats)]
        for kw in keywords:
            for item in fetch_rakuten_items(os.environ.get("RAKUTEN_APP_ID", ""), os.environ.get("RAKUTEN_ACCESS_KEY", ""), os.environ.get("RAKUTEN_AFFILIATE_ID", ""), kw):
                if item["title"][:24] in " ".join(existing_titles):
                    continue
                image_urls = extract_rakuten_highres_images(item, max_images=3)
                gen_input = dict(item)
                gen_input["search_keyword"] = kw
                gen_input["existing_titles"] = existing_titles
                clean_title = gen._extract_clean_title(item["title"])
                title = gen.generate_blog_title(gen_input)
                title = gen.validate_and_fix_title(title, clean_title, gen_input)
                html = gen.build_full_featured_article(gen_input, image_urls, item["affiliateUrl"])
                ok, errs = gen.validate_article_quality(title, html, gen_input)
                print(f"候補 genre={genre} kw={kw} title={title} ok={ok} errs={errs}")
                if ok:
                    return title, html, genre, kw
    return None

def main():
    rows = collect_today()
    print(f"本日分 {len(rows)}件 PASS {sum(1 for r in rows if not r['probs'])}件")
    if MODE == "audit":
        return
    fails = [r for r in rows if r["probs"]]
    if not fails:
        print("修正対象なし"); return
    existing = [r["title"] for r in rows if not r["probs"]]
    from rakuten_blog_api import RakutenBlogAPI
    api = RakutenBlogAPI(os.environ.get("RAKUTEN_BLOG_ID", "jack5555"), os.environ.get("RAKUTEN_BLOG_SESSION_B64"))
    session_file = api._prepare_session_file()
    if not session_file:
        print("セッション準備失敗"); sys.exit(1)
    from playwright.sync_api import sync_playwright
    repaired = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        context = browser.new_context(storage_state=session_file, viewport={"width": 1400, "height": 1000})
        page = context.new_page()
        for idx, row in enumerate(fails):
            got = generate_replacement(existing, seed=idx * 2 + 1)
            if not got:
                print(f"再生成失敗 seq={row['seq']}"); continue
            title, html, genre, kw = got
            page.goto("https://my.plaza.rakuten.co.jp/diary/list/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(3000)
            links = page.eval_on_selector_all("a", "els => els.map(e => [e.innerText.trim().slice(0,80), e.href])")
            print("一覧リンク候補:", [l for l in links if "diary" in l[1]][:20])
            edit_url = None
            for text, href in links:
                if row["title"][:20] and row["title"][:20] in text:
                    edit_url = href; break
            if not edit_url:
                for text, href in links:
                    if f"{DATE}{row['seq']:04d}" in href:
                        edit_url = href; break
            if not edit_url:
                print(f"編集リンクが見つからない seq={row['seq']} title={row['title']}（削除はしない）")
                continue
            print(f"編集画面へ: {edit_url}")
            page.goto(edit_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(3000)
            for sel in ['a:text-is("編集")', 'button:text-is("編集")', 'a:has-text("編集する")']:
                try:
                    loc = page.locator(sel).first
                    if loc.count() and loc.is_visible():
                        loc.click(); page.wait_for_timeout(3000); break
                except Exception:
                    pass
            title_input = None
            for sel in ['input[name="title"]', 'input#title', 'input[placeholder*="タイトル"]']:
                try:
                    loc = page.locator(sel).first
                    if loc.count() and loc.is_visible():
                        title_input = loc; break
                except Exception:
                    pass
            if not title_input:
                print("タイトル入力欄が見つからない", page.url); continue
            title_input.fill(title)
            filled = False
            for sel in ['textarea#diary_write_d_text', 'textarea[name="body"]', 'textarea']:
                try:
                    loc = page.locator(sel).first
                    if loc.count():
                        loc.fill(html); filled = True; break
                except Exception:
                    pass
            if not filled:
                print("本文入力欄が見つからない", page.url); continue
            try:
                api._select_category_and_theme(page, genre, kw)
            except Exception as e:
                print(f"カテゴリ選択スキップ: {e}")
            clicked = False
            for sel in ['button#diary_write_public_submit', 'button:text-is("公開する")', 'button:text-is("更新する")', 'button:text-is("保存する")']:
                try:
                    loc = page.locator(sel).first
                    if loc.count() and loc.is_visible():
                        loc.click(); clicked = True; break
                except Exception:
                    pass
            if not clicked:
                print("更新ボタンが見つからない", page.url); continue
            page.wait_for_timeout(4000)
            try:
                modal = page.locator("button:has-text('OK')").first
                if modal.count() and modal.is_visible():
                    modal.click(); page.wait_for_timeout(3000)
            except Exception:
                pass
            print(f"更新後URL: {page.url} 旧:{row['title']} -> 新:{title}")
            repaired.append((row["url"], title))
            existing.append(title); time.sleep(2)
        browser.close()
    print(f"修正 {len(repaired)}件:")
    for u, t in repaired: print(f" - {t} {u}")
    rows2 = collect_today()
    ok = sum(1 for r in rows2 if not r["probs"])
    print(f"修正後 {len(rows2)}件 PASS {ok}件")
    if ok != len(rows2):
        sys.exit(1)

if __name__ == "__main__":
    main()
