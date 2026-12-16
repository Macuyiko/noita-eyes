"""Exact six-cell opening projection on freely placed header labels."""
from pathlib import Path
import hashlib
import json
import itertools

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def step(origins,h):
    s=origins.copy()
    j=(h+33)%83
    s[h],s[j]=s[j],s[h]
    return s[-8:]+s[:-8]

def bind(rows,words):
    root={}
    states=[]
    for row,word in zip(rows,words,strict=True):
        s=list(range(83))
        for c,h in zip(row[:len(word)],word,strict=True):
            if root.setdefault(c,s[h])!=s[h]:
                return None
            s=step(s,h)
        states.append(s)
    if len(root)!=len(set(root.values())):
        return None
    return root,states

def match_domains(domains,blocked):
    assignment={}
    def augment(c,used):
        for p in domains[c]:
            if p in blocked or p in used:
                continue
            used.add(p)
            if p not in assignment or augment(assignment[p],used):
                assignment[p]=c
                return True
        return False
    for c in sorted(domains,key=lambda c:len(domains[c])):
        if not augment(c,set()):
            return None
    return {c:p for p,c in assignment.items()}

def opening_domains(root,extra):
    assert all(c in root for r in extra for c in r[1:]) and len({r[0] for r in extra})==len(extra)
    domains={}
    for row in extra:
        c=row[0]
        choices=[root[c]] if c in root else set(range(41))-set(root.values())
        valid=[]
        for h in sorted(choices):
            if h>=41:
                continue
            s=step(list(range(83)),h)
            for y in row[1:]:
                v=s.index(root[y])
                if v>=41:
                    break
                s=step(s,v)
            else:
                valid.append(h)
        if not valid:
            return None
        if c not in root:
            domains[c]=valid
    return domains

def collect(rows,words):
    counts={}
    examples={}
    for a,b in itertools.permutations(range(41),2):
        ans=bind(rows[:2],[[a]+words[0][1:37],[b]+words[1][1:37]])
        if ans is None:
            continue
        root,states=ans
        dom=opening_domains(root,rows[2:])
        if dom is None or match_domains(dom,set()) is None:
            continue
        def visit(t,slots,placed,mask):
            if t==50:
                completed=match_domains(dom,set(placed.values())-set(root.values()))
                if completed is None:
                    return
                counts[mask]=counts.get(mask,0)+1
                if mask not in examples:
                    mapping=placed|completed
                    key=[None]*83
                    for c,p in mapping.items():
                        key[p]=c
                    unused=iter(sorted(set(range(83))-mapping.keys()))
                    examples[mask]=[next(unused) if x is None else x for x in key]
                return
            c=rows[0][t]
            assert c==rows[1][t] and c not in dom
            places=[placed[c]] if c in placed else sorted(set(range(83))-set(placed.values()))
            for p in places:
                hs=[s.index(p) for s in slots]
                if max(hs)<41:
                    visit(t+1,[step(s,h) for s,h in zip(slots,hs)],placed|{c:p}, mask | ((hs[0]!=hs[1])<<(t-37)))
        visit(37,states,root,0)
    return counts,examples

def replay(key,row):
    # Inverse position arithmetic, independent from origin-array propagation.
    pos={c:p for p,c in enumerate(key)}
    out=[]
    for c in row:
        h=pos[c]
        if h>=41:
            break
        out.append(h)
        j=(h+33)%83
        pos={v:((h if p==j else j if p==h else p)+8)%83 for v,p in pos.items()}
    return out

def main():
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
    rows=[r[:50 if i<2 else 6] for i,r in enumerate(raw.values())]
    prior=ROOT/'experiments/naugam_ordinary_reunion/actual.json'
    old=json.loads(prior.read_text())['inputs']
    # Only the E1 input word at raw [1,29) is needed for this contradiction.
    cert=[]
    for h in range(41):
        s=list(range(83))
        loc={}
        for t,g in enumerate([h]+old[0][1:29]):
            if t in (25,28):
                loc[rows[0][t]]=s[g]
            s=step(s,g)
        assert sorted(loc)==[63,80] and sorted(loc.values())==[8,41]
        cert.append(loc)
    counts,_=collect(rows,old)
    assert not counts
    record=dict(old_certificate=cert,old_counts=counts)
    control=json.loads((HERE/'control.json').read_text())
    assert all(replay(control['key'],r)==w for r,w in zip(control['targets'],control['words'],strict=True))
    target=json.loads((HERE/'actual.json').read_text())
    if 'key' in target:
        assert target['targets']==rows
        assert all(replay(target['key'],r)==w for r,w in zip(rows,target['words'],strict=True))
        counts,examples=collect(rows,target['words'])
        assert 0 in counts
        for mask,k in examples.items():
            w=[replay(k,r) for r in rows]
            assert sorted(k)==list(range(83)) and list(map(len,w))==list(map(len,rows))
            assert sum((w[0][t]!=w[1][t])<<(t-37) for t in range(37,50))==mask
        record.update(counts=counts,examples=examples,extension={m:[len(replay(k,r)) for r in raw.values()] for m,k in examples.items()})
    record['hashes']={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [prior,ROOT/'data/corpus.json',HERE/'run.py',HERE/'control.json',HERE/'actual.json',Path(__file__)]}
    (HERE/'audit.json').write_text(json.dumps(record,indent=2))
    print(target['status'],record.get('counts'))
if __name__=='__main__':
    main()
