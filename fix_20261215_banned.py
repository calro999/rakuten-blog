import pathlib, re
ADD = '"クーポン","%","％","楽天1位","爆売れ","累計販売","私が","私の","私は","僕","変えてから","買ってから","取り戻した","した話","劇的に","圧倒的","絶望","我が家","買ってよかった","使ってみた",'
for path in ('article_generator.py', 'test_generate.py'):
    p = pathlib.Path(path)
    if not p.exists():
        continue
    s = p.read_text(encoding='utf-8')
    if 'クーポン' in s and 'BANNED' in s:
        # still ensure test audit lists get it below if separate
        pass
    t = s
    t = t.replace('BANNED_TITLE_WORDS = [', 'BANNED_TITLE_WORDS = [' + ADD, 1)
    t = t.replace('BANNED_TITLE_WORDS=[', 'BANNED_TITLE_WORDS=[' + ADD, 1)
    t = t.replace('_BANNED_TITLE = [', '_BANNED_TITLE = [' + ADD, 1)
    t = t.replace('_BANNED_TITLE=[', '_BANNED_TITLE=[' + ADD, 1)
    t = t.replace('BANNED_WORDS = [', 'BANNED_WORDS = [' + ADD, 1)
    if t != s:
        p.write_text(t, encoding='utf-8'); print('PATCHED', path)
    else:
        print('NOCHANGE', path)
print('DONE')

# dai title gate all flows 20261227 (comparison etc; reservation/travel excluded)
try:
    import os as _dai_os, sys as _dai_sys
    _dai_sys.path.insert(0, _dai_os.path.dirname(_dai_os.path.abspath(__file__)) or '.')
    _dai_sys.path.insert(0, _dai_os.getcwd())
    import title_seo_20261227 as _dai_ts_all
    _dai_ts_all.install(globals())
except Exception:
    pass
