import re, pathlib

GUARD = '''
import json, os, random, time
from datetime import datetime, timezone, timedelta
JST = timezone(timedelta(hours=9))
STATE = "daily_posts.json"
DAILY_MAX_POSTS = int(os.environ.get("DAILY_MAX_POSTS", "20"))
MIN_POST_INTERVAL_SEC = int(os.environ.get("MIN_POST_INTERVAL_SEC", "1800"))
POST_JITTER_MAX_SEC = int(os.environ.get("POST_JITTER_MAX_SEC", "600"))

def _today():
    return datetime.now(JST).strftime("%Y-%m-%d")

def load_state():
    st = {"date": _today(), "count": 0, "last_post_at": None}
    try:
        with open(STATE, encoding="utf-8") as f:
            old = json.load(f)
        if isinstance(old, dict):
            st["last_post_at"] = old.get("last_post_at")
            if old.get("date") == _today():
                st["count"] = int(old.get("count", 0) or 0)
    except Exception:
        pass
    return st

def save_state(st):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=2)

def remaining():
    return max(0, DAILY_MAX_POSTS - load_state()["count"])

def wait_until_allowed(is_draft=False):
    st = load_state()
    print(f"[GUARD] date={st['date']} count={st['count']}/{DAILY_MAX_POSTS} draft={is_draft}")
    if st["count"] >= DAILY_MAX_POSTS:
        print("[GUARD] daily MAX reached; no publish and no overflow draft")
        return False
    last = st.get("last_post_at")
    if last:
        target = float(last) + MIN_POST_INTERVAL_SEC + random.randint(0, POST_JITTER_MAX_SEC)
        wait = target - time.time()
        if wait > 0:
            print(f"[GUARD] interval wait {int(wait)}s (30min+ jitter)")
            time.sleep(wait)
        st = load_state()
        if st["count"] >= DAILY_MAX_POSTS:
            return False
    return True

def record_post(posted_as_publish=True):
    st = load_state()
    if posted_as_publish:
        st["count"] = int(st.get("count", 0)) + 1
    st["last_post_at"] = time.time()
    st["date"] = _today()
    save_state(st)
    print(f"[GUARD] recorded count={st['count']}/{DAILY_MAX_POSTS} publish={posted_as_publish}")
    return st
'''

def rw(path, fn):
    p = pathlib.Path(path)
    if not p.exists():
        print("SKIP missing", path); return
    s = p.read_text(encoding="utf-8")
    t = fn(s)
    if t != s:
        p.write_text(t, encoding="utf-8"); print("PATCHED", path)
    else:
        print("NOCHANGE", path)

pathlib.Path("post_guard.py").write_text(GUARD, encoding="utf-8")
print("WROTE post_guard.py")

COERCE = (
"        if isinstance(clean_title, dict):\n"
"            _it = clean_title\n"
"            clean_title = _it.get('clean_title') or _it.get('title') or ''\n"
"            genre = genre or _it.get('genre', '') or _it.get('category', '')\n"
"            keyword = keyword or _it.get('search_keyword', '') or _it.get('keyword', '')\n"
"        if isinstance(genre, dict):\n"
"            genre = genre.get('genre') or genre.get('name') or ''\n"
"        if isinstance(keyword, dict):\n"
"            keyword = keyword.get('search_keyword') or keyword.get('keyword') or keyword.get('name') or ''\n"
"        clean_title = str(clean_title or ''); genre = str(genre or ''); keyword = str(keyword or '')\n"
)

def fix_generator(s):
    for name in ("validate_and_fix_title", "_build_safe_genre_title"):
        pat = re.compile(r"(def " + name + r"\(self[^)]*\):\n)")
        s, n = pat.subn(r"\1" + COERCE, s, count=1)
        print(name, "coerce inserted", n)
    return s
rw("article_generator.py", fix_generator)

def strip_review_thresholds(s):
    out = []
    for line in s.splitlines(True):
        if ("reviewCount" in line or "reviewAverage" in line) and "sort" not in line and (">=" in line or "<" in line or ">" in line):
            st = line.strip()
            if st.startswith(("and ", "or ")) or st.endswith(("and", "or")):
                print("drop review clause:", st); continue
            if st.startswith("if ") and st.endswith(":"):
                indent = line[:len(line)-len(line.lstrip())]
                out.append(indent + "if False:  # review threshold removed 2026-12-15\n"); continue
            if st.startswith("if ") and ":" in st:
                indent = line[:len(line)-len(line.lstrip())]
                out.append(indent + "pass  # review threshold removed 2026-12-15\n"); continue
            line = re.sub(r">=\s*[0-9.]+", ">= 0", line)
            line = re.sub(r"<\s*[0-9.]+", "< 0", line)
            print("neutralize review line:", line.strip())
        out.append(line)
    return "".join(out)
for f in ("auto_poster.py", "batch_runner.py"):
    rw(f, strip_review_thresholds)

def fix_api(s):
    if "import post_guard" not in s:
        s = "import post_guard\n" + s
    if "wait_until_allowed" not in s:
        s = s.replace("post_mode = 'draft' if is_draft else 'publish'",
            "post_mode = 'draft' if is_draft else 'publish'\n        if not post_guard.wait_until_allowed(is_draft=is_draft):\n            print('[GUARD] post_entry aborted by daily MAX')\n            return False", 1)
    if "record_post" not in s:
        s = s.replace("        return success",
            "        if success:\n            post_guard.record_post(posted_as_publish=(getattr(self, 'last_post_type', post_mode) == 'publish'))\n        return success", 1)
    return s
rw("rakuten_blog_api.py", fix_api)

def fix_auto(s):
    s = re.sub(r"(?m)^(\s*)increment_daily_count\(\)\s*$", r"\1pass  # count recorded centrally in post_guard", s)
    s = re.sub(r"(?m)^(\s*)is_draft = today_posts >= DAILY_MAX_POSTS\s*$",
        r"\1if today_posts >= DAILY_MAX_POSTS:\n\1    print('[GUARD] daily MAX 20 reached; stop (no overflow draft)')\n\1    return\n\1is_draft = False", s)
    return s
rw("auto_poster.py", fix_auto)

def fix_batch(s):
    s = re.sub(r"(?m)^(\s*)increment_daily_count\(\)\s*$", r"\1pass  # count recorded centrally in post_guard", s)
    s = re.sub(r"(?m)^(\s*)is_draft = today_posts >= DAILY_MAX_POSTS\s*$",
        r"\1if today_posts >= DAILY_MAX_POSTS:\n\1    print('[GUARD] daily MAX 20 reached; stop (no overflow draft)')\n\1    break\n\1is_draft = False", s)
    s = re.sub(r"(?m)^(\s*)time\.sleep\(600\)\s*$", r"\1pass  # interval enforced by post_guard (30min+ jitter) in post_entry", s)
    return s
rw("batch_runner.py", fix_batch)

def fix_yml(timeout):
    def fn(s):
        if "DAILY_MAX_POSTS" not in s:
            s = s.replace("jobs:", "env:\n  DAILY_MAX_POSTS: '20'\n  MIN_POST_INTERVAL_SEC: '1800'\n  POST_JITTER_MAX_SEC: '600'\n\nconcurrency:\n  group: rakuten-posting\n  cancel-in-progress: false\n\njobs:", 1)
        if "timeout-minutes" not in s:
            s = s.replace("runs-on: ubuntu-latest", "runs-on: ubuntu-latest\n    timeout-minutes: " + str(timeout), 1)
        s = re.sub(r"git add ([^\n]*?)( \|\| true)?$", lambda m: "git add " + (m.group(1) if "daily_posts.json" in m.group(1) else m.group(1) + " daily_posts.json post_guard.py") + " || true", s, flags=re.M)
        return s
    return fn
rw(".github/workflows/rakuten_blog_auto_poster.yml", fix_yml(90))
rw(".github/workflows/rakuten_blog_batch_poster.yml", fix_yml(350))
print("DONE")

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass
