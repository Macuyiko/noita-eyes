"""Graph-component tiny oracle and incremental Boolean propagation profiles."""
import hashlib,itertools,json,random
from collections import deque
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
read=lambda p:json.loads(p.read_text())

def normalize(row,u):
    token=[None if x==u else x for x in range(83)];current=u;out=[]
    for j,c in enumerate(row):
        if j:assert c!=current and token[c] is not None;out.append(token[c])
        token[current],token[c]=token[c],None;current=c
    return out

def graph_closure(p,bits,T):
    m=len(p);graph=[[] for _ in range(m*T)]
    for x,y in enumerate(p):
        if y is not None:
            for t in range(T-1):
                a=(t+1)*m+x;b=t*m+y;graph[a].append(b);graph[b].append(a)
    todo=[i for i in range(m*T) if bits>>i&1];seen=set(todo)
    while todo:
        for j in graph[todo.pop()]:
            if j not in seen:seen.add(j);todo.append(j)
    return [sum(1<<x for x in range(m) if t*m+x in seen) for t in range(T)]

def partials(m):
    # Independent enumeration: full permutations with every domain subset,
    # deduplicated rather than producer domain/image products.
    unique=set()
    for full in itertools.permutations(range(m)):
        for mask in range(1<<m):unique.add(tuple(full[x] if mask>>x&1 else -1 for x in range(m)))
    # Match producer's explicit order for its rolling receipt.
    return sorted(unique,key=lambda p:(sum(x>=0 for x in p),tuple(i for i,x in enumerate(p) if x>=0),tuple(x for x in p if x>=0)))

def tiny_audit(receipt):
    rolling=hashlib.sha256();cases=checks=0
    for m in range(1,5):
        full=list(itertools.permutations(range(m)))
        for pp in partials(m):
            p=[None if y<0 else y for y in pp];complete=[g for g in full if all(y is None or g[x]==y for x,y in enumerate(p))]
            for bits in range(1<<(2*m)):
                forced=graph_closure(p,bits,2);rolling.update(json.dumps([m,p,bits,forced],separators=(',',':')).encode()+b'\n');cases+=1
                for g in complete:
                    closed=graph_closure(g,bits,2);assert all(a&~b==0 for a,b in zip(forced,closed));checks+=1
    assert dict(cases=cases,completion_checks=checks,digest=rolling.hexdigest())==receipt

def propagate(p,pred,masks,rowcounts,T,queue):
    masks=masks[:];rowcounts=rowcounts[:];queue=deque(queue);limit=(1<<T)-1
    def add(y,value):
        extra=value&~masks[y]
        if not extra:return
        masks[y]|=extra;queue.append(y)
        while extra:
            bit=extra&-extra;rowcounts[bit.bit_length()-1]+=1;extra-=bit
    while queue:
        x=queue.popleft()
        if p[x] is not None:add(p[x],masks[x]>>1)
        if pred[x] is not None:add(pred[x],(masks[x]<<1)&limit)
    return masks,rowcounts

def main():
    report=read(P/'report.json');inputs=read(P/'inputs.json')
    for name,d in report['bindings'].items():assert sha(ROOT/name)==d
    tiny_audit(report['tiny']);corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;datasets=[];cells=0
    for i,src in enumerate(inputs['sources']):
        rng=random.Random(200001+i);deck=list(range(83));rng.shuffle(deck);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));assert src['seed']==200001+i and [deck,R,S]==[src['C'],src['R'],src['S']] and digest([deck,R,S])==src['key_sha256'];G=[None]*83
        for j,x in enumerate(deck[1:]):G[x]=deck[R[j]+1]
        assert G==src['G'] and sorted(deck[s+1] for s in S)==src['A'];rows=[]
        for N,expected,selectors in zip(lengths,src['rows'],src['selected']):
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];assert ss==selectors;positions={c:j for j,c in enumerate(deck)}
            def swap(c):
                top=next(x for x,p in positions.items() if p==0);positions[top],positions[c]=positions[c],0
            swap(h);row=[h]
            for s in ss:
                c=next(x for x,p in positions.items() if p==s+1);row.append(c);swap(c);positions={x:(0 if p==0 else 1+R[p-1]) for x,p in positions.items()}
            assert row==expected;rows.append(row);cells+=len(ss)
            for t,x in enumerate(normalize(row,deck[0])):
                for _ in range(t):x=G[x]
                assert x in src['A']
        pi=list(range(83));random.Random(200101+i).shuffle(pi);assert pi==src['pi'];rngc=random.Random(200201+i);controls=[]
        for row,controlled in zip(rows,src['control']):
            ss=normalize(row,deck[0]);cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf);assert controlled[0]==row[0] and normalize(controlled,deck[0])==pre+suf;controls.append(controlled)
        order=[x for x in range(83) if x!=deck[0]];random.Random(200301+i).shuffle(order);assert order==src['edge_order'];gg=[None]*83
        for x in order:gg[pi[x]]=pi[G[x]]
        datasets.extend([dict(name=f'source{200001+i}',head=deck[0],G=G,rows=rows,order=order),dict(name=f'global{200101+i}',head=pi[deck[0]],G=gg,rows=[[pi[x] for x in r] for r in rows],order=[pi[x] for x in order]),dict(name=f'control{200201+i}',head=deck[0],G=G,rows=controls,order=order)])
    assert datasets==inputs['datasets'];candidate_checks=0;depth_checks=0;summary=[]
    for d,saved in zip(datasets,report['profiles']):
        assert saved['name']==d['name'] and saved['status']=='FINISHED';u=d['head'];labels=[x for x in range(83) if x!=u];idx={x:i for i,x in enumerate(labels)};ss=[normalize(row[:2*len(row)//3],u) for row in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        assert [s['depth'] for s in saved['depths']]==[0,8,16,24,32,40,48,56,64,72,80,82];first_reject=None
        for saved_depth in saved['depths']:
            depth=saved_depth['depth'];p=[None]*82;pred=[None]*82
            for x in d['order'][:depth]:a=idx[x];b=idx[d['G'][x]];p[a]=b;pred[b]=a
            observed_counts=[sum(mask>>t&1 for mask in obs) for t in range(T)];forced,counts=propagate(p,pred,obs,observed_counts,T,range(82));assert counts==saved_depth['forced_counts'];candidates=[];surviving=0
            for a in range(82):
                if p[a] is not None:continue
                for b in range(82):
                    if pred[b] is not None:continue
                    pp=p[:];pr=pred[:];pp[a]=b;pr[b]=a;_,cc=propagate(pp,pr,forced,counts,T,(a,b));maximum=max(cc);candidates.append([labels[a],labels[b],maximum]);surviving+=int(d['G'][labels[a]]==labels[b] and maximum<=30);candidate_checks+=1
            assert candidates==saved_depth['candidates'];assert sum(c[2]>30 for c in candidates)==saved_depth['rejected'];assert surviving==saved_depth['true_surviving'] and sum(x is None for x in p)==saved_depth['true_remaining']
            if first_reject is None and saved_depth['rejected']:first_reject=depth
            if not d['name'].startswith('control'):assert max(counts)<=30 and surviving==82-depth
            if depth==82:
                # At full permutation every row has exact minimal required A count.
                active=set()
                for s in ss:
                    for t,x in enumerate(s):
                        for _ in range(t):x=d['G'][x]
                        active.add(x)
                assert counts==[len(active)]*T
            depth_checks+=1
        summary.append(dict(name=d['name'],first_sampled_depth_with_rejection=first_reject,full_required_support=max(saved['depths'][-1]['forced_counts'])))
    for i in range(4):
        original=report['profiles'][3*i]['depths'];glob=report['profiles'][3*i+1]['depths'];pi=inputs['sources'][i]['pi']
        for a,b in zip(original,glob):assert a['forced_counts']==b['forced_counts'] and sorted((pi[x],pi[y],n) for x,y,n in a['candidates'])==sorted(map(tuple,b['candidates']))
    # Dedicated wrong-edge-direction check with graph oracle, not a hash-only edit.
    f=graph_closure([1,None],1<<0,3);wrong=graph_closure([None,0],1<<0,3);assert f!=wrong
    assert report['actual_jobs']=='UNRUN_NO_ACTUAL_PARTIAL_SCORING' and report['unknown_key_search']=='UNRUN'
    out=dict(status='PASS_EXACT_PARTIAL_CLOSURE_PROFILE_AUDIT',tiny_cases=report['tiny']['cases'],tiny_completion_checks=report['tiny']['completion_checks'],source_body_cells=cells,depths=depth_checks,all_candidate_closures=candidate_checks,edge_direction_negative_checks=1,summary=summary,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Exact partial positive closure and supplied-edge calibration only; no blind key recovery, actual fitting or cipher exclusion.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
