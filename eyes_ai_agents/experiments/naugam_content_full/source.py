import itertools,json,random
from encode import HERE,ROOT,digest
from bare_core import graph
from bare_oracle import encrypt
A=[19,7,8,18,30,8,18,30,19,7,4,30];B=[19,7,4,30];PARAM=[83,49,72,38]
def assignments(rows):
    return [[i,t,h]for i,row in enumerate(rows)for t,h in enumerate(A if i<3 else B,1)]
def common(a,b):
    return next((t for t,(x,y)in enumerate(zip(a[1:],b[1:]))if x!=y),min(len(a),len(b))-1)
def construct():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    prior=json.loads((ROOT/'experiments/naugam_content_prefix/result.json').read_bytes())
    w=next(v for v in prior['accepted']['actual']if v['profile']==5);assert(w['D'],w['S'])==(49,72)
    key=[None]*83
    for q,c in w['bindings']:key[q]=c
    for q,row in zip(w['nonce_heads'],actual):assert key[q]in(None,row[0]);key[q]=row[0]
    rng=random.Random(905000);remaining=sorted(set(range(83))-{c for c in key if c is not None});assert len(remaining)==62
    rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(key)if c is None],remaining):key[q]=c
    extents=[25,25,25,6,10,6,21,21,21];prefixes=[row[1:1+extent]for row,extent in zip(actual,extents)]
    children,edges,paths=graph(prefixes);members={e:[]for e in range(len(edges))};known={}
    for i,path in enumerate(paths):
        for e in path:members[e].append(i)
    for i,t,h in assignments(actual):
        e=paths[i][t-1]
        if e in known:assert known[e]==h
        known[e]=h
    boards=[None]*len(children);boards[0]=key[-72:]+key[:-72];heads={};records=[]
    edge_by_child={child:e for e,(_,_,child)in enumerate(edges)}
    for parent,kids in enumerate(children):
        sibling=[edge_by_child[child]for child in kids.values()];sibling.sort(key=lambda e:(e not in known,e));used=set()
        for e in sibling:
            _,code,child=edges[e];forbidden={key[q]for i in members[e]for q in [w['nonce_heads'][i],(w['nonce_heads'][i]+49)%83]}
            choices=[h for h in range(38)if h not in used and boards[parent][h]not in forbidden]
            assert choices
            if e in known:h=known[e];assert h in choices and boards[parent][h]==code
            else:h=rng.choice(choices)
            heads[e]=h;used.add(h);deck=boards[parent][:];j=(h+49)%83;deck[h],deck[j]=deck[j],deck[h];boards[child]=deck[-72:]+deck[:-72]
            records.append(dict(edge=e,parent=parent,child=child,members=members[e],forced=e in known,head=h,choices_sha256=digest(choices)))
    words=[]
    for i,(row,path)in enumerate(zip(actual,paths)):
        word=[w['nonce_heads'][i]]+[heads[e]for e in path]
        word+=[rng.randrange(38)for _ in range(len(row)-len(word))];words.append(word)
    rows=encrypt(words,key,PARAM)
    assert all(out[:1+len(A if i<3 else B)]==real[:1+len(A if i<3 else B)]for i,(out,real)in enumerate(zip(rows,actual)))
    assert [common(rows[i],rows[j])for i,j in itertools.combinations(range(9),2)]==[common(actual[i],actual[j])for i,j in itertools.combinations(range(9),2)]
    assert len({c for row in rows for c in row[1:]})==83 and len({h for word in words for h in word[1:]})==38
    assert all(a!=b for row in rows for a,b in zip(row[1:],row[2:]))
    return dict(seed=905000,parameter=PARAM,key=key,words=words,rows=rows,nonce_heads=w['nonce_heads'],known_bindings=w['bindings'],
                extents=extents,body_edges=edges,body_paths=paths,head_records=records,key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(rows),actual_known_prefix_cells=69)
