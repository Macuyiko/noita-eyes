import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_temporal_assignment'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('small_n198_helpers',OLD/'run.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
assert sha(OLD/'run.py')==json.loads((OLD/'report.json').read_text())['bindings']['experiments/iv_temporal_assignment/run.py']

def fold(D,L):
    result=0;mask=(1<<L)-1
    while D:result|=D&mask;D>>=L
    return result

def counts(D,L,cycle,T):
    if cycle:return [fold(D,L).bit_count()]*T
    return [(D>>t&((1<<L)-1)).bit_count() for t in range(T)]

def components(partial,obs,T):
    m=len(partial);assigned=[y for y in partial if y is not None];assert len(assigned)==len(set(assigned));pred=set(assigned);seen=set();out=[]
    for first in [x for x in range(m) if x not in pred]+list(range(m)):
        if first in seen:continue
        chain=[];x=first
        while x is not None and x not in seen:seen.add(x);chain.append(x);x=partial[x]
        cycle=x is not None;assert not cycle or x==first
        D=0
        for i,v in enumerate(chain):D|=obs[v]<<i
        out.append(dict(chain=chain,cycle=cycle,D=D,counts=counts(D,len(chain),cycle,T)))
    return out

def rows(partial,obs,T):
    result=[0]*T
    for c in components(partial,obs,T):
        chain=c['chain'];L=len(chain);D=fold(c['D'],L) if c['cycle'] else c['D']
        for t in range(T):
            for i,x in enumerate(chain):
                if D>>( (t+i)%L if c['cycle'] else t+i)&1:result[t]|=1<<x
    return result

def profile(partial,obs,T,labels,G):
    cs=components(partial,obs,T);base=[sum(c['counts'][t] for c in cs) for t in range(T)];paths=[c for c in cs if not c['cycle']];candidates=[];true_survivors=0
    for a in sorted(paths,key=lambda c:c['chain'][-1]):
        for b in sorted(paths,key=lambda c:c['chain'][0]):
            close=a is b;L=len(a['chain'])+(0 if close else len(b['chain']));D=a['D'] if close else a['D']|(b['D']<<len(a['chain']));new=counts(D,L,close,T);maximum=max(base[t]-a['counts'][t]-(0 if close else b['counts'][t])+new[t] for t in range(T));x=a['chain'][-1];y=b['chain'][0];candidates.append([labels[x],labels[y],maximum]);true_survivors+=int(G[x]==y and maximum<=30)
    return dict(forced_counts=base,candidates=candidates,rejected=sum(c[2]>30 for c in candidates),true_remaining=len(paths),true_surviving=true_survivors)

def partials(m):
    for k in range(m+1):
        for domain in itertools.combinations(range(m),k):
            for image in itertools.permutations(range(m),k):
                p=[None]*m
                for x,y in zip(domain,image):p[x]=y
                yield p

def tiny():
    rolling=hashlib.sha256();cases=completion_checks=0
    for m in range(1,5):
        perms=list(itertools.permutations(range(m)))
        for p in partials(m):
            completions=[g for g in perms if all(y is None or g[x]==y for x,y in enumerate(p))]
            for bits in range(1<<(2*m)):
                obs=[sum(((bits>>(t*m+x))&1)<<t for t in range(2)) for x in range(m)];forced=rows(p,obs,2);rolling.update(json.dumps([m,p,bits,forced],separators=(',',':')).encode()+b'\n');cases+=1
                for g in completions:
                    full=rows(list(g),obs,2);assert all(a&~b==0 for a,b in zip(forced,full));completion_checks+=1
    return dict(cases=cases,completion_checks=completion_checks,digest=rolling.hexdigest())

def main():
    assert not (P/'report.json').exists();tt=tiny();corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;sources=[];datasets=[]
    for i in range(4):
        seed=200001+i;rng=random.Random(seed);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));G=[None]*83
        for j,x in enumerate(C[1:]):G[x]=C[R[j]+1]
        raw=[];selected=[]
        for N in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];raw.append(helper.physical(C,R,h,ss));selected.append(ss)
        pi=list(range(83));random.Random(200101+i).shuffle(pi);rngc=random.Random(200201+i);ctl=[]
        for row in raw:
            ss=helper.tokens(row,C[0],83);cut=2*len(row)//3-1;pre=ss[:cut];suf=ss[cut:];rngc.shuffle(pre);rngc.shuffle(suf);ctl.append(helper.invert(row[0],pre+suf,C[0],83))
        order=[x for x in range(83) if x!=C[0]];random.Random(200301+i).shuffle(order);gg=[None]*83
        for x in order:gg[pi[x]]=pi[G[x]]
        sources.append(dict(seed=seed,C=C,R=R,S=S,G=G,A=sorted(C[s+1] for s in S),rows=raw,selected=selected,pi=pi,edge_order=order,control=ctl,key_sha256=digest([C,R,S])))
        datasets.extend([dict(name=f'source{seed}',head=C[0],G=G,rows=raw,order=order),dict(name=f'global{200101+i}',head=pi[C[0]],G=gg,rows=[[pi[x] for x in r] for r in raw],order=[pi[x] for x in order]),dict(name=f'control{200201+i}',head=C[0],G=G,rows=ctl,order=order)])
    (P/'inputs.json').write_text(json.dumps(dict(sources=sources,datasets=datasets),indent=2)+'\n');profiles=[]
    for d in datasets:
        begun=time.monotonic();u=d['head'];labels=[x for x in range(83) if x!=u];idx={x:i for i,x in enumerate(labels)};G=[idx[d['G'][x]] for x in labels];ss=[helper.tokens(r[:2*len(r)//3],u,83) for r in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        depths=[];status='FINISHED'
        for depth in (0,8,16,24,32,40,48,56,64,72,80,82):
            if time.monotonic()-begun>120:status='UNKNOWN_SAFETY';break
            p=[None]*82
            for x in d['order'][:depth]:p[idx[x]]=idx[d['G'][x]]
            pr=profile(p,obs,T,labels,G);pr['depth']=depth;depths.append(pr)
            if not d['name'].startswith('control'):assert max(pr['forced_counts'])<=30 and pr['true_surviving']==pr['true_remaining']
        profiles.append(dict(name=d['name'],status=status,depths=depths,seconds=time.monotonic()-begun));print(d['name'],status,[(p['depth'],p['rejected'],len(p['candidates']),max(p['forced_counts'])) for p in depths],flush=True)
    out=dict(status='PARTIAL_GEOMETRY_PROFILE_ONLY',tiny=tt,profiles=profiles,actual_jobs='UNRUN_NO_ACTUAL_PARTIAL_SCORING',unknown_key_search='UNRUN',bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py',P/'inputs.json',OLD/'run.py',OLD/'report.json')});(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(tt),flush=True)
if __name__=='__main__':main()
