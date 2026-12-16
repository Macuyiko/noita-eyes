"""Two periodic marker columns can have arbitrary distinct offsets in each panel."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from block_marker_transfer import options

HERE=Path(__file__).resolve().parent


def solve(data,period,cap=300000,gap=None,between=False,visit=None):
    dom=[]
    for row in data:
        pairs=[]
        for a,b in combinations(options(row,period),2):
            if gap is not None and min(b[0]-a[0],period-b[0]+a[0])!=gap:continue
            if all(a[1].get(x,y)==y and a[2].get(y,x)==x for x,y in b[1].items()):
                forward=a[1]|b[1]
                if between:
                    slots=sorted(t for off in (a[0],b[0]) for t in range(1+off,len(row),period))
                    edges=[(83*(v-u)+row[u],83*(v-u)+row[v]) for u,v in zip(slots,slots[1:])]
                    f=dict(edges)
                    back=dict((y,x) for x,y in edges)
                    if any(f[x]!=y or back[y]!=x for x,y in edges):continue
                    forward=forward|f
                pairs.append(((a[0],b[0]),forward))
        dom.append(pairs)
    sizes=[len(v) for v in dom]
    full=[(1<<n)-1 for n in sizes]
    indices=[]
    for vals in dom:
        src,dst,arc={},{},{}
        for j,(_,fw) in enumerate(vals):
            bit=1<<j
            for x,y in fw.items():
                src[x]=src.get(x,0)|bit
                dst[y]=dst.get(y,0)|bit
                arc[x,y]=arc.get((x,y),0)|bit
        indices.append((src,dst,arc))
    allowed={}
    def neighbors(p,j,q):
        key=(p,j,q)
        if key not in allowed:
            src,dst,arc=indices[q]
            bad=0
            for x,y in dom[p][j][1].items():
                bad |= (src.get(x,0)|dst.get(y,0)) & ~arc.get((x,y),0)
            allowed[key]=full[q]&~bad
        return allowed[key]
    visits=0
    capped=False
    def dfs(rest,picks):
        nonlocal visits,capped
        if not rest:
            if visit is not None:
                visit(picks)
                return
            return picks
        if visits>=cap:
            capped=True
            return
        visits+=1
        p=min(rest,key=lambda q:rest[q].bit_count())
        mask=rest[p]
        while mask:
            bit=mask&-mask
            mask-=bit
            j=bit.bit_length()-1
            nxt={q:v&neighbors(p,j,q) for q,v in rest.items() if q!=p}
            if all(nxt.values()):
                witness=dfs(nxt,picks|{p:dom[p][j][0]})
                if witness is not None:return witness
                if capped:return
    solution=dfs(dict(enumerate(full)),{})
    if solution is not None:
        fw,bw={},{}
        for p,(i,j) in solution.items():
            for o in (i,j):
                seq=data[p][1+o::period]
                for x,y in zip(seq,seq[1:]):
                    assert fw.setdefault(x,y)==y and bw.setdefault(y,x)==x
        if between:
            by_gap={}
            inverse={}
            for p,(i,j) in solution.items():
                slots=sorted(t for off in (i,j) for t in range(1+off,len(data[p]),period))
                for u,v in zip(slots,slots[1:]):
                    a,b=data[p][u],data[p][v]
                    assert by_gap.setdefault((v-u,a),b)==b
                    assert inverse.setdefault((v-u,b),a)==a
    return dict(status='pass' if solution else 'cap' if capped else 'enumerated' if visit is not None else 'NO',nodes=visits,options=sizes,offsets=solution)


def main(return_control=False):
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=list(obj['full'].values())
    rng=random.Random(1855)
    plant=[]
    for m in (13,24,32):
        key=rng.sample(range(83),83)
        rows=[]
        expected=[]
        for row in data:
            offs=sorted(rng.sample(range(m),2))
            expected.append(offs)
            u=rng.randrange(83)
            ct=[]
            for t in range(len(row)-1):
                special=t%m in offs
                h=0 if special else rng.choice([82,*range(3,80,3)])
                ct.append(key[(h+u)%83])
                u+=2 if special else 1
            rows.append([row[0],*ct])
        trial=solve(rows,m)
        assert trial['status']=='pass'
        plant.append(dict(period=m,recovered=sum(list(trial['offsets'][i])==x for i,x in enumerate(expected)),
                          key_sha256=sha256(bytes(key)).hexdigest()))
    control=[]
    for row in data:
        mapping=rng.sample(range(83),83)
        control.append([mapping[c] for c in row])
    if return_control:return control
    common={}
    for tag,sample in [('target',data),('control',control)]:
        common[tag]={m:{gap:solve(sample,m,gap=gap) for gap in range(1,m//2+1)} for m in range(25,33)}
    strong={}
    for tag,sample in [('target',data),('control',control)]:
        strong[tag]={m:{gap:solve(sample,m,gap=gap,between=True) for gap,r in cells.items() if r['status']=='pass'}
                     for m,cells in common[tag].items()}
    # Paired lengths 7 and 22; dispersed independent starting phases, fixed
    # special head with a physical +2 advance. Validate the strengthened search.
    m=29
    key=rng.sample(range(83),83)
    fixture=[]
    offs=[]
    for row in data:
        start=rng.randrange(m)
        pair=sorted([start,(start+7)%m])
        offs.append(pair)
        phase=rng.randrange(83)
        ct=[row[0]]
        for t in range(len(row)-1):
            special=t%m in pair
            h=0 if special else rng.choice([82,*range(3,80,3)])
            ct.append(key[(h+phase)%83])
            phase+=2 if special else 1
        fixture.append(ct)
    actual=solve(fixture,m,gap=7,between=True)
    assert actual['status']=='pass'
    calibration=dict(recovered=sum(list(actual['offsets'][i])==x for i,x in enumerate(offs)),
                     initial_deck_sha256=sha256(bytes(key)).hexdigest())
    return dict(strong=strong,strong_plant=calibration,common_gap=common,target={m:solve(data,m) for m in range(17,33)},
                control={m:solve(control,m) for m in range(17,33)},plant=plant,coords=obj['coordinates'],
                seed=1855,control_sha256=sha256(bytes(c for row in control for c in row)).hexdigest(),
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'block_marker_transfer.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
