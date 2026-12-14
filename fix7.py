import pathlib, re
def patch(path, pairs):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new, 1)
            print(path, 'OK', old[:60])
        else:
            print(path, 'MISS', old[:60])
    p.write_text(s, encoding='utf-8')
NL = chr(10)
# 価格ラベルを必ず「N,NNN円」形式に正規化（行単位で置換）
p = pathlib.Path('article_generator.py')
lines = p.read_text(encoding='utf-8').split(NL)
out = []
i = 0
while i < len(lines):
    if lines[i].strip() == 'if price is None:':
        indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
        out.append(indent + '_digits = re.sub(r"[^0-9]", "", str(price or ""))')
        out.append(indent + 'price_label = f"{int(_digits):,}円" if _digits and int(_digits) > 0 else "0円"')
        # 元のif/elif/elseブロックを読み飛ばす
        i += 1
        while i < len(lines) and (lines[i].strip().startswith(('price_label =', 'elif ', 'else:'))):
            i += 1
        continue
    out.append(lines[i])
    i += 1
p.write_text(NL.join(out), encoding='utf-8')
print('price_label normalized')
# batch: レビュー閾値・終了コード・llm_failed
patch('batch_runner.py', [
    ('if code not in posted_cache and not is_forbidden_item(title, caption):', 'if code not in posted_cache and not is_forbidden_item(title, caption) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl"):'),
    ('print(f"Batch finished: {success_count} succeeded, {fail_count} failed")', 'print(f"Batch finished: {success_count} succeeded, {fail_count} failed")' + NL + '    if success_count < batch_count:' + NL + '        sys.exit(1)'),
])
patch('auto_poster.py', [
    ('if code not in posted_cache and not is_forbidden_item(title, caption):', 'if code not in posted_cache and not is_forbidden_item(title, caption) and int(item.get("reviewCount") or 0) >= 30 and float(item.get("reviewAverage") or 0) >= 4.0 and item.get("imageUrl"):'),
])
print('fix7 done')
