import re
import requests

def audit_rakuten_today(date_str: str = "20261214", max_seq: int = 20):
    results = []
    for seq in range(1, max_seq + 1):
        url = f"https://plaza.rakuten.co.jp/jack5555/diary/{date_str}{seq:04d}/"
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            results.append({"seq": seq, "url": url, "http": r.status_code, "ok": False})
            continue
        html = r.text
        body_m = re.search(r'<div[^>]*class="[^"]*diaryText[^"]*"[^>]*>(.*?)</div>\s*<!--', html, re.S) or re.search(r'<div[^>]*id="diary_body"[^>]*>(.*?)</div>', html, re.S)
        body = body_m.group(1) if body_m else html
        text = re.sub(r"<[^>]+>", " ", body)
        has_pr = ("PR" in text[:600] or "アフィリエイト" in text[:600] or "プロモーション" in text[:600])
        has_price = bool(re.search(r"\d{1,3}(?:,\d{3})+円", text))
        has_date = ("時点" in text or "2026" in text)
        has_merit = ("向く人" in text or "おすすめ" in text)
        has_demerit = ("デメリット" in text or "注意点" in text)
        has_faq = ("FAQ" in text or "よくある質問" in text or "Q." in text or "Q：" in text)
        fab = any(w in text for w in ["届いて実際に", "実感しています", "配置してみた"])
        empty_li = bool(re.search(r"<li[^>]*>\s*</li>", html))
        results.append({
            "seq": seq, "url": url, "http": 200,
            "PR": has_pr, "Price": has_price, "Date": has_date,
            "Merit": has_merit, "Demerit": has_demerit, "FAQ": has_faq,
            "NoFab": not fab, "NoEmptyLi": not empty_li,
        })
    return results

if __name__ == "__main__":
    res = audit_rakuten_today()
    for row in res:
        print(row)
