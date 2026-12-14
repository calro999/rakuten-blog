import re

def strip_methods(path, names):
    lines=open(path,encoding='utf-8').read().splitlines(True)
    out=[]; skip=None
    for ln in lines:
        m=re.match(r'^(\s*)def\s+(\w+)\s*\(',ln)
        if m:
            skip=len(m.group(1)) if m.group(2) in names else None
            if skip is not None:
                print('STRIP',path,m.group(2)); continue
        if skip is not None:
            if ln.strip() and len(ln)-len(ln.lstrip())<=skip:
                skip=None
            else:
                continue
        out.append(ln)
    open(path,'w',encoding='utf-8').write(''.join(out))

BAD={'_generate_with_groq','_generate_with_github_models','_generate_with_openrouter','_generate_with_huggingface','_generate_with_pollinations','_generate_with_github','_generate_with_cerebras','_generate_with_mistral'}
strip_methods('article_generator.py',BAD)
s=open('article_generator.py',encoding='utf-8').read()
lines=[]
for ln in s.splitlines():
    if re.search(r'_generate_with_(?!gemini)',ln) and 'def ' not in ln:
        print('DROP provider line:',ln.strip()[:80]); continue
    if re.search(r'GROQ|OPENROUTER|HUGGINGFACE|POLLINATIONS|CEREBRAS|MISTRAL',ln):
        print('DROP env line:',ln.strip()[:80]); continue
    lines.append(ln)
    if '_generate_with_gemini' in ln and ('(' in ln and 'def ' not in ln) and ('gemini' in ln.lower()):
        # duplicate provider tuple entry for Gemini retries if it looks like a list entry
        if ln.strip().startswith('(') or ln.strip().endswith(','):
            lines.append(ln); lines.append(ln)
            print('GEMINI retry entries added')
s='\n'.join(lines)+'\n'
open('article_generator.py','w',encoding='utf-8').write(s)
low=s.lower()
assert 'groq' not in low and 'pollinations' not in low and 'openrouter' not in low, [w for w in ('groq','pollinations','openrouter') if w in low]
print('GEMINI_ONLY rakuten article_generator OK')
# auto_poster ROOM generation: drop non-Gemini endpoints lines if present
s=open('auto_poster.py',encoding='utf-8').read()
if 'pollinations' in s.lower() or 'models.github' in s.lower():
    print('WARN auto_poster still has non-gemini endpoint; leaving for manual check')
print('FIX9 DONE')
