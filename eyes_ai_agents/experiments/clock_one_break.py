"""Single-break sensitivity of the N1852 clock exclusion."""
import hashlib
import itertools
import json
from pathlib import Path
import random
from clock_return_cover import ALL,cover,eye_masks

HERE=Path(__file__).resolve().parent


def domains(rows):
    # Unlike eye_masks this input has no headers.
    masks=[ALL]*84
    forbidden={gap:[k for k in range(2,84) if (gap-1)%k==0 or (gap+1)%k==0]
               for gap in range(1,max(map(len,rows)))}
    for row in rows:
        last={}
        for i,c in enumerate(row):
            for j in last.setdefault(c,[]):
                for k in forbidden[i-j]:
                    masks[k] &= ~(1<<c)
            last[c].append(i)
    return masks


def allowed(masks):
    return {k:x for k,x in enumerate(masks) if k>=2 and x.bit_count()>=k}


def spectrum(m):
    # Enumerate sets by adding a length capable of covering an uncovered label.
    # After all labels are covered, fill the remaining budget with any lengths.
    labels=[[k for k,v in m.items() if v>>c&1] for c in range(83)]
    seen=set()
    def assign(parts):
        checks={0:0}
        for k in parts:
            nxt=checks.copy()
            for vs,total in checks.items():
                sup=vs|m[k]
                if sup.bit_count()<total+k:return False
                nxt[sup]=max(nxt.get(sup,0),total+k)
            checks=nxt
        return True
    def fill(parts,left,lo):
        if not left:return sorted(parts)
        for k in m:
            if lo<=k<=left and assign(parts+(k,)):
                ans=fill(parts+(k,),left-k,k)
                if ans:return ans
    def choose(parts,vs,left):
        key=tuple(sorted(parts))
        if key in seen:return
        seen.add(key)
        if vs==ALL:return fill(parts,left,2)
        choices=min(([k for k in labels[c] if k<=left] for c in range(83) if not vs>>c&1),key=len)
        for k in choices:
            if assign(parts+(k,)):
                ans=choose(parts+(k,),vs|m[k],left-k)
                if ans:return ans
    return choose((),0,83)


def refined(segments,masks):
    gaps={}
    for row in segments:
        for i,a in enumerate(row):
            for j in range(i+1,len(row)):
                b=row[j]
                gaps.setdefault((a,b),set()).add(j-i)
                gaps.setdefault((b,a),set()).add(i-j)
    masks=masks.copy()
    screened=set()
    while True:
        types=spectrum(masks)
        if not types:return None
        pending=set(types)-screened
        if not pending:return types
        for k in sorted(pending):
            screened.add(k)
            eligible=[c for c in range(83) if masks[k]>>c&1]
            slots=range(1,k)
            options={}
            for a in eligible:
                options[a]=[set() for _ in range(k)]
                for b in eligible:
                    if b==a:continue
                    blocked={(t+sign)%k for t in gaps.get((a,b),()) for sign in (-1,1)}
                    for j in slots:
                        if j not in blocked:options[a][j].add(b)
            live=set(eligible)
            while len(live)>=k:
                keep=set()
                for a in live:
                    choices=[group&live for group in options[a][1:]]
                    owner={}
                    def place(j,seen):
                        for b in choices[j]-seen:
                            if b in seen:continue
                            seen.add(b)
                            if b not in owner or place(owner[b],seen):
                                owner[b]=j
                                return True
                        return False
                    if all(place(j,set()) for j in sorted(range(k-1),key=lambda j:len(choices[j]))):
                        keep.add(a)
                if keep==live:break
                live=keep
            if len(live)<k:del masks[k]
            else:masks[k]=sum(1<<c for c in live)


def scan(data):
    raw={n:row[1:] for n,row in data.items()}
    survivors=[]
    refined_pass=[]
    loose=0
    count=0
    for name,row in raw.items():
        fixed=domains([v for n,v in raw.items() if n!=name])
        for cut in range(1,len(row)):
            var=domains([row[:cut],row[cut:]])
            m=allowed([a&b for a,b in zip(fixed,var)])
            if cut in (1,len(row)//2,len(row)-1):
                segments=[v for n,v in raw.items() if n!=name]+[row[:cut],row[cut:]]
                assert m==eye_masks([[None,*x] for x in segments])
            count+=1
            if cover(m,83) is None:continue
            loose+=1
            witness=spectrum(m)
            if witness:
                survivors.append([name,cut+1,witness])
                segments=[v for n,v in raw.items() if n!=name]+[row[:cut],row[cut:]]
                fit=refined(segments,m)
                if fit:refined_pass.append([name,cut+1,fit])
    return dict(boundaries=count,cover_pass=loose,capacity_pass=survivors,refined_pass=refined_pass)


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=obj['full']
    result=scan(data)
    rng=random.Random(1853)
    order=rng.sample(range(83),83)
    cycles=[order[:31],order[31:]]
    options=[(cycle,i) for cycle in cycles for i in range(0,len(cycle)-1,2)]
    ct={}
    pieces=[]
    for name,row in data.items():
        phase=rng.randrange(83)
        out=[]
        for t in range(len(row)):
            if name=='E2' and t==55:phase+=11
            cycle,i=rng.choice(options)
            out.append(cycle[(i+phase+t)%len(cycle)])
        ct[name]=out
        pieces.extend([out[1:55],out[55:]] if name=='E2' else [out[1:]])
    m=allowed(domains(pieces))
    assert refined(pieces,m) and spectrum(m) and all(all(m[len(cycle)]>>c&1 for c in cycle) for cycle in cycles)
    return dict(target=result,plant={'cut':['E2',55],'key_sha256':hashlib.sha256(bytes(order)).hexdigest()},
                seed=1853,coords='raw0 cut is first cell of second segment; headers excluded',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'clock_return_cover.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
