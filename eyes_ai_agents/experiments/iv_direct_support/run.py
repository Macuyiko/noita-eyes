import hashlib,itertools,json,random,time
from pathlib import Path
import numpy as np

assert np.__version__=='2.5.4'
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
STAGES=[16,8,4,2,1]

def tokens(raw,u):
    own={c:c for c in range(83) if c!=u};top=u;out=[]
    for j,c in enumerate(raw):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:
            assert c!=top
            x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

def invert(ss,u,h):
    own={c:c for c in range(83) if c!=u};top=h;out=[h]
    if h!=u:own[u]=own.pop(h)
    for x in ss:
        c=next(c for c,v in own.items() if v==x)
        own.pop(c);own[top]=x;out.append(c);top=c
    return out

def physical(C,R,h,ss):
    D=C[:];p=D.index(h);D[0],D[p]=D[p],D[0];raw=[h]
    for s in ss:
        raw.append(D[1+s]);D[0],D[1+s]=D[1+s],D[0]
        old=D[1:]
        for p,q in enumerate(R):D[1+q]=old[p]
    return raw

def counts(g,events):
    state=list(range(len(g)));c=[0]*len(g)
    for t in range(max((t for t,x in events),default=-1)+1):
        for tt,x in events:
            if tt==t:c[state[x]]+=1
        state=[g[p] for p in state]
    return c

def score(c,K):return [sum(min(x,K) for x in c),sum(x>0 for x in c),-sum(x*x for x in c)]

def batch(g,events,K):
    m=len(g);pairs=list(itertools.combinations(range(m),2));B=len(pairs)
    gs=np.tile(np.array(g,dtype=np.int64),(B,1));br=np.arange(B)
    p=np.array([x for x,y in pairs]);q=np.array([y for x,y in pairs])
    gs[br,p],gs[br,q]=gs[br,q],gs[br,p].copy()
    state=np.tile(np.arange(m,dtype=np.int64),(B,1));cs=np.zeros((B,m),dtype=np.int64)
    for t in range(max((t for t,x in events),default=-1)+1):
        xs=[x for tt,x in events if tt==t]
        if xs:np.add.at(cs,(br[:,None],state[:,xs]),1)
        state=gs[br[:,None],state]
    scores=np.column_stack((np.minimum(cs,K).sum(axis=1),(cs>0).sum(axis=1),-(cs*cs).sum(axis=1)))
    return pairs,scores.tolist()

def eventset(ss,labels):
    ix={x:i for i,x in enumerate(labels)}
    return sorted({(t,ix[x]) for row in ss for t,x in enumerate(row)})

def fit(prefix,u,labels,seed):
    events=eventset([tokens(r,u) for r in prefix],labels)
    rng=random.Random(seed);g=list(range(82));rng.shuffle(g)
    begun=time.monotonic();states=[];batches=[];stops=[];status='COMPLETE_STAGES'
    def save():
        c=counts(g,events);states.append({'g':g[:],'counts':c,'A_indices':[j for j,x in enumerate(c) if x],
                                        'key_sha256':digest([u,labels,g,[j for j,x in enumerate(c) if x]])})
    save()
    for K in STAGES:
        if len(states[-1]['A_indices'])<=30:status='PREFIX_WITNESS';break
        stop='MOVE_CAP'
        for step in range(32):
            if time.monotonic()-begun>=120:stop='UNKNOWN_SAFETY';status=stop;break
            pairs,scores=batch(g,events,K)
            j=min(range(len(pairs)),key=lambda j:tuple(scores[j]));best=scores[j]
            accept=tuple(best)<tuple(score(states[-1]['counts'],K))
            batches.append({'K':K,'pass':step,'candidate_count':len(pairs),'scores_sha256':digest(scores),
                            'best_pair':list(pairs[j]),'best_score':best,'accepted':accept})
            if not accept:stop='LOCAL_MINIMUM';break
            p,q=pairs[j];g[p],g[q]=g[q],g[p];save()
            assert score(states[-1]['counts'],K)==best
            if len(states[-1]['A_indices'])<=30:stop='PREFIX_WITNESS';status=stop;break
        stops.append({'K':K,'reason':stop})
        if status in ['PREFIX_WITNESS','UNKNOWN_SAFETY']:break
    selected=min(range(len(states)),key=lambda j:(len(states[j]['A_indices']),-sum(x*x for x in states[j]['counts']),j))
    return {'status':status,'head':u,'labels':labels,'seed':seed,'events_sha256':digest(events),
            'unique_events':len(events),'states':states,'batches':batches,'stage_stops':stops,'selected':selected,
            'seconds':time.monotonic()-begun}

def suffix(rows,u,labels,g,A):
    ix={x:i for i,x in enumerate(labels)};admitted=0;total=0
    for raw in rows:
        ss=tokens(raw,u);power=list(range(82));cut=2*len(raw)//3-1
        for t,x in enumerate(ss):
            if t>=cut:total+=1;admitted+=power[ix[x]] in A
            power=[g[p] for p in power]
    return {'admitted':admitted,'total':total}

def preflight():
    rng=random.Random(208800);receipt=[]
    for i in range(64):
        m=2+i%5;g=list(range(m));rng.shuffle(g)
        events=sorted({(rng.randrange(10),rng.randrange(m)) for _ in range(16)})
        for K in STAGES:
            pairs,values=batch(g,events,K);literal=[]
            for p,q in pairs:
                gg=g[:];gg[p],gg[q]=gg[q],gg[p];c=[0]*m
                for t,x in events:
                    for _ in range(t):x=gg[x]
                    c[x]+=1
                literal.append(score(c,K))
            assert values==literal;receipt.append([g,events,K,values])
    oracles=0
    for m in range(1,6):
        g=list(range(m));rng.shuffle(g);A=set(range((m+1)//2))
        events=sorted({(t,x) for t in range(8) for x in range(m) if next_power(g,x,t) in A})
        true=counts(g,events);assert sum(x>0 for x in true)<=len(A)
        for gg in itertools.permutations(range(m)):
            c=counts(gg,events)
            lit=[0]*m
            for t,x in events:lit[next_power(gg,x,t)]+=1
            assert c==lit;oracles+=1
    return {'neighbor_cases':64,'stage_batches':len(receipt),'receipt_sha256':digest(receipt),'small_permutations':oracles}

def next_power(g,x,t):
    for _ in range(t):x=g[x]
    return x

def main():
    assert not (P/'report.json').exists()
    actual=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(actual['full'][n]) for n in actual['names']]
    assert sum(lengths)==1036
    pre=preflight();print('Preflight',pre,flush=True)
    sources=[];jobs=[]
    for j in range(2):
        rng=random.Random(208001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30))
        rows=[];selected=[]
        for n in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)]
            rows.append(physical(C,R,h,ss));selected.append(ss)
        u=C[0];labels=sorted(set(range(83))-{u});G=[None]*83
        for p,x in enumerate(C[1:]):G[x]=C[1+R[p]]
        A=sorted(C[1+s] for s in S)
        ix={x:i for i,x in enumerate(labels)};truth=[ix[G[x]] for x in labels]
        known_counts=counts(truth,eventset([tokens(row,u) for row in rows],labels))
        assert {labels[i] for i,c in enumerate(known_counts) if c}<=set(A)
        assert all(invert(tokens(row,u),u,row[0])==row for row in rows)
        pi=list(range(83));random.Random(208101+j).shuffle(pi)
        src={'seed':208001+j,'C':C,'R':R,'S':S,'selected':selected,'rows':rows,'u':u,'G':G,'A':A,'pi':pi,
             'key_sha256':digest([C,R,S]),'normalized_key_sha256':digest([u,G,A])}
        sources.append(src)
        jobs.append({'name':f'source{j}','pair':j,'kind':'source','u':u,'labels':labels,'rows':rows})
        jobs.append({'name':f'global{j}','pair':j,'kind':'global','u':pi[u],'labels':[pi[x] for x in labels],
                     'rows':[[pi[x] for x in row] for row in rows]})
        crng=random.Random(208201+j);control=[]
        for row in rows:
            ss=tokens(row,u);cut=2*len(row)//3-1;p=ss[:cut];s=ss[cut:];crng.shuffle(p);crng.shuffle(s)
            control.append(invert(p+s,u,row[0]))
        jobs.append({'name':f'control{j}','pair':j,'kind':'split_token_shuffle','u':u,'labels':labels,'rows':control})
    bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [ROOT/'data/corpus.json',P/'PROTOCOL.md',Path(__file__)]}
    inputs={'sources':sources,'jobs':jobs,'lengths':lengths,'bindings':bindings,'numpy_version':np.__version__,
            'numpy_core_sha256':sha(np._core._multiarray_umath.__file__)}
    (P/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    records=[]
    for job in jobs:
        prefix=[row[:2*len(row)//3] for row in job['rows']]
        print('FIT_ENTER',job['name'],flush=True)
        r=fit(prefix,job['u'],job['labels'],208501+job['pair']);state=r['states'][r['selected']]
        r['name']=job['name'];r['kind']=job['kind'];r['frozen_key_sha256']=state['key_sha256']
        r['suffix']=suffix(job['rows'],job['u'],job['labels'],state['g'],set(state['A_indices']))
        r['gate_passed']=job['kind']!='split_token_shuffle' and r['status']!='UNKNOWN_SAFETY' and len(state['A_indices'])<=30 and r['suffix']=={'admitted':348,'total':348}
        if job['kind']!='split_token_shuffle':
            src=sources[job['pair']];pi=src['pi'];G=src['G']
            truth=[job['labels'].index(G[x]) for x in job['labels']] if job['kind']=='source' else [job['labels'].index(pi[G[pi.index(x)]]) for x in job['labels']]
            c=counts(truth,eventset([tokens(row,job['u']) for row in prefix],job['labels']))
            r['postfit_truth']={'g':truth,'counts':c,'support':sum(x>0 for x in c),'stage_scores':[score(c,K) for K in STAGES]}
        records.append(r)
        (P/(job['name']+'.json')).write_text(json.dumps(r,indent=2)+'\n')
        print('FIT_DONE',job['name'],r['status'],'support',len(state['A_indices']),'suffix',r['suffix']['admitted'],'moves',len(r['states'])-1,'batches',len(r['batches']),'seconds',r['seconds'],flush=True)
    report={'status':'COMPLETE_N208_CONDITIONAL_CAPABILITY','preflight':pre,
            'source_gate_passed':all(r['gate_passed'] for r in records if r['kind']!='split_token_shuffle'),
            'jobs':[{'name':r['name'],'path':r['name']+'.json','sha256':sha(P/(r['name']+'.json')),'gate_passed':r['gate_passed']} for r in records],
            'inputs_sha256':sha(P/'inputs.json'),'bindings':bindings,'actual_fits':0,
            'full_corpus_cells':1036,'body_prefix_cells':679,'suffix_cells_unused_in_fit':348,
            'scope':'Supplied true-head source diagnostic only; failure is not arbitrary-reserve exclusion; no plaintext/language/key/solution claim.'}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('COMPLETE source_gate',report['source_gate_passed'],flush=True)

if __name__=='__main__':main()
