"""Independent blank-token matrix, physical sources and row-combination proofs."""
import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes())
integer=json.loads((HERE/'integer.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
assert integer['receipt_sha256']==hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest()
assert integer['script_sha256']==hashlib.sha256((HERE/'integer.py').read_bytes()).hexdigest()
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
windows=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
assert len(full)==9 and sum(map(len,full.values()))==1036


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def rebuild(rows,h,count):
    edges=[]
    for row in rows:
        # Literal symbolic board: indices are initial-position tokens.
        contents=[-1]+list(range(83));blank=0;trace=[]
        for c in row:
            destination=contents.index(c);trace.append((blank,destination))
            contents[blank],contents[destination]=contents[destination],contents[blank]
            blank=destination
        edges.append(trace)
    M=[[1]+[0]*83];coords=[dict(kind='blank_origin')]
    for a,s,b,t,n in windows[:count]:
        for i in range(1,n):
            ca=(a,s+i-h);cb=(b,t+i-h)
            edge_a=edges[a][ca[1]];edge_b=edges[b][cb[1]]
            row=[0]*84
            for variable,coefficient in [(edge_a[1],1),(edge_a[0],-1),(edge_b[1],-1),(edge_b[0],1)]:
                row[variable]+=coefficient
            M.append(row);coords.append(dict(kind='equal_input',cells=[list(ca),list(cb)]))
    return M,coords


def classes(M,p):
    a=[[x%p for x in row] for row in M];rank=0;pivots=[]
    for col in range(84):
        pivot=next((i for i in range(rank,len(a)) if a[i][col]),None)
        if pivot is None:
            continue
        a[rank],a[pivot]=a[pivot],a[rank]
        inverse=next(x for x in range(1,p) if x*a[rank][col]%p==1)
        a[rank]=[x*inverse%p for x in a[rank]]
        for i in range(len(a)):
            if i!=rank and a[i][col]:
                scale=a[i][col];a[i]=[(x-scale*y)%p for x,y in zip(a[i],a[rank])]
        pivots.append(col);rank+=1
    free=[i for i in range(84) if i not in pivots]
    basis=[]
    for j in free:
        vector=[0]*84;vector[j]=1
        for i,col in enumerate(pivots):
            vector[col]=-a[i][j]%p
        basis.append(vector)
    signatures={}
    for i in range(84):
        signatures.setdefault(tuple(v[i] for v in basis),[]).append(i)
    return rank,sorted(signatures.values(),key=lambda g:(-len(g),g))


modular_proofs=0
for case,exact in zip(receipt['results'],integer['results']):
    h=case['payload_raw_offset'];count=case['window_count']
    M,coordinates=rebuild([full[p][h:] for p in names],h,count)
    assert M==case['matrix'] and coordinates==case['coordinates']
    for f in case['fields']:
        p=f['prime'];rank,groups=classes(M,p)
        assert rank==f['rank'] and 84-rank==f['nullity'] and groups==f['classes']
        oversized=f['oversized'];assert len(set(oversized))==len(oversized)>84//p
        assert len(f['certificates'])==len(oversized)-1
        for proof in f['certificates']:
            weights={int(j):c for j,c in proof['weights'].items()}
            summed=[sum(c*M[j][k] for j,c in weights.items())%p for k in range(84)]
            assert summed==[(int(k==proof['token'])-int(k==proof['anchor']))%p for k in range(84)]
            assert proof['token'] in oversized and proof['anchor']==oversized[0]
            modular_proofs+=1
    proof=exact['certificate'];assert proof is not None
    assert (exact['payload_raw_offset'],exact['window_count'])==(h,count)
    weights={int(j):c for j,c in proof['weights'].items()}
    summed=[sum(c*M[j][k] for j,c in weights.items()) for k in range(84)]
    assert summed==[int(k==proof['token'])-int(k==proof['other_token']) for k in range(84)]
    assert proof['token']!=proof['other_token']

# Independently realize the two nonabelian examples as actual permutations.
nonabelian=json.loads((HERE/'nonabelian.json').read_bytes())
for name,value in nonabelian['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
assert nonabelian['sylow7_possible_counts']==[d for d in range(1,13) if 12%d==0 and d%7==1]==[1]
assert nonabelian['quotient_sylow3_possible_counts']==[d for d in range(1,5) if 4%d==0 and d%3==1]==[1,4]
assert 12-1-4*2==3
tables={}
for group in nonabelian['groups']:
    kind=group['group'];permutations=[]
    for x in range(84):
        if kind=='dihedral':
            r,e=x%42,x//42
            permutation=tuple((r+((-j)%42 if e else j))%42 for j in range(42))
        else:
            c,v,k=x%7,(x//7)%4,x//28
            automorphisms=[[0,1,2,3],[0,2,3,1],[0,3,1,2]]
            permutation=tuple([(j+c)%7 for j in range(7)]+[7+(v^automorphisms[k][j]) for j in range(4)])
        permutations.append(permutation)
    assert len(set(permutations))==84
    lookup={p:i for i,p in enumerate(permutations)};degree=len(permutations[0])
    table=[[lookup[tuple(permutations[x][permutations[y][i]] for i in range(degree))]
            for y in range(84)] for x in range(84)]
    assert objhash(table)==group['table_sha256']
    assert all(table[0][x]==table[x][0]==x for x in range(84))
    assert all(any(table[x][y]==table[y][x]==0 for y in range(84)) for x in range(84))
    p=2 if kind=='dihedral' else 3
    projection=lambda x: x//42 if kind=='dihedral' else x//28
    assert all(projection(table[x][y])==(projection(x)+projection(y))%p for x in range(84) for y in range(84))
    assert any(table[x][y]!=table[y][x] for x in range(84) for y in range(84))
    assert group['associativity_cases']==84**3 and group['status']=='PASS'
    tables[kind]=table

# Regenerate physical sources via explicit coordinate-to-tile inverse searches,
# independent of the producer's mutable board, and graph equality components.
physical_moves=0
for control in receipt['controls']+nonabelian['controls']:
    rng=random.Random(control['seed']);initial=[-1]+rng.sample(range(83),83)
    offsets=rng.sample(range(1,84),37);kind=control['group']
    positions=[(p,t) for p,name in enumerate(names) for t in range(len(full[name]))]
    graph={x:set() for x in positions}
    for a,s,b,t,n in windows:
        for i in range(1,n):
            x=(a,s+i);y=(b,t+i);graph[x].add(y);graph[y].add(x)
    groups=[];pending=set(positions)
    while pending:
        found={min(pending)};todo=list(found)
        while todo:
            x=todo.pop()
            for y in graph[x]-found:
                found.add(y);todo.append(y)
        groups.append(found);pending-=found
    col={x:i for i,g in enumerate(groups) for x in g};values={}
    for x in positions:
        values[col[x]]=rng.choice(offsets)
    inputs=[[values[col[p,t]] for t in range(len(full[name]))] for p,name in enumerate(names)]
    rows=[]
    for ops in inputs:
        where={c:initial.index(c) for c in range(83)};blank=0;row=[]
        for d in ops:
            if kind=='cyclic':
                destination=(blank+d)%84
            elif kind=='product':
                destination=(blank%42+d%42)%42+42*((blank//42+d//42)%2)
            else:
                destination=tables[kind][blank][d]
            c=next(c for c,v in where.items() if v==destination)
            row.append(c);where[c]=blank;blank=destination;physical_moves+=1
        rows.append(row)
    assert objhash(rows)==control['source_sha256'] and objhash(inputs)==control['input_sha256']
    assert objhash(initial)==control['key_sha256']
    M,_=rebuild(rows,0,4);q=[0]+[initial.index(c) for c in range(83)]
    fields=control['fields'] if 'fields' in control else [control]
    for f in fields:
        p=f['prime']
        if kind=='cyclic':
            vector=[x%p for x in q]
        elif kind=='product':
            vector=[(x%42)%p for x in q]
        else:
            vector=[x//42 if kind=='dihedral' else x//28 for x in q]
        assert all(sum(c*v for c,v in zip(row,vector))%p==0 for row in M)
        rank,groups=classes(M,p)
        assert f['rank']==rank and f['largest_class']==len(groups[0])<=84//p
        assert all(len({vector[i] for i in g})==1 for g in groups)
out=dict(status='PASS',modular_equalities=modular_proofs,integer_collision_certificates=6,
         regenerated_physical_moves=physical_moves,
         nonabelian_groups_independent_permutation_realizations=2,
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 (HERE/'result.json',HERE/'integer.json',HERE/'nonabelian.json',Path(__file__))})
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',modular_proofs,'modular equalities;6 exact integer collisions;',physical_moves,'physical source moves')
