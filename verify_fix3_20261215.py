import pathlib
p=pathlib.Path('article_generator.py');s=p.read_text(encoding='utf-8')
if '"スペック","叶える"' not in s:
 s=s.replace('"分かった"','"分かった","スペック","叶える","使い勝手","解説","注意点","向く人","私の"',1)
 p.write_text(s,encoding='utf-8')
print('TITLE_BANNED_DONE')
