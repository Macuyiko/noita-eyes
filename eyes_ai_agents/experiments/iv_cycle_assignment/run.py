import hashlib,itertools,json,random,time
from pathlib import Path
import numpy as np
import scipy
import scipy.optimize._lsap as lsap
from scipy.optimize import linear_sum_assignment

assert np.__version__=='2.5.4' and scipy.__version__=='1.18.1'
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def cycle_list(R):
    unseen=set(range(len(R)));out=[]
    while unseen:
        c=[];p=min(unseen)
        while p in unseen:unseen.remove(p);c.append(p);p=R[p]
        assert p==c[0];out.append(c)
    return sorted(out,key=lambda c:(len(c),c[0]))

def canonical(lengths):
    R=[];start=0
    for n in lengths:R.extend([start+(j+1)%n for j in range(n)]);start+=n
    return R

def powers(R,T):
    out=[list(range(len(R)))]
    for _ in range(T-1):out.append([R[p] for p in out[-1]])
    return np.array(out,dtype=np.int64)

def table(raws,u,labels):
    T=max(len(r)-1 for r in raws);H=np.zeros((len(labels),T),dtype=np.int64)
    for raw in raws:
        for t,x in enumerate(tokens(raw,u)):H[labels.index(x),t]+=1
    return H

def tokens(raw,u):
    own={x:x for x in range(83) if x!=u};top=u;out=[]
    for j,c in enumerate(raw):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

def invert(ss,u,h):
    own={x:x for x in range(83) if x!=u};top=h;out=[h]
    if h!=u:own[u]=own.pop(h)
    for x in ss:
        c=next(c for c,y in own.items() if y==x);own.pop(c);own[top]=x;out.append(c);top=c
    return out

def physical(C,R,h,ss):
    D=C[:];p=D.index(h);D[0],D[p]=D[p],D[0];raw=[h]
    for s in ss:
        raw.append(D[s+1]);D[0],D[s+1]=D[s+1],D[0];old=D[1:]
        for p,q in enumerate(R):D[q+1]=old[p]
    return raw

def cost(H,power,mask):
    active=np.zeros(H.shape[0],dtype=np.int64);active[mask]=1
    return H@(1-active[power])

def histogram(H,power,q):
    hist=np.zeros(len(q),dtype=np.int64)
    np.add.at(hist,power[:,q].T.ravel(),H.ravel());return hist

def fit(H,lengths,k,seed,restarts=8,iterations=50,safety=120):
    R=canonical(lengths);m=len(R);power=powers(R,H.shape[1]);begun=time.monotonic();states=[];starts=[];status='FINISHED'
    for r in range(restarts):
        if safety is not None and time.monotonic()-begun>=safety:status='UNKNOWN_SAFETY';break
        mask=sorted(random.Random(seed+1000*r).sample(range(m),k));starts.append(mask[:]);previous=None
        for it in range(iterations):
            C=cost(H,power,mask);ix,q=linear_sum_assignment(C);assert ix.tolist()==list(range(m));q=q.tolist()
            assign=int(sum(C[x,q[x]] for x in range(m)))
            assert previous is None or assign<=previous
            hist=histogram(H,power,q);newmask=sorted(sorted(range(m),key=lambda p:(-int(hist[p]),p))[:k])
            error=int(H.sum()-hist[newmask].sum());assert error<=assign
            states.append({'restart':r,'iteration':it,'mask_before':mask,'q':q,'cost_sha256':digest(C.tolist()),
                           'assignment_error':assign,'histogram':hist.tolist(),'mask':newmask,'error':error})
            mask=newmask;previous=error
    selected=min(range(len(states)),key=lambda j:(states[j]['error'],j)) if states else None
    return {'status':status,'seed':seed,'cycle_lengths':lengths,'cap':k,'starts':starts,'states':states,
            'selected':selected,'table_sha256':digest(H.tolist()),'seconds':time.monotonic()-begun}

def preflight():
    rng=random.Random(209800);matrices=[]
    for i in range(32):
        n=2+i%5;C=[[rng.randrange(21) for _ in range(n)] for _ in range(n)];ix,q=linear_sum_assignment(C)
        value=sum(C[x][q[x]] for x in range(n));assert value==min(sum(C[x][p[x]] for x in range(n)) for p in itertools.permutations(range(n)))
        matrices.append([C,q.tolist(),int(value)])
    rng=random.Random(209900);fixtures=[]
    for i in range(48):
        m=2+i%5;R=list(range(m));rng.shuffle(R);H=np.array([[rng.randrange(3) for _ in range(7)] for _ in range(m)],dtype=np.int64)
        k=(m+2)//3;mask=sorted(rng.sample(range(m),k));q=list(range(m));rng.shuffle(q);power=powers(R,7)
        C=cost(H,power,mask).tolist();hist=histogram(H,power,q).tolist()
        for x in range(m):
            for p in range(m):
                cur=p;v=0
                for t in range(7):v+=int(H[x,t])*(cur not in mask);cur=R[cur]
                assert v==C[x][p]
        direct=[0]*m
        for x in range(m):
            cur=q[x]
            for t in range(7):direct[cur]+=int(H[x,t]);cur=R[cur]
        assert hist==direct
        best=sum(hist)-max(sum(hist[p] for p in M) for M in itertools.combinations(range(m),k))
        chosen=sorted(sorted(range(m),key=lambda p:(-hist[p],p))[:k]);assert best==sum(hist)-sum(hist[p] for p in chosen)
        fixtures.append([R,H.tolist(),mask,q,C,hist])
    rng=random.Random(209950);traces=[]
    for i in range(16):
        m=2+i%5;R=list(range(m));rng.shuffle(R);lengths=[len(c) for c in cycle_list(R)]
        H=np.array([[rng.randrange(3) for _ in range(7)] for _ in range(m)],dtype=np.int64)
        r=fit(H,lengths,(m+2)//3,209951+i,2,5,None);r.pop('seconds');traces.append({'H':H.tolist(),'fit':r})
    pre={'matrices':matrices,'cost_fixtures':fixtures,'traces':traces}
    (P/'preflight.json').write_text(json.dumps(pre,indent=2)+'\n')
    return {'assignment_matrices':32,'cost_histogram_fixtures':48,'tiny_traces':16,'tiny_assignments':160,
            'preflight_sha256':sha(P/'preflight.json')}

def inferred_G(q,R):
    inverse=[q.index(p) for p in range(len(q))];return [inverse[R[p]] for p in q]

def diagnosis(raws,u,labels,q,mask,lengths):
    R=canonical(lengths);full=table(raws,u,labels);prefix=table([r[:2*len(r)//3] for r in raws],u,labels)
    pad=np.zeros_like(full);pad[:,:prefix.shape[1]]=prefix;suffix=full-pad
    hist=histogram(prefix,powers(R,prefix.shape[1]),q);shist=histogram(suffix,powers(R,full.shape[1]),q)
    return {'prefix_errors':int(prefix.sum()-hist[mask].sum()),'required_prefix_support':int(np.count_nonzero(hist)),
            'suffix_admitted':int(shist[mask].sum()),'suffix_total':int(suffix.sum()),'g':inferred_G(q,R),
            'key_sha256':digest([u,labels,q,mask,lengths])}

def main():
    assert not (P/'report.json').exists()
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036
    pre=preflight();print('PREFLIGHT',pre,flush=True);sources=[];jobs=[]
    for j in range(2):
        rng=random.Random(209001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];sels=[]
        for n in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));sels.append(ss)
        cs=cycle_list(R);lens=[len(c) for c in cs];flat=list(itertools.chain.from_iterable(cs));phi=[flat.index(p) for p in range(82)]
        u=C[0];labels=sorted(set(range(83))-{u});trueq=[phi[C.index(x)-1] for x in labels];truemask=sorted(phi[s] for s in S)
        truth=diagnosis(rows,u,labels,trueq,truemask,lens);assert truth['prefix_errors']==0 and truth['suffix_admitted']==348
        pi=list(range(83));random.Random(209101+j).shuffle(pi)
        sources.append({'seed':209001+j,'C':C,'R':R,'S':S,'rows':rows,'selected':sels,'u':u,'cycle_lengths':lens,
                        'true_q':trueq,'true_mask':truemask,'truth':truth,'pi':pi,'key_sha256':digest([C,R,S])})
        jobs.append({'name':f'source{j}','pair':j,'kind':'source','u':u,'labels':labels,'rows':rows,'cycle_lengths':lens})
        jobs.append({'name':f'global{j}','pair':j,'kind':'global','u':pi[u],'labels':[pi[x] for x in labels],
                     'rows':[[pi[x] for x in row] for row in rows],'cycle_lengths':lens})
        crng=random.Random(209201+j);control=[]
        for raw in rows:
            ss=tokens(raw,u);cut=2*len(raw)//3-1;p=ss[:cut];s=ss[cut:];crng.shuffle(p);crng.shuffle(s);control.append(invert(p+s,u,raw[0]))
        jobs.append({'name':f'control{j}','pair':j,'kind':'split_token_shuffle','u':u,'labels':labels,'rows':control,'cycle_lengths':lens})
    bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [ROOT/'data/corpus.json',P/'PROTOCOL.md',Path(__file__)]}
    inputs={'sources':sources,'jobs':jobs,'lengths':lengths,'bindings':bindings,'dependencies':{
        'numpy_version':np.__version__,'numpy_core_sha256':sha(np._core._multiarray_umath.__file__),
        'scipy_version':scipy.__version__,'scipy_lsap_sha256':sha(lsap.__file__)}}
    (P/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');records=[]
    for job in jobs:
        print('FIT_ENTER',job['name'],job['cycle_lengths'],flush=True)
        H=table([row[:2*len(row)//3] for row in job['rows']],job['u'],job['labels'])
        r=fit(H,job['cycle_lengths'],30,209501+job['pair']);s=r['states'][r['selected']]
        r['name']=job['name'];r['kind']=job['kind'];r['diagnosis']=diagnosis(job['rows'],job['u'],job['labels'],s['q'],s['mask'],job['cycle_lengths'])
        assert r['diagnosis']['prefix_errors']==s['error']
        r['gate_passed']=job['kind']!='split_token_shuffle' and r['status']=='FINISHED' and s['error']==0 and r['diagnosis']['suffix_admitted']==348
        if job['kind']!='split_token_shuffle':
            src=sources[job['pair']];r['postfit_truth']={'prefix_errors':src['truth']['prefix_errors'],'suffix_admitted':src['truth']['suffix_admitted'],
                                                     'G_edge_agreement':sum(x==y for x,y in zip(r['diagnosis']['g'],src['truth']['g']))}
        (P/(job['name']+'.json')).write_text(json.dumps(r,indent=2)+'\n');records.append({'name':job['name'],'path':job['name']+'.json','sha256':sha(P/(job['name']+'.json')),'gate_passed':r['gate_passed']})
        print('FIT_DONE',job['name'],r['status'],'prefixerr',s['error'],'suffix',r['diagnosis']['suffix_admitted'],'seconds',r['seconds'],flush=True)
    report={'status':'COMPLETE_N209_ORACLE_CYCLE_PARTITION','preflight':pre,'jobs':records,
            'source_gate_passed':all(r['gate_passed'] for r in records if not r['name'].startswith('control')),
            'inputs_sha256':sha(P/'inputs.json'),'bindings':bindings,'actual_fits':0,'full_corpus_cells':1036,
            'body_prefix_cells':679,'suffix_cells_unused_in_fit':348,'assignments':2400,
            'scope':'Supplied true initial top AND true cycle partition; unknown ordering/support conditional capability only; no historical key/plaintext/language/exclusion/solution.'}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('COMPLETE gate',report['source_gate_passed'],flush=True)

if __name__=='__main__':main()
