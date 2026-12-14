# -*- coding: utf-8 -*-
"""楽天ブログ本日分監査（新基準）
タイトル価格なし/文型重複なし、前半に画像・価格・性能、CTA楽天一致・最大3、
型番/取得日は必須にしない。STRICT=1でちょうど20件・全件合格でなければ失敗。
"""
import os, re, sys, requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
DATE = os.environ.get("TARGET_DATE") or datetime.now(JST).strftime("%Y%m%d")
BLOG = os.environ.get("RAKUTEN_BLOG_ID", "jack5555")
UA = {"User-Agent": "Mozilla/5.0"}

def sig(t):
    t = re.sub(r"「[^」]+」", "「X」", t or "")
    return re.sub(r"[0-9,]+", "#", t)

def audit(url):
    r = requests.get(url, headers=UA, timeout=30)
    if r.status_code != 200:
        return None
    soup = BeautifulSoup(r.text, "html.parser")
    title = (soup.title.get_text(strip=True) if soup.title else "").split("|")[0].strip()
    art = soup.find("article") or soup
    html = str(art)
    text = re.sub(r"\n{2,}", "\n", art.get_text("\n"))
    _pi = html.find('【PR】')
    if _pi >= 0:
        html = html[_pi:]
        text = text[text.find('【PR】'):] if '【PR】' in text else text
    for _end in ['記事の感想', 'この記事へのトラックバック', 'コメントを書く']:
        _ei = html.find(_end)
        if _ei > 0:
            html = html[:_ei]
        _ti = text.find(_end)
        if _ti > 0:
            text = text[:_ti]
    art = BeautifulSoup(html, "html.parser")
    half = html[:int(len(html) * 0.7)]
    p = []
    if re.search(r'[0-9],[0-9][0-9][0-9][0-9],[0-9][0-9][0-9]円', text):
        p.append('malformed-price')
    for _w in ['スペックと特徴', '失敗しない活用法', '整理して選ぶ', 'に変えた話', '暮らしが変わった', '使ってみた', '買ってよかった', '愛用しています', 'リピートしています', '手放せない', '試して分かった', '試してみた', '使ってみて', '使い心地', '実感できる', '実感する']:
        if _w in title or _w in text:
            p.append('template-or-experience:' + _w)
    if 'よくある質問（FAQ）' in text:
        p.append('generic-faq-dup')
    if re.search(r"[0-9,]+円|[￥¥][0-9]", title): p.append("title-price")
    if re.search(r"20\d\d[-/年]", title): p.append("title-date")
    for ph in ["購入前に知っておきたい", "スペック・デメリット・価格", "徹底レビュー", "完全ガイド"]:
        if ph in title: p.append("title-template")
    if len(text) < 800: p.append(f"short:{len(text)}")
    if "PR" not in text[:600]: p.append("no-PR-head")
    if re.search(r"(?<![0-9,])0円", text): p.append("price-0yen")
    if not re.search(r"[1-9][0-9,]{2,}円", text): p.append("no-price")
    half = html[:len(html)//2]; half_text = BeautifulSoup(half, "html.parser").get_text(" ")
    if "<img" not in half: p.append("no-front-image")
    if not re.search(r"[1-9][0-9,]{2,}円", half_text): p.append("no-front-price")
    if not any(w in half_text for w in ["性能", "使い勝手", "便利", "メリット", "機能", "快適", "時短", "手間"]):
        p.append("no-front-performance")
    for label, pat in [("fit", r"向いている人|向く人"), ("unfit", r"向いていない人|向かない人"), ("demerit", r"デメリット")]:
        if not re.search(pat, text): p.append("no-" + label)
    faq = text.split("よくある質問")[-1] if "よくある質問" in text else text.split("FAQ")[-1] if "FAQ" in text else ""
    qs = len(re.findall(r"Q\s*\d*\s*[.．:：]", faq)); ans = len(re.findall(r"A\s*\d*\s*[.．:：]", faq))
    if qs < 2: p.append(f"faq-q:{qs}")
    if ans < 2: p.append(f"faq-a:{ans}")
    for bad in ["情報取得日", "取得日", "プレースホルダ", "{{TODO}}", "Lorem", "○○", "△△", "実際に使ってみました", "購入して試しました"]:
        if bad in text: p.append("bad:" + bad)
    anchors = [(a.get("href") or "", a.get_text(strip=True)) for a in art.find_all("a")]
    ctas = [(h, t) for h, t in anchors if any(w in t for w in ["楽天", "Amazon", "Yahoo", "チェック", "見る", "購入"])]
    if len(ctas) > 4: p.append(f"cta:{len(ctas)}")
    if not ctas: p.append("no-cta")
    for h, t in ctas:
        if "rakuten.co.jp" not in h: p.append("cta-non-rakuten:" + h[:50])
        if "Amazon" in t or "Yahoo" in t: p.append("cta-label-mismatch")
    imgs = []
    for im in art.find_all("img"):
        src = im.get("src") or ""
        if src and any(k in src for k in ("r10s.jp", "image.rakuten", "shop.r10s")):
            imgs.append(src)
    if not imgs: p.append("no-product-image")
    broken = 0
    for src in imgs[:6]:
        try:
            h = requests.head(src, headers=UA, timeout=15, allow_redirects=True)
            if h.status_code >= 400:
                g = requests.get(src, headers=UA, timeout=15, stream=True)
                if g.status_code >= 400: broken += 1
        except Exception:
            broken += 1
    if broken: p.append(f"broken-img:{broken}/{len(imgs[:6])}")
    return title, p, len(imgs), len(ctas)

def main():
    total = passed = missing = 0
    seen_sigs = {}
    for seq in range(0, 81):
        url = f"https://plaza.rakuten.co.jp/{BLOG}/diary/{DATE}{seq:04d}/"
        try:
            res = audit(url)
        except Exception as e:
            print(f"{seq:04d} ERROR {e} {url}", flush=True); continue
        if res is None:
            missing += 1
            if total and missing >= 12: break
            continue
        missing = 0; total += 1
        title, probs, nimgs, cta = res
        s = sig(title)
        if s in seen_sigs:
            probs.append(f"title-pattern-duplicate-of-{seen_sigs[s]:04d}")
        else:
            seen_sigs[s] = seq
        ok = not probs
        passed += 1 if ok else 0
        print(f"{seq:04d} {'PASS' if ok else 'FAIL'} imgs={nimgs} cta={cta} {title} :: {','.join(probs) or 'ok'} {url}", flush=True)
    print(f"SUMMARY date={DATE} total={total} pass={passed} fail={total-passed}")
    if os.environ.get("STRICT") == "1" and (total != 20 or passed != total):
        sys.exit(1)

if __name__ == "__main__":
    main()
