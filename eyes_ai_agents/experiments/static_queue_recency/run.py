import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]


def object_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def equations(rows,windows,offset):
    parent=list(range(83));pairs=[]
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in windows:
        for i in range(1,n):
            ca=(a,s+i-offset);cb=(b,t+i-offset)
            x,y=rows[ca[0]][ca[1]],rows[cb[0]][cb[1]]
            parent[root(x)]=root(y);pairs.append((ca,cb))
    groups={}
    for x in range(83):
        groups.setdefault(root(x),[]).append(x)
    components=sorted(groups.values(),key=lambda g:(-len(g),g))
    core=set(components[0]);outside=components[1:]
    between=[]
    for row in rows:
        last={};records=[]
        for i,x in enumerate(row):
            records.append(None if x not in last else set(row[last[x]+1:i]))
            last[x]=i
        between.append(records)
    out=[]
    for ca,cb in pairs:
        a,i=ca;b,j=cb
        if rows[a][i] not in core or rows[b][j] not in core:
            continue
        A,B=between[a][i],between[b][j]
        if A is None or B is None:
            continue
        delta=len(A&core)-len(B&core)
        coeff=[len(A&set(g))-len(B&set(g)) for g in outside]
        out.append(dict(cells=[list(ca),list(cb)],constant=delta,coefficients=coeff))
    return components,out


def enumerate_memberships(components,eqs):
    bits=len(components)-1
    if bits>18:
        return dict(status='UNKNOWN_CAP',bits=bits)
    rejected=[];survivors=[]
    for mask in range(1<<bits):
        bad=next((j for j,e in enumerate(eqs)
                  if e['constant']+sum(c for k,c in enumerate(e['coefficients']) if mask>>k&1)!=0),None)
        if bad is None:
            survivors.append(mask);rejected.append(-1)
        else:
            rejected.append(bad)
    return dict(status='ALL_REJECTED' if not survivors else 'NECESSARY_SURVIVORS',
                bits=bits,rejections=rejected,survivors=survivors)


def plant(seed,lengths):
    rng=random.Random(seed);count=2+seed%2
    labels=rng.sample(range(83),83)
    banks=[sorted(labels[j::count]) for j in range(count)]
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):(rng.randrange(count),rng.randrange(min(map(len,banks)))) for x in positions}
    rows=[];decks=[];inputs=[]
    for p,n in enumerate(lengths):
        lists=[rng.sample(bank,len(bank)) for bank in banks];decks.append([x[:] for x in lists])
        row=[];ops=[]
        for i in range(n):
            b,r=codes[root((p,i))];x=lists[b].pop(r);lists[b].insert(0,x)
            row.append(x);ops.append([b,r])
        rows.append(row);inputs.append(ops)
    components,eqs=equations(rows,WINDOWS,0)
    core=set(components[0]);bank=next(set(b) for b in banks if core<=set(b))
    true_bits=[]
    for g in components[1:]:
        assert set(g)<=bank or not(set(g)&bank)
        true_bits.append(int(set(g)<=bank))
    assert all(e['constant']+sum(a*b for a,b in zip(e['coefficients'],true_bits))==0 for e in eqs)
    result=enumerate_memberships(components,eqs)
    if result['status']!='UNKNOWN_CAP':
        mask=sum(b<<i for i,b in enumerate(true_bits))
        assert mask in result['survivors']
    return dict(seed=seed,source_sha256=object_hash(rows),input_slots_sha256=object_hash(inputs),
                key_sha256=object_hash(dict(banks=banks,decks=decks)),status=result['status'],
                bits=len(components)-1,true_partition_retained=True)


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES]
    controls=[plant(629000+i,list(map(len,raw))) for i in range(8)]
    results=[]
    for offset in (0,1,2):
        rows=[row[offset:] for row in raw]
        for count in (3,4):
            components,eqs=equations(rows,WINDOWS[:count],offset)
            result=enumerate_memberships(components,eqs)
            results.append(dict(payload_raw_offset=offset,window_count=count,
                                components=components,equations=eqs,result=result))
            print(offset,count,len(components[0]),len(eqs),result['status'],
                  len(result.get('survivors',[])),flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; explicit payload offset',
             full_corpus_symbols=1036,windows=WINDOWS,controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
