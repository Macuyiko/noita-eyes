import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def token_edges(rows):
    result=[]
    for row in rows:
        location={c:c+1 for c in range(83)};blank=0;edges=[]
        for c in row:
            destination=location[c];edges.append((blank,destination))
            location[c]=blank;blank=destination
        result.append(edges)
    return result


def matrix(rows,offset,count):
    edges=token_edges(rows);out=[[1]+[0]*83];coordinates=[dict(kind='blank_origin')]
    for a,s,b,t,n in WINDOWS[:count]:
        for i in range(1,n):
            left=(a,s+i-offset);right=(b,t+i-offset)
            x,y=edges[left[0]][left[1]];u,v=edges[right[0]][right[1]]
            row=[0]*84
            row[y]+=1;row[x]-=1;row[v]-=1;row[u]+=1
            out.append(row);coordinates.append(dict(kind='equal_input',cells=[list(left),list(right)]))
    return out,coordinates


def field_analysis(rows,p):
    basis={}
    for index,row in enumerate(rows):
        v=[x%p for x in row];weights={index:1}
        for pivot,(old,combination) in sorted(basis.items()):
            scale=v[pivot]
            if not scale:
                continue
            v=[(a-scale*b)%p for a,b in zip(v,old)]
            for j,c in combination.items():
                weights[j]=(weights.get(j,0)-scale*c)%p
                if not weights[j]:
                    del weights[j]
        pivot=next((j for j,x in enumerate(v) if x),None)
        if pivot is not None:
            inverse=pow(v[pivot],-1,p)
            basis[pivot]=([(x*inverse)%p for x in v],{j:c*inverse%p for j,c in weights.items()})
    free=[j for j in range(84) if j not in basis]
    # Reduce every coordinate vector into the free-column quotient. Equal
    # remainders mean coordinate equality in every homogeneous solution.
    reduced=[];witness=[]
    for i in range(84):
        v=[int(j==i) for j in range(84)];weights={}
        for pivot,(old,combination) in sorted(basis.items()):
            scale=v[pivot]
            if not scale:
                continue
            v=[(a-scale*b)%p for a,b in zip(v,old)]
            for j,c in combination.items():
                weights[j]=(weights.get(j,0)+scale*c)%p
                if not weights[j]:
                    del weights[j]
        reduced.append(tuple(v));witness.append(weights)
    groups={}
    for i,v in enumerate(reduced):
        groups.setdefault(v,[]).append(i)
    classes=sorted(groups.values(),key=lambda g:(-len(g),g))
    oversized=next((g for g in classes if len(g)>84//p),None)
    certificates=[]
    if oversized:
        anchor=oversized[0]
        for i in oversized[1:]:
            weights={j:(witness[i].get(j,0)-witness[anchor].get(j,0))%p
                     for j in witness[i].keys()|witness[anchor].keys()}
            weights={j:c for j,c in weights.items() if c}
            check=[sum(c*rows[j][k] for j,c in weights.items())%p for k in range(84)]
            assert check==[(int(k==i)-int(k==anchor))%p for k in range(84)]
            certificates.append(dict(token=i,anchor=anchor,weights=weights))
    return dict(prime=p,rank=len(basis),nullity=len(free),classes=classes,
                status='RESIDUE_CAPACITY_CONTRADICTION' if oversized else 'UNRESOLVED',
                oversized=oversized,capacity=84//p,certificates=certificates)


def add(a,b,kind):
    if kind=='cyclic':
        return (a+b)%84
    return ((a%42+b%42)%42)+42*((a//42+b//42)%2)


def projection(x,p,kind):
    return x%p if kind=='cyclic' else (x%42)%p


def plant(seed,kind,lengths):
    rng=random.Random(seed);tiles=rng.sample(range(83),83);initial=[-1]+tiles
    offsets=rng.sample(range(1,84),37)
    positions=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.choice(offsets) for x in positions};rows=[];inputs=[]
    for p,n in enumerate(lengths):
        board=initial[:];blank=0;row=[];ops=[]
        for t in range(n):
            d=codes[root((p,t))];v=add(blank,d,kind);c=board[v]
            assert c!=-1
            row.append(c);ops.append(d);board[blank],board[v]=board[v],board[blank];blank=v
        rows.append(row);inputs.append(ops)
    q=[0]+[initial.index(c) for c in range(83)]
    M,coords=matrix(rows,0,4);fields=[]
    for p in (2,3,7):
        vector=[projection(x,p,kind) for x in q]
        assert all(sum(a*b for a,b in zip(row,vector))%p==0 for row in M)
        result=field_analysis(M,p)
        assert result['status']=='UNRESOLVED'
        assert all(len(g)<=84//p and len({vector[i] for i in g})==1 for g in result['classes'])
        fields.append(dict(prime=p,rank=result['rank'],largest_class=len(result['classes'][0])))
    return dict(seed=seed,group=kind,source_sha256=objhash(rows),input_sha256=objhash(inputs),
                key_sha256=objhash(initial),fields=fields,status='PASS')


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES]
    controls=[plant(632000+i,'cyclic' if i<4 else 'product',list(map(len,raw))) for i in range(8)]
    results=[]
    for h in (0,1,2):
        for count in (3,4):
            M,coordinates=matrix([row[h:] for row in raw],h,count)
            fields=[field_analysis(M,p) for p in (2,3,7)]
            results.append(dict(payload_raw_offset=h,window_count=count,matrix=M,coordinates=coordinates,fields=fields))
            print(h,count,[(f['prime'],f['rank'],len(f['classes'][0]),f['status']) for f in fields],flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; named payload offset',
             full_corpus_symbols=1036,windows=WINDOWS,controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
