"""Independent physical slots, explicit projected blocks and certificates."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def physical_decode(raw,frame,u=None,C=None):
    if C is None:
        order=random.Random(177777).sample(list(range(83)),83)
        if frame!='v':
            top=raw[1] if frame=='s' else u;order.remove(top);order.insert(0,top)
        C=order
    C=list(C);D=C[:];offset=2 if frame=='s' else 1
    if frame=='v':pivot=C.index(raw[0]);inactive=raw[0]
    else:
        pivot=0;inactive=C[0]
        if frame=='iv':assert inactive==u;r=D.index(raw[0]);D[0],D[r]=D[r],D[0]
        else:assert inactive==raw[1]
    result=[]
    for c in raw[offset:]:
        r=D.index(c);assert r!=pivot;result.append(C[r]);N=D[:];N[pivot]=D[r];N[r]=D[pivot];D=N
    return result,inactive,offset
def pair_proof(rows,pivots,offsets,a,b,bag):
    for m,(row,pivot,offset) in enumerate(zip(rows,pivots,offsets)):
        if pivot in (a,b):continue
        projected=[(c,t+offset) for t,c in enumerate(row) if c in (a,b)]
        if not bag:
            for x,y in zip(projected,projected[1:]):
                if x[0]==y[0]:return [m,x[1],y[1]]
        else:
            bad=[]
            for phase in (0,1):
                repeat=next(([projected[t][1],projected[t+1][1]] for t in range(phase,len(projected)-1,2) if projected[t][0]==projected[t+1][0]),None);bad.append(repeat)
            if all(x is not None for x in bad):return [m]+bad[0]+bad[1]
    return None
def graph(rows,pivots,offsets,bag):
    G={a:set() for a in sorted({c for row in rows for c in row})}
    for a,b in itertools.combinations(G,2):
        if pair_proof(rows,pivots,offsets,a,b,bag) is not None:G[a].add(b);G[b].add(a)
    return G
def greedy(G):
    best=[];starts=0
    for root in sorted(G):
        starts+=1;chosen=[root];remaining=set(G[root])
        while remaining:
            pick=sorted(remaining,key=lambda x:(-sum(y in G[x] for y in remaining),x))[0];chosen.append(pick);remaining={x for x in remaining if x in G[pick]}
            if len(chosen)>=31:break
        if len(chosen)>len(best):best=chosen
        if len(best)>=31:break
    return best,starts
def packed(G):return [[a,sorted(G[a])] for a in sorted(G)]
def arrays(raw,frame,u):
    trip=[]
    for row in raw:
        whole=physical_decode(row,frame,u);prefix=physical_decode(row[:2*len(row)//3],frame,u);assert prefix[0]==whole[0][:2*len(row)//3-whole[2]];trip.append(prefix)
    return [x[0] for x in trip],[x[1] for x in trip],[x[2] for x in trip]
def validate(c,rows,pivots,offsets,G):
    assert c['graph_sha256']==digest(packed(G)) and c['nodes']==len(G);clique,starts=greedy(G);assert c['clique']==clique and c['starts']==starts and starts<=83 and c['status']==('NO_LE_30_POOLS' if len(clique)>=31 else 'UNKNOWN') and len(set(clique))==len(clique)
    expected=[[a,b]+pair_proof(rows,pivots,offsets,a,b,c['bag']) for a,b in itertools.combinations(clique,2)];assert c['certificate']==expected
    return len(expected)
def tiny(report):
    receipt=json.loads((P/'binary_receipt.json').read_text());assert receipt['model_sha256']==sha(P/'model.py') and receipt['producer_sha256']==sha(P/'receipt.py');roll=hashlib.sha256();words=0
    for n in range(11):
        # Explicit arbitrary initial partial bag and independent full 2-bags.
        accepted=set()
        for initial in ((),(0,),(1,)):
            for order in itertools.product(((0,1),(1,0)),repeat=(n+1)//2):accepted.add((initial+tuple(x for block in order for x in block))[:n])
        for word in itertools.product(range(2),repeat=n):
            cyclic=all(word[t]!=word[t+1] for t in range(n-1));bag=word in accepted;out=[pair_proof([word],[None],[0],0,1,x) for x in (False,True)];assert (out[0] is None)==cyclic and (out[1] is None)==bag;roll.update((json.dumps([list(word),out],separators=(',',':'))+'\n').encode());words+=1
    assert words==receipt['words']==report['preflight']['binary_words']==2047 and roll.hexdigest()==receipt['rolling_sha256']
    complete={a:set(range(3))-{a} for a in range(3)};assert len(greedy(complete)[0])==3
    graphs=0
    for n in range(1,6):
        pairs=list(itertools.combinations(range(n),2))
        for bits in range(1<<len(pairs)):
            G={a:set() for a in range(n)}
            for k,(a,b) in enumerate(pairs):
                if bits&(1<<k):G[a].add(b);G[b].add(a)
            cl,starts=greedy(G);assert starts<=n and all(b in G[a] for a,b in itertools.combinations(cl,2));optimum=max(len(s) for k in range(n+1) for s in itertools.combinations(range(n),k) if all(b in G[a] for a,b in itertools.combinations(s,2)));assert len(cl)<=optimum;graphs+=1
    assert graphs==report['preflight']['tiny_graphs']==1099;return words,graphs
def fixture(f,lengths):
    frame=f['frame'];bag=f['bag'];j=f['j'];seed=177300+100*('v','iv','s').index(frame)+20*int(bag)+j;rng=random.Random(seed);C=rng.sample(list(range(83)),83);u=C[0];active=list(range(83)) if frame=='v' else [x for x in range(83) if x!=u];rng.shuffle(active);K=(26,27,29,30)[j%4];pools=[active[2*k:2*k+2] for k in range(K)]
    for t,x in enumerate(active[2*K:]):pools[t%K].append(x)
    assert (seed,C,u,K,pools)==(f['seed'],f['C'],f['u'],f['K'],f['pools']) and f['key_sha256']==digest([C,pools]);classes=[];cells=0
    for m,n in enumerate(lengths):
        h=rng.randrange(83);pivot=h if frame=='v' else u;available=[[x for x in pool if x!=pivot] for pool in pools];orders=[rng.sample(p,len(p)) for p in available];queues=[p[rng.randrange(len(p)):] for p in orders];indices=[rng.randrange(len(p)) for p in orders];count=n-(2 if frame=='s' else 1);want=[];letters=[]
        for _ in range(count):
            k=rng.randrange(K);letters.append(k)
            if bag:
                if not queues[k]:queues[k]=rng.sample(available[k],len(available[k]))
                want.append(queues[k][0]);queues[k]=queues[k][1:]
            else:want.append(orders[k][indices[k]]);indices[k]=(indices[k]+1)%len(orders[k])
        row=f['raw'][m];assert len(row)==n and row[0]==h and physical_decode(row,frame,u,C)[0]==want==f['carriers'][m];classes.append(letters);cells+=count
    assert f['classes_sha256']==digest(classes);rows,pivots,offsets=arrays(f['raw'],frame,u);G=graph(rows,pivots,offsets,bag);colors={x:k for k,p in enumerate(pools) for x in p};assert f['graph_sha256']==digest(packed(G)) and all(colors[a]!=colors[b] for a in G for b in G[a]);return cells
def coverage(records,rename):
    expect=[]
    for name in ('actual','global'):
        for frame,u in [('v',None)]+[('iv',u if name=='actual' else rename[u]) for u in range(83)]+[('s',None)]:
            for bag in (False,True):expect.append((name,frame,u,bag))
    assert [(c['name'],c['frame'],c['u'],c['bag']) for c in records]==expect
def main():
    report=json.loads((P/'report.json').read_text())
    for n,h in report['hashes'].items():assert sha(ROOT/n)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';actual=json.loads(corpus.read_text())['full'];raw=list(actual.values());lengths=list(map(len,raw));assert report['names']==list(actual) and report['lengths']==lengths and sum(lengths)==1036
    words,graphs=tiny(report);assert len(report['fixtures'])==96;sourcecells=0
    assert [(f['frame'],f['bag'],f['j']) for f in report['fixtures']]==[(frame,bag,j) for frame in ('v','iv','s') for bag in (False,True) for j in range(16)]
    for f in report['fixtures']:sourcecells+=fixture(f,lengths)
    rename=list(range(83));random.Random(177101).shuffle(rename);assert rename==report['rename'];coverage(report['records'],rename);globalraw=[[rename[c] for c in row] for row in raw];stored={};certedges=0;transported=0;first=None;counts={}
    for c in report['records']:
        data=raw if c['name']=='actual' else globalraw;rows,pivots,offsets=arrays(data,c['frame'],c['u']);G=graph(rows,pivots,offsets,c['bag']);certedges+=validate(c,rows,pivots,offsets,G);key=(c['frame'],c['u'],c['bag']);counts[(c['name'],c['bag'],c['status'])]=counts.get((c['name'],c['bag'],c['status']),0)+1
        if c['name']=='actual':stored[key]=(G,c['clique']);first=first or (c,rows,pivots,offsets,G)
        else:
            old_u=rename.index(c['u']) if c['frame']=='iv' else None;old,cl=stored[(c['frame'],old_u,c['bag'])];assert {rename[a]:{rename[b] for b in old[a]} for a in old}==G
            for a,b in itertools.combinations(cl,2):assert pair_proof(rows,pivots,offsets,rename[a],rename[b],c['bag']) is not None;transported+=1
    c,rows,pivots,offsets,G=first;damages=0
    for k in range(3):
        try:
            if k==2:coverage(report['records'][:2]+report['records'][3:],rename)
            else:
                bad=copy.deepcopy(c)
                if k==0:bad['clique'][1]=bad['clique'][0]
                else:bad['certificate'][0][3]=100000
                validate(bad,rows,pivots,offsets,G)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_SWAP_POOL_CAP_AUDIT','binary_words':words,'tiny_graphs':graphs,'known_fixtures':96,'source_body_cells':sourcecells,'records':len(report['records']),'certificate_edges':certedges,'transported_edges':transported,'damage_cases':damages,'counts':[{'name':k[0],'bag':k[1],'status':k[2],'count':v} for k,v in counts.items()],'actual_full_symbols_loaded':1036,'prefix_v_iv':679,'prefix_s':670,'suffix_used_for_graphs':0,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'receipt_sha256':sha(P/'binary_receipt.json'),'scope':'Fixed cyclic <=30 pools scoped certificates only; shuffle UNKNOWN not exclusion or witness. One relabeling invariance control, no statistics/language/key/solution. Postrun actual-witness receipt supplements preflight helper gap.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
