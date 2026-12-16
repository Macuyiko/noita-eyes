import hashlib,itertools,json,random
from pathlib import Path
from model import carriers,graph,greedy,packed,witness
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def projected_ok(word,bag):
    if not bag:return all(a!=b for a,b in zip(word,word[1:]))
    return any(all(word[t]!=word[t+1] for t in range(phase,len(word)-1,2)) for phase in (0,1))
def preflight():
    count=0
    for n in range(11):
        generatedC={tuple((i+start)%2 for i in range(n)) for start in range(2)};generatedB=set()
        for phase in (0,1):
            for prefix in (((),) if phase==0 else ((0,),(1,))):
                for blocks in itertools.product(((0,1),(1,0)),repeat=(n+1)//2):
                    s=prefix+sum(blocks,());generatedB.add(s[:n])
        for word in itertools.product(range(2),repeat=n):
            assert projected_ok(word,False)==(word in generatedC) and projected_ok(word,True)==(word in generatedB);count+=1
    graphs=0
    for n in range(1,6):
        pairs=list(itertools.combinations(range(n),2))
        for mask in range(1<<len(pairs)):
            G={a:set() for a in range(n)}
            for j,(a,b) in enumerate(pairs):
                if mask>>j&1:G[a].add(b);G[b].add(a)
            clique,starts=greedy(G);assert all(b in G[a] for a,b in itertools.combinations(clique,2)) and starts<=n
            optimum=max(len(s) for k in range(n+1) for s in itertools.combinations(range(n),k) if all(b in G[a] for a,b in itertools.combinations(s,2)));assert len(clique)<=optimum;graphs+=1
    assert witness([[0,0,0]],[None],[0],0,1,True)==[0,0,1,1,2]
    return {'binary_words':count,'tiny_graphs':graphs}
def fixture(frame,bag,j,lengths):
    fi=('v','iv','s').index(frame);pi=int(bag);seed=177300+100*fi+20*pi+j;rng=random.Random(seed);C=rng.sample(list(range(83)),83);u=C[0];active=list(range(83)) if frame=='v' else [x for x in range(83) if x!=u];rng.shuffle(active);K=(26,27,29,30)[j%4];pools=[active[2*k:2*k+2] for k in range(K)]
    for t,x in enumerate(active[2*K:]):pools[t%K].append(x)
    assignment={x:k for k,p in enumerate(pools) for x in p};raw=[];known=[];class_rows=[]
    for n in lengths:
        h=rng.randrange(83);pivot=h if frame=='v' else u;available=[[x for x in pool if x!=pivot] for pool in pools];orders=[rng.sample(p,len(p)) for p in available];remaining=[order[rng.randrange(len(order)):] for order in orders];cursor=[rng.randrange(len(order)) for order in orders];D=C[:]
        if frame=='v':p=C.index(h);row=[h];body=n-1
        elif frame=='iv':p=0;r=C.index(h);D[0],D[r]=D[r],D[0];row=[h];body=n-1
        else:p=0;row=[h,u];body=n-2
        labels=[];classes=[]
        for _ in range(body):
            k=rng.randrange(K)
            if bag:
                if not remaining[k]:remaining[k]=rng.sample(available[k],len(available[k]))
                x=remaining[k].pop(0)
            else:x=orders[k][cursor[k]];cursor[k]=(cursor[k]+1)%len(orders[k])
            r=C.index(x);assert r!=p;row.append(D[r]);D[p],D[r]=D[r],D[p];labels.append(x);classes.append(k)
        assert carriers(row,frame,u)[0]==labels;raw.append(row);known.append(labels);class_rows.append(classes)
    return {'frame':frame,'bag':bag,'j':j,'seed':seed,'K':K,'C':C,'u':u,'pools':pools,'raw':raw,'carriers':known,'classes_sha256':digest(class_rows),'key_sha256':digest([C,pools])}
def case(name,raw,frame,u,bag,cert=True):
    trip=[carriers(row[:2*len(row)//3],frame,u) for row in raw];rows=[x[0] for x in trip];pivots=[x[1] for x in trip];offsets=[x[2] for x in trip];G=graph(rows,pivots,offsets,bag);clique,starts=greedy(G);proof=[]
    if cert:
        for a,b in itertools.combinations(clique,2):proof.append([a,b]+witness(rows,pivots,offsets,a,b,bag))
    return {'name':name,'frame':frame,'u':u,'bag':bag,'graph_sha256':digest(packed(G)),'nodes':len(G),'clique':clique,'starts':starts,'status':'NO_LE_30_POOLS' if len(clique)>=31 else 'UNKNOWN','certificate':proof},G
def main():
    assert not (P/'report.json').exists();pre=preflight();rawmap=json.loads((ROOT/'data/corpus.json').read_text())['full'];raw=list(rawmap.values());lengths=list(map(len,raw));assert sum(lengths)==1036 and {r[1] for r in raw}=={66};fixtures=[]
    for frame in ('v','iv','s'):
        for bag in (False,True):
            for j in range(16):
                f=fixture(frame,bag,j,lengths);c,G=case('positive',f['raw'],frame,f['u'],bag,False);colors={x:k for k,p in enumerate(f['pools']) for x in p};assert all(colors[a]!=colors[b] for a in G for b in G[a]) and c['status']=='UNKNOWN';f['graph_sha256']=c['graph_sha256'];fixtures.append(f)
    rename=list(range(83));random.Random(177101).shuffle(rename);renamed=[[rename[c] for c in row] for row in raw];records=[]
    for scope,rows in (('actual',raw),('global',renamed)):
        branches=[('v',None)]+[('iv',u if scope=='actual' else rename[u]) for u in range(83)]+[('s',None)]
        for frame,u in branches:
            for bag in (False,True):
                c,G=case(scope,rows,frame,u,bag);records.append(c);print(json.dumps({k:v for k,v in c.items() if k not in ('clique','certificate','graph_sha256')}|{'clique_size':len(c['clique'])}),flush=True)
    deps=[ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'model.py',Path(__file__)];out={'preflight':pre,'names':list(rawmap),'lengths':lengths,'fixtures':fixtures,'rename':rename,'records':records,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in deps},'coordinates':'original full[1:cut) for v/iv, full[2:cut) for s; cut=floor(2*n/3); zero-based half-open','scope':'Exact pair-clique lower bounds only; UNKNOWN not exclusion. One global invariance control, not statistical evidence. No plaintext or language.'};(P/'report.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print(json.dumps({'terminal':True,'records':len(records),'fixtures':len(fixtures)}))
if __name__=='__main__':main()
