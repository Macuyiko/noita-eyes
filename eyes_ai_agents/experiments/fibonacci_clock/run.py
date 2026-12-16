import collections,gzip,hashlib,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def clock(a,b,length,n):
    out=[]
    for _ in range(length):out.append(a);a,b=b,(a+b)%n
    return out
def cycles(n):
    unseen=set(itertools.product(range(n),repeat=2));out=[]
    while unseen:
        a,b=min(unseen);start=(a,b);cycle=[]
        while (a,b) not in cycle:cycle.append((a,b));unseen.remove((a,b));a,b=b,(a+b)%n
        assert (a,b)==start;out.append(cycle)
    return {'histogram':dict(collections.Counter(map(len,out))),'state_count':sum(map(len,out)),'cycles_sha256':digest(out)}
def prepared(data,n,K):
    order=[]
    for row in data:
        occ={c:[] for c in set(row)}
        for t,c in enumerate(row):occ[c].append(t)
        order.append(sorted(occ.items(),key=lambda item:(-len(item[1]),item[0])))
    masks=[sum(1<<((p+k)%n) for p in range(K)) for k in range(n)]
    return order,masks,max(map(len,data),default=0)
def matching(D,n):
    owner={};chosen={}
    def push(c,seen):
        for v in range(n):
            if not (D[c]>>v)&1 or v in seen:continue
            seen.add(v)
            if v not in owner or push(owner[v],seen):owner[v]=c;chosen[c]=v;return True
        return False
    for c in sorted(D,key=lambda c:(D[c].bit_count(),c)):
        if not push(c,set()):
            U={c};todo=[c];V=set()
            while todo:
                label=todo.pop()
                for v in range(n):
                    if not (D[label]>>v)&1:continue
                    V.add(v)
                    if v in owner and owner[v] not in U:U.add(owner[v]);todo.append(owner[v])
            assert len(U)>len(V);return {'labels':sorted(U),'slots':sorted(V)},None
    return None,{str(c):v for c,v in sorted(chosen.items())}
def one(pre,a,b,n=83,K=41):
    orders,masks,length=pre;key=clock(a,b,length,n);matches=[]
    for j,order in enumerate(orders):
        D={}
        for c,ts in order:
            mask=(1<<n)-1
            for t in ts:mask&=masks[key[t]]
            if not mask:return {'primer':[a,b],'status':'REJECT_EMPTY','panel':j,'label':c,'times':ts}
            D[c]=mask
        hall,selected=matching(D,n)
        if hall is not None:return {'primer':[a,b],'status':'REJECT_HALL','panel':j,'hall':hall}
        matches.append(selected)
    return {'primer':[a,b],'status':'UNKNOWN_SHARED_KEY','panel_matchings':matches}
def scan(data,n=83,K=41):
    pre=prepared(data,n,K);return [one(pre,a,b,n,K) for a in range(n) for b in range(n)]
def preflight():
    rng=random.Random(141900);cases=[]
    for i in range(32):
        if i<16:
            q=list(range(5));rng.shuffle(q);a,b=rng.randrange(5),rng.randrange(5);key=clock(a,b,6,5);data=[]
            for _ in range(2):
                beta=rng.randrange(5);data.append([q.index((rng.randrange(2)+beta+k)%5) for k in key])
        else:data=[[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        results=[];pre=prepared(data,5,2)
        for a,b in itertools.product(range(5),repeat=2):
            key=clock(a,b,6,5);panel_q=[set(),set()];shared=0
            for q in itertools.permutations(range(5)):
                possible=[]
                for j,row in enumerate(data):
                    good=[beta for beta in range(5) if all((q[c]-beta-key[t])%5<2 for t,c in enumerate(row))];possible.append(good)
                    if good:panel_q[j].add(q)
                shared+=all(possible)
            got=one(pre,a,b,5,2);survives=all(panel_q);assert (got['status']=='UNKNOWN_SHARED_KEY')==survives and (not shared or survives)
            results.append({'result':got,'panel_permutation_counts':list(map(len,panel_q)),'shared_q_count':shared})
        cases.append({'data':data,'results':results})
    # Translation identity for arbitrary constant forcing, all tiny seeds/e.
    forced=0
    for n in (3,5):
        for a,b,e in itertools.product(range(n),repeat=3):
            x=[a,b]
            for t in range(10):x.append((x[-1]+x[-2]+e)%n)
            assert [(v+e)%n for v in x]==clock((a+e)%n,(b+e)%n,len(x),n);forced+=1
    return {'cases':cases,'constant_forcing_checks':forced}
def main():
    start=time.monotonic();pf=preflight();(P/'preflight.json').write_text(json.dumps(pf,indent=2)+'\n');period=cycles(83);print('PREFLIGHT_PASS','periods',period['histogram'],flush=True)
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';corpus=json.loads((ROOT/'data/corpus.json').read_text());raw=[corpus['full'][n] for n in corpus['names']];lengths=list(map(len,raw));sources=[];positives=[]
    for i in range(32):
        rng=random.Random(141001+i);q=list(range(83));rng.shuffle(q);a,b=(0,0) if i==0 else (rng.randrange(83),rng.randrange(83));beta=[rng.randrange(83) for _ in raw];words=[[rng.randrange(41) for _ in range(n)] for n in lengths];key=clock(a,b,max(lengths),83)
        data=[[q.index((p+beta[j]+key[t])%83) for t,p in enumerate(word)] for j,word in enumerate(words)];train=[row[:2*len(row)//3] for row in data];got=one(prepared(train,83,41),a,b)
        assert got['status']=='UNKNOWN_SHARED_KEY'
        source={'seed':141001+i,'q':q,'primer':[a,b],'beta':beta,'words':words,'panels':data,'key_sha256':digest([q,[a,b],beta])};sources.append(source);positives.append({'source_sha256':digest(source),'result':got})
    with gzip.open(P/'sources.json.gz','wt',encoding='utf8') as f:json.dump(sources,f,separators=(',',':'))
    all_results=[];summaries=[]
    for i in range(17):
        rename=list(range(83))
        if i:random.Random(141099+i).shuffle(rename)
        data=[[rename[c] for c in row[:2*len(row)//3]] for row in raw];results=scan(data);counter=dict(collections.Counter(r['status'] for r in results));survivors=[r['primer'] for r in results if r['status']=='UNKNOWN_SHARED_KEY'];summary={'index':i,'rename':rename,'raw_prefix_sha256':digest(data),'counts':counter,'survivors':survivors,'results_sha256':digest(results)}
        summaries.append(summary);all_results.append(results);print('screen',i,counter,flush=True)
    with gzip.open(P/'certificates.json.gz','wt',encoding='utf8') as f:json.dump(all_results,f,separators=(',',':'))
    report={'status':'FINITE_FIBONACCI_CLOCK_SCREEN_COMPLETE','model':{'modulus':83,'window_cap':41,'shared_clock_primer':True,'arbitrary_panel_offsets':True,'arbitrary_shared_output_permutation':True,'ordinary_first':True},'cycle_decomposition':period,'screens':summaries,'positives':positives,'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'preflight_sha256':sha(P/'preflight.json'),'sources_sha256':sha(P/'sources.json.gz'),'certificates_sha256':sha(P/'certificates.json.gz'),'source_lead_cache_sha256':sha(ROOT/'experiments/nullhex_sources/open2.json'),'seconds':time.monotonic()-start,'actual_cells_loaded':1036,'actual_constraint_cells':688,'actual_suffix_used':0,'actual_key':None}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('FINISHED',summaries[0]['counts'],'survivors',len(summaries[0]['survivors']),flush=True)
if __name__=='__main__':main()
