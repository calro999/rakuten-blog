import pathlib
def patch(path, pairs, append=''):
    p=pathlib.Path(path); s=p.read_text(encoding='utf-8')
    for a,b in pairs:
        if b in s: continue
        assert a in s, (path, a[:100])
        s=s.replace(a,b,1)
    if append and 'dai-repair-loop-20261225' not in s:
        s=s.rstrip()+'\n\n'+append
    p.write_text(s,encoding='utf-8'); print('patched',path)

patch('article_generator.py', [], append='''# dai-repair-loop-20261225: NG理由ごとに修正して合格まで再判定（ゲート無効化なし・勝ち型本文は合格時は不変）
import re as _dai_re, time as _dai_time, io as _dai_io, contextlib as _dai_ctx
_DAI_CLAIMS=["大容量","大画面","高画質","高性能","長時間","大音量","大出力","防水","軽量","コンパクト","静音","速乾","保温","保冷","大判","ワイド","高級","本格","プロ仕様","業務用","大人数","大盛り","特大","超大","大風量","強力","高速","急速","自動","簡単","手軽","大容量タイプ"]
def _dai_repair_title(title, reason):
    t=title or ""
    words=_dai_re.findall(r"「([^」]{2,30})」", reason or "")+[c for c in _DAI_CLAIMS if c in (reason or "")]
    for w in words:
        if w and w in t: t=t.replace(w,"")
    t=_dai_re.sub(r"(の|な|で|に|を)、","、",t)
    t=_dai_re.sub(r"[、・]{2,}","、",t).strip(" 、・")
    return t if len(t)>=18 else title
def _dai_review(self,title,html,item,price_str):
    buf=_dai_io.StringIO()
    with _dai_ctx.redirect_stdout(buf):
        ok=self.final_review(title,html,item,price_str)
    out=buf.getvalue(); print(out,end="")
    reason=""
    for line in out.splitlines():
        if "NG" in line: reason=line.strip()
    return ok,reason
def _dai_verified(self,item,image_urls,affiliate_url,posted_cache=None,max_retries=3):
    deadline=_dai_time.monotonic()+16*60
    attempts=max(8,int(max_retries or 3)+5)
    price_val=int(item.get("itemPrice") or item.get("price") or 0)
    price_str=f"{price_val:,}円" if price_val else ""
    cur=dict(item); title=""; html=None; reason=""
    for attempt in range(1,attempts+1):
        try:
            if html is None:
                print(f"[RepairLoop] attempt {attempt}/{attempts} 生成")
                title,html=self.build_full_featured_article(cur,image_urls,affiliate_url,posted_cache)
                title,html=self.root_fix(title,html,cur)
            ok,reason=_dai_review(self,title,html,cur,price_str)
            if ok:
                print(f"[RepairLoop] attempt {attempt} 合格: {title}")
                return True,title,html
        except Exception as e:
            reason=f"生成/判定エラー: {e}"; print(f"[RepairLoop] {reason}")
        if attempt>=attempts or _dai_time.monotonic()>deadline: break
        repaired=_dai_repair_title(title,reason)
        if html is not None and repaired!=title:
            print(f"[RepairLoop] 理由に応じてタイトル修正して再判定: {title} -> {repaired}")
            title=repaired
            try:
                ok,reason2=_dai_review(self,title,html,cur,price_str)
                if ok: return True,title,html
                reason=reason2 or reason
            except Exception as e:
                reason=f"再判定エラー: {e}"
        cur=dict(item)
        cur["itemCaption"]=((item.get("itemCaption") or "")+f"\\n【前回不合格理由・必ず直す】{reason}\\n商品情報・本文にない性能・容量・数値・用途をタイトルや見出しで主張しないこと。指摘された語句は使わないこと。価格・評価・レビュー件数は冒頭の結論に書かないこと。")
        html=None
        print(f"[RepairLoop] 理由を渡して再生成: {reason[:140]}")
    print("[RepairLoop] この候補では合格に至らず別候補へ")
    return False,title,html or ""
ArticleGenerator.generate_verified_article=_dai_verified
''')

patch('auto_poster.py', [
    ('if os.environ.get("GITHUB_ACTIONS") == "true":', 'if os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch":'),
    ("""    if not _review_ok:
        print('[FinalReview] NG after 3 attempts: skip posting')
        return False""", """    if not _review_ok:
        print('[FinalReview] 修復ループでもNG: 別候補で再試行します')
        try: posted_cache.add(target_item.get('itemCode'))
        except Exception: pass
        return False"""),
    ('    attempted_cats = []', '    attempted_cats = []\n    _dai_posted = 0'),
    ('    for art_idx in range(1, target_articles_in_run + 1):', '    for art_idx in range(1, target_articles_in_run * 8 + 1):'),
    ("""        elif not res:
            print(f"[AutoPoster] Article {art_idx} failed. Aborting to avoid infinite loop.")
            sys.exit(1)""", """        elif not res:
            print(f"[AutoPoster] candidate {art_idx} 不合格/失敗 -> 別候補を生成して再試行")
            continue
        _dai_posted += 1
        if _dai_posted >= target_articles_in_run:
            break"""),
    ('    print("[AutoPoster] All target articles completed successfully.")', '    if _dai_posted < target_articles_in_run:\n        print("[AutoPoster] 全候補で目標本数に届かず")\n        sys.exit(1)\n    print("[AutoPoster] All target articles completed successfully.")'),
])
print('OK')
import pathlib as _p
_f=_p.Path('auto_poster.py'); _s=_f.read_text(encoding='utf-8')
_s=_s.replace('\n_dai_posted += 1\nif _dai_posted >= target_articles_in_run:\n    break', '\n        _dai_posted += 1\n        if _dai_posted >= target_articles_in_run:\n            break')
_f.write_text(_s,encoding='utf-8')
