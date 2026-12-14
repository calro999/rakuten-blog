s=open('batch_runner.py',encoding='utf-8').read()
if 'BATCH_RESULT' not in s:
    s+='\n'
    lines=s.splitlines()
    out=[]
    for ln in lines:
        out.append(ln)
        if 'Batch finished' in ln:
            indent=ln[:len(ln)-len(ln.lstrip())]
            out.append(indent+'print(f"BATCH_RESULT posted={success_count} expected={count}")')
            out.append(indent+'if success_count < count:')
            out.append(indent+'    raise SystemExit(1)')
    s=chr(10).join(out)+chr(10)
    open('batch_runner.py','w',encoding='utf-8').write(s)
    print('batch exit patched')
print('FIX12 DONE')
