import gzip,hashlib,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def encode(initial,word,K):
    n=len(initial);L=n-K;state=initial.copy();raw=[]
    for p in word:
        raw.append(state[p]);state[p],state[L+p]=state[L+p],state[p];state=state[1:L]+state[:1]+state[L:]
    return raw
def allowed(n,K,t):
    L=n-K
    return {r for r in range(L) if (r-t)%L<K}|{L+p for p in range(K) if any((p-t+j)%L<K for j in range(t))}
def domains(data,n,K):
    first=[];D=[set(range(n)) for _ in range(n)]
    for row in data:
        f={}
        for t,c in enumerate(row):f.setdefault(c,t)
        first.append(f)
        for c,t in f.items():D[c]&=allowed(n,K,t)
    return first,D
def screen(data,n=83,K=26):
    first,D=domains(data,n,K);owner={};match={};failed=None;edges=0
    def push(c,seen):
        nonlocal edges
        for v in sorted(D[c]):
            edges+=1
            if v in seen:continue
            seen.add(v)
            if v not in owner or push(owner[v],seen):owner[v]=c;match[c]=v;return True
        return False
    for c in sorted(range(n),key=lambda c:(len(D[c]),c)):
        if not push(c,set()):failed=c;break
    hall=None
    if failed is not None:
        U={failed};todo=[failed];V=set()
        while todo:
            c=todo.pop()
            for v in D[c]:
                V.add(v)
                if v in owner and owner[v] not in U:U.add(owner[v]);todo.append(owner[v])
        assert len(U)>len(V);hall={'labels':sorted(U),'slots':sorted(V),'deficiency':len(U)-len(V)}
    return {'status':'EXCLUDED_FIRST_HIT_HALL' if hall else 'SURVIVES_NECESSARY_MATCHING','first_occurrences':[{str(k):v for k,v in sorted(f.items())} for f in first],'domains':[sorted(d) for d in D],'hall':hall,'matching':{str(c):v for c,v in sorted(match.items())},'matching_edge_visits':edges,'n':n,'K':K,'raw_sha256':digest(data)}
def preflight():
    words=cells=hits=0;h=hashlib.sha256()
    for n in (4,5):
        for K in (1,2):
            for initial in itertools.permutations(range(n)):
                initial=list(initial);q=[initial.index(c) for c in range(n)]
                for length in range(7):
                    for word in itertools.product(range(K),repeat=length):
                        raw=encode(initial,word,K);first={}
                        for t,c in enumerate(raw):first.setdefault(c,t)
                        for c,t in first.items():assert q[c] in allowed(n,K,t);hits+=1
                        h.update(json.dumps([n,K,initial,list(word),raw],separators=(',',':')).encode()+b'\n');words+=1;cells+=length
    rng=random.Random(140900);records=[]
    for i in range(32):
        if i<16:
            initial=list(range(5));rng.shuffle(initial);data=[encode(initial,[rng.randrange(2) for _ in range(6)],2) for _ in range(2)]
        else:data=[[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        feasible=0
        for initial in itertools.permutations(range(5)):
            valid=True
            for row in data:
                state=list(initial)
                for c in row:
                    p=state.index(c)
                    if p>=2:valid=False;break
                    state[p],state[3+p]=state[3+p],state[p];state=state[1:3]+state[:1]+state[3:]
                if not valid:break
            feasible+=valid
        result=screen(data,5,2);assert not feasible or result['status']=='SURVIVES_NECESSARY_MATCHING';records.append({'data':data,'feasible_full_keys':feasible,'screen':result})
    return {'physical_words':words,'physical_cells':cells,'first_hit_checks':hits,'trace_sha256':h.hexdigest(),'tiny_cases':records}
def main():
    start=time.monotonic();pf=preflight();(P/'preflight.json').write_text(json.dumps(pf,indent=2)+'\n');print('PREFLIGHT_PASS',pf['physical_words'],flush=True)
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';corpus=json.loads((ROOT/'data/corpus.json').read_text());data=[corpus['full'][name] for name in corpus['names']];lengths=list(map(len,data));sources=[];positives=[]
    for i in range(32):
        rng=random.Random(140001+i);initial=list(range(83));rng.shuffle(initial);q=[initial.index(c) for c in range(83)];words=[[rng.randrange(26) for _ in range(n)] for n in lengths];raw=[encode(initial,w,26) for w in words];train=[row[:2*len(row)//3] for row in raw];result=screen(train)
        assert result['status']=='SURVIVES_NECESSARY_MATCHING' and all(q[c] in result['domains'][c] for c in range(83))
        source={'seed':140001+i,'initial':initial,'q':q,'words':words,'panels':raw,'key_sha256':digest(initial)};sources.append(source);positives.append({'source_sha256':digest(source),'screen':result})
    with gzip.open(P/'sources.json.gz','wt',encoding='utf8') as f:json.dump(sources,f,separators=(',',':'))
    train=[row[:2*len(row)//3] for row in data];actual=screen(train);controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(140100+i).shuffle(rename);raw=[[rename[c] for c in row] for row in data];controls.append({'rename':rename,'screen':screen([row[:2*len(row)//3] for row in raw])})
    report={'status':'FIRST_HIT_NECESSARY_TEST_COMPLETE','model':{'n':83,'active':57,'K':26,'left_stride':1,'common_reset':True,'ordinary_first':True},'actual':actual,'positives':positives,'controls':controls,'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'preflight_sha256':sha(P/'preflight.json'),'sources_sha256':sha(P/'sources.json.gz'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'seconds':time.monotonic()-start,'actual_full_cells_loaded':1036,'actual_constraint_cells':688,'actual_suffix_used':0,'actual_fits':0}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(actual['status'],'hall',actual['hall'],'empty_domains',sum(not d for d in actual['domains']),flush=True)
if __name__=='__main__':main()
