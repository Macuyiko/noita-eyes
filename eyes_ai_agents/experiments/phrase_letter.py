from phrase_boundary_run import *
def recover():
    t=Test(D)
    a=t.check(list(repair()))
    for i in [*range(39,57),60,61,62]:
        b=[s for s in grow(a,i) if all(s[h]!='1'for h in (39,41,26))];a=[]
        for j in range(0,len(b),16000):a.extend(t.check(b[j:j+16000]))
    t.close()
    assert digest(a)==json.loads(F.with_name('phrase_boundary_run.json').read_text())['digest']
    Path('tmp/phrase_letter.txt').write_text('\n'.join(a)+'\n')
if __name__=='__main__':recover()
def labels(ms,d):
    seq=['3']
    for k,w in W.items():
        r=list(zip(w[23:],d[k][24:]))
        seq.append(str(len(r))+' '+' '.join(f'{a} {b}'for a,b in r))
    seq.append(str(len(ms)))
    out=subprocess.check_output(['tmp/phrase_letter.exe'],input=('\n'.join(seq+ms)+'\n').encode()).decode().splitlines()
    assert len(out)==len(ms) and all(len(s)in(0,87) for s in out)
    return out
def data():
    m=Path('tmp/phrase_letter.txt').read_text().splitlines()
    assert digest(m)==json.loads(F.with_name('phrase_boundary_run.json').read_text())['digest']
    return m
