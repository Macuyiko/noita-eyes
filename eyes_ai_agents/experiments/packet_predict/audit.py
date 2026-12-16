from outside import HERE,ROOT,load_corpus
from collections import Counter
from itertools import product
import json,hashlib
def audit():
    corpus=load_corpus()
    edges=[line.split() for line in (HERE/'cases.in').read_text().splitlines()]
    preds=[line.split() for line in (HERE/'predictions.out').read_text().splitlines()]
    assert len(preds)==len(edges)==1089 and {tuple(r[:4]) for r in preds}==set(map(tuple,edges))
    target=[r for r in preds if r[0]=='0']
    g=dict(zip(corpus['W1'][30:57],corpus['E2'][35:62]))
    s=dict(zip(corpus['E1'][34:50],corpus['W1'][34:50]))
    assert set((int(j),int(x),int(y)) for _,j,x,y,*_ in target)=={(op,x,y) for op,f in enumerate([g,s]) for x,y in f.items()}
    # Independent footprint proof. Fix absolute slots of the two moving-chain
    # starts in the eight-slot packet. Propagate each known edge both ways.
    F=[(i+6)%8 if i<8 else i for i in range(83)]
    G=[(i+1)%83 for i in range(83)]
    eq=[(a,b,f,[f.index(i) for i in range(83)]) for table,f in [(g,G),(s,F)] for a,b in table.items()]
    blocks=[]
    for p,q in product(range(8),repeat=2):
        if p==q:continue
        pos={51:p,65:q};ok=True
        while ok:
            n=len(pos)
            for a,b,f,inv in eq:
                if a in pos and pos.setdefault(b,f[pos[a]])!=f[pos[a]]:ok=False;break
                if b in pos and pos.setdefault(a,inv[pos[b]])!=inv[pos[b]]:ok=False;break
            ok &= len(pos)==len(set(pos.values()))
            if len(pos)==n:break
        if ok:blocks.append([next((x for x in pos if pos[x]==i),None) for i in range(8)])
    assert blocks==[[43,26,16,51,54,56,65,20]]
    frozen=[r.split() for r in (HERE/'frozen.out').read_text().splitlines()]
    known=blocks[0]
    for _,op,x,_,_,_,ans in frozen:
        if op=='1':
            v=int(x);expected=known[(known.index(v)+6)%8] if v in known else v
            assert ans.count('1')==1 and ans[expected]=='1'
    summaries=[]
    for z in range(33):
        rs=[r for r in preds if int(r[0])==z]
        assert len(rs)==33
        summaries.append(dict(single_correct=sum(a.count('1')==1 and a[int(y)]=='1' for _,_,_,y,_,_,a in rs),empty=sum(int(k)==0 for _,_,_,_,_,k,_ in rs),included=sum(a[int(y)]=='1' for _,_,_,y,_,_,a in rs)))
    print(summaries[0],Counter((v['empty'],v['single_correct']) for v in summaries[1:]))
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.in','.cpp','.out','.json') and p.name not in ('result.json','registration.json')]+[ROOT/'data/corpus.json',HERE.parent/'packet_commutator/extend.cpp']
    (HERE/'result.json').write_text(json.dumps(dict(block=known,summaries=summaries,coordinates='zero-based header-inclusive half-open',sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
if __name__=='__main__':audit()
