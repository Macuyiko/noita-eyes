"""Exact block choices at frozen shared-input words; stop at first physical completion."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def turn(slots,h):
    q=(h+33)%83
    slots[h],slots[q]=slots[q],slots[h]
    return slots[-8:]+slots[:-8]

def blocks(entry):
    for a in range(83):
        for c in range(83):
            b,d=(a+33)%83,(c+33)%83
            if len({a,b,c,d})!=4:
                continue
            for places,reads in [((a,b,c,d),(a,a+8,c+16,c+24)),
                                 ((a,c,b,d),(a,c+8,a+16,c+24)),
                                 ((a,c,d,b),(a,c+8,c+16,a+24))]:
                reads=tuple(v%83 for v in reads)
                if max(reads)<41:
                    yield tuple(entry[p] for p in places),reads

def extend(mapping,values,places):
    result=mapping.copy()
    for v,p in zip(values,places,strict=True):
        if v in result:
            if result[v]!=p:
                return
        elif p in result.values():
            return
        result[v]=p
    return result

def search(rows,header,shared):
    state=list(range(83))
    mapping={}
    tasks=[]
    for t in range(49):
        if t in (24,32):
            options=list(blocks(state))
            assert len(options)==2208
            for row in rows:
                tasks.append((row[t:t+4],options))
            state=state[-32:]+state[:-32]
        elif not (24<=t<28 or 32<=t<36):
            h=shared[t]
            assert rows[0][t]==rows[1][t]
            mapping=extend(mapping,[rows[0][t]],[state[h]])
            if mapping is None:
                return None
            state=turn(state,h)
    tasks=[(i,labels,[(p,h) for p,h in opts if extend(mapping,labels,p) is not None]) for i,(labels,opts) in enumerate(tasks)]
    options_at_start=[len(opts) for _,_,opts in tasks]
    def virtual(m):
        for a in range(8,49):
            for b in range(8,49):
                hm=extend(m,header,(a,b))
                if hm is None or any((pos+33)%83 in {hm[v] for v in row} for pos,row in zip((a,b),rows)):
                    continue
                deck=[None]*83
                for v,p in hm.items():
                    deck[p]=v
                unused=iter(sorted(set(range(83))-hm.keys()))
                return [next(unused) if c is None else c for c in deck]
    def visit(m,remaining,choices):
        if not remaining:
            deck=virtual(m)
            if deck:
                return dict(key=deck[8:]+deck[:8],choices=choices,options=options_at_start)
            return
        sets=[]
        for i,labels,opts in remaining:
            candidates=[]
            for p,h in opts:
                mm=extend(m,labels,p)
                if mm is not None and all(c not in mm or 8<=mm[c]<=48 for c in header):
                    candidates.append((mm,h))
            if not candidates:
                return
            sets.append((len(candidates),i,candidates))
        _,i,candidates=min(sets)
        for mm,h in candidates:
            fit=visit(mm,[task for task in remaining if task[0]!=i],choices|{i:h})
            if fit:
                return fit
    return visit(mapping,tasks,{})
if __name__=='__main__':
    d=json.loads((ROOT/'data/corpus.json').read_text())['full']
    old=ROOT/'experiments/naugam_resync_pairing'
    out={}
    for name in ('control','actual'):
        previous='source0' if name=='control' else 'actual'
        rows=json.loads((old/(previous+'.input.json')).read_text())['rows'] if name=='control' else [d[n][1:50] for n in ('E1','W1')]
        h=json.loads((HERE/'control.json').read_text())['headers'] if name=='control' else [d[n][0] for n in ('E1','W1')]
        shared=json.loads((old/(previous+'.json')).read_text())['inputs'][0]
        out[name]=search(rows,h,shared)
        print(name,out[name] is not None,flush=True)
    (HERE/'blocks.json').write_text(json.dumps(out,indent=2))
