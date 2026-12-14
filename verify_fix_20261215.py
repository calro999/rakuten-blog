# -*- coding: utf-8 -*-
import pathlib,re
ROOT=pathlib.Path('.')
changed=[]
def read(p):
 return (ROOT/p).read_text(encoding='utf-8') if (ROOT/p).exists() else ''
def write(p,s):
 if read(p)!=s:
  (ROOT/p).write_text(s,encoding='utf-8');changed.append(p);print('PATCHED',p)
for p in ['auto_poster.py','article_generator.py','batch_runner.py','repair_rakuten2.py']:
 for i,line in enumerate(read(p).splitlines(),1):
  if re.search(r'review_count\s*<|review_average\s*<|wait_sec|validate_article_quality|def build_full|class .*Generator|def generate|checked_title|load_dotenv|models\s*=|_discover|Auto-Discovered|使い心地',line):
   print('DIAG',p,i,line.strip()[:180])
for p in ['auto_poster.py','batch_runner.py']:
 s=read(p)
 s=re.sub(r'.*review_count\s*<.*\n','',s)
 s=re.sub(r'.*review_average\s*<.*\n','',s)
 s=re.sub(r'wait_sec\s*=\s*random\.randint\([^)]*\)','wait_sec=600',s)
 s=re.sub(r'time\.sleep\(random\.randint\(15,\s*25\)\)','time.sleep(600)',s)
 s=re.sub(r'time\.sleep\((?:15|20|25)\)','time.sleep(600)',s)
 write(p,s)
p='article_generator.py';s=read(p)
# 非テキストモデル総当たりを除去（画像/音楽/TTS/DeepResearch等）
s=re.sub(r'"[^"]*(?:-image|music|tts|deep-research|antigravity|embedding|veo|imagen|lyria|audio)[^"]*"\s*,?','',s,flags=re.I)
s=re.sub(r"'[^']*(?:-image|music|tts|deep-research|antigravity|embedding|veo|imagen|lyria|audio)[^']*'\s*,?",'',s,flags=re.I)
# .env上書き読込を無効化（Secrets優先）
s=re.sub(r'.*load_dotenv.*\n','',s)
# sanitizeが禁止語を別の禁止語へ置換する問題
s=s.replace('"使い心地": "魅力"','"使い心地": ""').replace("'使い心地': '魅力'","'使い心地': ''")
s=s.replace('"実感": "分かる"','"実感": ""').replace("'実感': '分かる'","'実感': ''")
write(p,s)
print('CHANGED',changed)
import py_compile
for f in ['auto_poster.py','article_generator.py','batch_runner.py']:
 py_compile.compile(f,doraise=True);print('COMPILE OK',f)
