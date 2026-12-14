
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
