"""Exhaust fresh late-passage entry phases on frozen early keys."""
import hashlib
import json
from pathlib import Path
from stutter_class_histories import ROWS,STARTS,PAIRS,chart,graph_screen

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_passages.json'


def extend(a,k,delta,z,heads,ct,l,r):
    seen=dict(heads)
    blocked={(a*h+b*delta)%83 for h,b in seen.items()}
    best=(l,[],{})
    def rec(t,x,read):
        nonlocal best
        if t>best[0]:best=t,read.copy(),dict(seen)
        if t==r:return True
        h=(pow(a,t-1,83)*z[ct[t]]+x)%83
        if h in blocked:return False
        for b in ([seen[h]] if h in seen else (0,1)):
            dest=(a*h+b*delta)%83
            if dest in seen or dest==h:continue
            fresh=h not in seen;new=dest not in blocked
            seen[h]=b;blocked.add(dest)
            if rec(t+1,(a*x+b*delta)%83,read+[h]):return True
            if fresh:del seen[h]
            if new:blocked.remove(dest)
        return False
    rec(l,k,[])
    return best


def main():
    d=json.loads(PRIOR.read_bytes())
    records=[]
    for batch in d['False'],d['True']:
        for case,r in zip(batch['cases'],batch['results']):
            if 'slots' not in r:continue
            a,D,sg=case;delta=r['delta'];z={int(c):v for c,v in r['slots'].items()}
            hs={}
            for p,ev in r['events'].items():
                if p=='lateE4':continue
                l=21 if p in ('E4','E5') else 25
                k=r['origins'][p]
                for t,b in enumerate(ev,l):
                    h=(pow(a,t-1,83)*z[ROWS[p][t]]+k)%83
                    assert hs.setdefault(h,b)==b
                    k=(a*k+b*delta)%83
            best=(-1,None)
            for k in range(83):
                stop,reads,expanded=extend(a,k,delta,z,hs,ROWS['E4'],68,102)
                if stop>best[0]:best=(stop,(k,reads,expanded))
            stop,(k,reads,expanded)=best
            assert stop>=68+len(r['events'].get('lateE4',[]))
            for p,l in [('E4',68),('W4',71)]:
                x=k
                for i,h in enumerate(reads,l):
                    assert h==(pow(a,i-1,83)*z[ROWS[p][i]]+x)%83
                    x=(a*x+delta*expanded[h])%83
            records.append(dict(case=case,trained=len(r['events'].get('lateE4',[])),
                                longest=stop-68,phase=k,heads=expanded,inputs=reads))
    # Direct cipher-independent contradiction within the assumed affine chart:
    # the two E4/E5 classes differ at raw23 yet their actual heads coincide.
    conflicts=[]
    for D,sign in [(9,-1),(74,1)]:
        a=35;ms,tr=chart(ROWS,a,D,[1,sign,sign])
        sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
        c,d=ROWS['E4'][23],ROWS['E5'][23]
        diff=pow(a,22,83)*(sc['fixed'][d]-sc['fixed'][c])%83
        delta=-D*pow(a,25,83)%83
        offsetgap=(-sign*a*delta)%83
        assert diff==offsetgap==20
        conflicts.append([D,sign,c,d,sc['fixed'][c],sc['fixed'][d],diff])
    out=dict(records=records,conflicts=conflicts,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
             for p in (PRIOR,Path(__file__),HERE/'stutter_class_histories.py',HERE.parent/'data/corpus.json')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print([(r['trained'],r['longest']) for r in records])


if __name__=='__main__':main()
