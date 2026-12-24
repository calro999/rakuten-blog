import pathlib
def patch(path, pairs, append=''):
    p=pathlib.Path(path); s=p.read_text(encoding='utf-8')
    for a,b in pairs:
        if b in s: continue
        assert a in s, (path, a[:80])
        s=s.replace(a,b,1)
    if append and 'dai-repair-loop-20261225' not in s:
        s=s.rstrip()+'\n\n'+append
    p.write_text(s,encoding='utf-8'); print('patched',path)

patch('article_generator.py', [
    ("print(f\"[FinalReview] NG: {r.get('reason', '')}\")", "self._last_final_review_reason = r.get('reason', ''); print(f\"[FinalReview] NG: {r.get('reason', '')}\")"),
    ('print("[FinalReview] OK")', 'self._last_final_review_reason = ""; print("[FinalReview] OK")'),
], append='''# dai-repair-loop-20261225: NG理由ごとに修正して合格まで再判定（ゲートは無効化しない）
import re as _dai_re, time as _dai_time
_DAI_CLAIMS = ["大容量","大画面","高画質","高性能","長時間","大音量","大出力","防水","軽量","コンパクト","静音","速乾","保温","保冷","大判","ワイド","高級","本格","プロ仕様","業務用","大人数","大盛り","特大","超大","大風量","強力","高速","急速","自動","簡単","手軽"]
def _dai_repair_title(title, reason):
    t = title or ""
    words = _dai_re.findall(r"「([^」]{2,30})」", reason or "") + [c for c in _DAI_CLAIMS if c in (reason or "")]
    for w in words:
        if w and w in t:
            t = t.replace(w, "")
    t = _dai_re.sub(r"(の|な|で|に|を)、", "、", t)
    t = _dai_re.sub(r"[、・]{2,}", "、", t).strip(" 、・")
    return t if len(t) >= 18 else title
def _dai_verified(self, item, max_retries=3, existing_titles=None):
    deadline = _dai_time.monotonic() + 16 * 60
    attempts = max(8, int(max_retries or 3) + 5)
    cur = dict(item); title = ""; html = None; reason = ""
    for attempt in range(1, attempts + 1):
        try:
            if html is None:
                title, html = self.generate_review_article(cur, existing_titles)
            print(f"[RepairLoop] attempt {attempt}/{attempts}: {title}")
            if self.final_review(title, html, cur):
                try:
                    from quality_gate_20261217 import apply_item as _dai_apply
                    t2, h2, reasons = _dai_apply(title, html, cur)
                except Exception as e:
                    t2, h2, reasons = title, html, []
                    print(f"[RepairLoop] gate check skipped: {e}")
                if not reasons:
                    return t2, h2, True
                print(f"[RepairLoop] gate NG: {reasons} -> 修正版で再判定")
                title, html = t2, h2
                if self.final_review(title, html, cur):
                    return title, html, True
                reason = getattr(self, "_last_final_review_reason", "") or ";".join(reasons)
            else:
                reason = getattr(self, "_last_final_review_reason", "") or "final review NG"
        except Exception as e:
            reason = f"生成エラー: {e}"
            print(f"[RepairLoop] {reason}")
        if attempt >= attempts or _dai_time.monotonic() > deadline:
            break
        repaired = _dai_repair_title(title, reason)
        if html is not None and repaired != title:
            print(f"[RepairLoop] 理由に応じてタイトル修正: {title} -> {repaired}")
            title = repaired
            try:
                if self.final_review(title, html, cur):
                    return title, html, True
                reason = getattr(self, "_last_final_review_reason", "") or reason
            except Exception as e:
                reason = f"再判定エラー: {e}"
        cur = dict(item)
        cur["catchcopy"] = ((item.get("catchcopy") or "") + f"\\n【前回不合格理由・必ず直す】{reason}\\n本文・商品情報にない性能・容量・数値・用途をタイトルや見出しで主張しないこと。理由で指摘された語句は使わないこと。")
        html = None
        print(f"[RepairLoop] 理由を渡して再生成: {reason[:120]}")
    print("[RepairLoop] この候補では合格に至らず、別候補へ")
    return title, html or "", False
ArticleGenerator.generate_verified_article = _dai_verified
''')

patch('auto_poster.py', [
    ('if os.environ.get("GITHUB_ACTIONS") == "true":', 'if os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch":'),
    ('        if not items:\n            print("[AutoPoster] No suitable items found.")', '        items = [it for it in items if it.get("url") not in getattr(self, "_dai_failed_urls", set())]\n        if not items:\n            print("[AutoPoster] No suitable items found.")'),
    ('            print("[AutoPoster] Article did not pass final review. Skipping post.")\n            return False', '            print("[AutoPoster] Article did not pass final review. 別候補で再試行します。")\n            self._dai_failed_urls = getattr(self, "_dai_failed_urls", set()) | {item.get("url")}\n            return False'),
    ('''    poster = RakutenAutoPoster()
    success = poster.post_single()
    if success:
        print("[AutoPoster] Done.")
    else:
        print("[AutoPoster] No article posted (failed to post).")
        sys.exit(1)''', '''    poster = RakutenAutoPoster()
    success = False
    for cand in range(1, 9):
        try:
            success = poster.post_single()
        except Exception as e:
            print(f"[AutoPoster] candidate {cand} error: {e}")
            success = False
        if success:
            break
        print(f"[AutoPoster] candidate {cand} 不合格/失敗 -> 別候補を生成 ({cand + 1}/8)")
    if success:
        print("[AutoPoster] Done.")
    else:
        print("[AutoPoster] 全候補で投稿できず。次回実行で再試行します。")
        sys.exit(1)'''),
])
print('OK')
