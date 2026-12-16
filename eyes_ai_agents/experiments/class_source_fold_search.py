"""Explain reversible folding conflicts as class inequalities and learn them."""
import json
import hashlib
from pathlib import Path
import z3
from class_source_returns import ROOT,constraints
from class_source_meeting import case_data
from class_source_paths import obligations,inspect


def diagram(paths,letters):
    ids={c:i for i,c in enumerate(letters)}
    size=len(ids)
    edges=[]
    for a,w,b,*_ in paths:
        u=ids[a]
        for i,c in enumerate(w):
            v=ids[b] if i==len(w)-1 else size
            size+=v==size
            edges.append((u,c,v))
            u=v
    return size,edges


def explain(diag,cls,nheads,forbid=None):
    size,edges=diag
    parent=list(range(size))
    evidence=[frozenset()]*size
    def find(x):
        if parent[x]!=x:
            r,reason=find(parent[x])
            evidence[x]=evidence[x]|reason
            parent[x]=r
        return parent[x],evidence[x]
    while True:
        table={}
        changed=False
        for u,c,v in edges:
            for a,b,d in ((u,v,0),(v,u,1)):
                k=(find(a)[0],cls[c],d)
                if k not in table:
                    table[k]=(a,c,b)
                    continue
                x,y,z=table[k]
                rb,eb=find(b)
                rz,ez=find(z)
                if rb==rz:
                    continue
                # The table key was current at insertion. Subsequent joins
                # preserve that equality, even if its representative changes.
                ra,ea=find(a)
                rx,ex=find(x)
                assert ra==rx
                reason=eb|ez|ea|ex
                if c!=y:
                    reason=reason|{tuple(sorted((c,y)))}
                if max(rb,rz)<nheads:
                    return reason
                parent[max(rb,rz)]=min(rb,rz)
                evidence[max(rb,rz)]=reason
                changed=True
        if not changed:
            if forbid:
                a,b=forbid
                ra,ea=find(a)
                rb,eb=find(b)
                if ra==rb:
                    return ea|eb
            return None


def run(raw,pt,k,budget,negatives=False):
    letters=sorted({c for r in pt.values() for c in r})
    paths=obligations(raw,pt,{c:c for c in letters})
    diagrams=[diagram([p for p in paths if len(p[1])<=lim],letters) for lim in (6,9,14,24,45,200)]
    var={c:z3.Int(f'z{i}') for i,c in enumerate(letters)}
    solver=z3.Solver()
    solver.set(timeout=4000)
    for i,c in enumerate(letters):
        solver.add(var[c]>=0,var[c]<min(k,i+1))
    def block(clause):
        solver.add(z3.Or(*(var[a]!=var[b] for a,b in sorted(clause))))
    for clause in constraints(raw,pt,max_lag=9):
        block(clause)
    histogram={}
    for iteration in range(budget+1):
        status=solver.check()
        if status!=z3.sat or iteration==budget:
            return dict(status='unsat' if status==z3.unsat else 'unknown',rounds=iteration,histogram=histogram)
        m=solver.model()
        cls={c:m.eval(var[c]).as_long() for c in letters}
        for diag in diagrams:
            reason=explain(diag,cls,len(letters))
            if reason is not None:
                break
        negative=None
        if reason is None:
            audit=inspect(raw,pt,cls)
            if not negatives or audit['reason']=='no obstruction':
                return dict(status='passes_positive_folding',classes=cls,rounds=iteration,
                            complete_scan=audit,histogram=histogram)
            p=audit['panel']
            i,j=[v-2 for v in audit['raw']]
            negative=(pt[p][i],tuple(pt[p][i:j]),'!absent',p,i,j)
            test=diagram(paths+[negative],letters+['!absent'])
            reason=explain(test,cls,len(letters),(len(letters),letters.index(pt[p][j])))
            assert reason is not None
        # Independent certificate replay: merge only the claimed equal pairs;
        # every other letter has a private permutation. A contradiction must
        # still occur in the independently implemented folder.
        minimal={c:c for c in letters}
        for a,b in reason:
            old,new=minimal[a],minimal[b]
            minimal={c:(new if v==old else v) for c,v in minimal.items()}
        from class_source_paths import fold
        short_paths=[(a,tuple(minimal[c] for c in w),b) for a,w,b,*_ in paths]
        heads,_=fold(short_paths,letters)
        if negative:
            x,w,z,p,i,j=negative
            check_paths=short_paths+[(x,tuple(minimal[c] for c in w),z)]
            h,_=fold(check_paths,letters+[z])
            assert len(set(heads.values()))<len(letters) or h[z]==h[pt[p][j]]
        else:
            assert len(set(heads.values()))<len(letters)
        block(reason)
        histogram[len(reason)]=histogram.get(len(reason),0)+1


if __name__=='__main__':
    import random
    rng=random.Random(1376)
    for _ in range(8):
        cls={c:c%3 for c in range(7)}
        perms=[rng.sample(range(13),13) for _ in range(3)]
        raw={}
        pt={}
        for p in range(4):
            row=rng.sample(range(13),13)
            pt[p]=rng.choices(range(7),k=25)
            raw[p]=[]
            for h in pt[p]:
                raw[p].append(row[h])
                row=[row[x] for x in perms[cls[h]]]
        paths=obligations(raw,pt,{x:x for x in cls})
        assert explain(diagram(paths,list(cls)),cls,7) is None
    import sys
    negatives='--nonreturns' in sys.argv
    path=ROOT/'data/corpus.json'
    prior=ROOT/'experiments/inverse_successor_head/result.json'
    ctrl=ROOT/'experiments/omission_actual/inputs.json'
    real=json.loads(path.read_text())['full']
    control=dict(zip(real,next(c['full'] for c in json.loads(ctrl.read_text())['cases'] if c['name']=='control')))
    results=[]
    for case in json.loads(prior.read_text(encoding='utf8'))['cases']:
        if case['profile']!='printable':
            continue
        raw={p:r[2:] for p,r in (real if case['name']=='actual' else control).items()}
        pt=case_data(raw,case)
        for k in ((4,5) if negatives else (3,4)):
            r=run(raw,pt,k,150,negatives)
            print(case['name'],k,r,flush=True)
            results.append(dict(case=case['name'],k=k,**r))
    output=dict(results=results,coords='raw2:end; frozen printable source',
                hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                [path,prior,ctrl,Path(__file__),*[Path(__file__).with_name(f) for f in
                ['class_source_paths.py','class_source_meeting.py','class_source_returns.py']]]})
    dest=Path(__file__).with_name('class_source_nonreturns.json') if negatives else Path(__file__).with_suffix('.json')
    dest.write_text(json.dumps(output))
