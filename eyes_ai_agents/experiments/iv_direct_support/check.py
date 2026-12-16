"""N208 independent cycle-coordinate audit; no producer/fitter imports."""
import copy,hashlib,itertools,json,random
from pathlib import Path
import numpy as np

assert np.__version__=='2.5.4'
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
STAGES=[16,8,4,2,1]

def ownership(raw,u):
    labels=[x for x in range(83) if x!=u];D=[u]+labels
    p=D.index(raw[0]);D[0],D[p]=D[p],D[0];out=[]
    for c in raw[1:]:
        p=D.index(c);assert p>0;out.append(labels[p-1]);D[0],D[p]=D[p],D[0]
    return out

def inverse(ss,u,h):
    labels=[x for x in range(83) if x!=u];D=[u]+labels;p=D.index(h)
    D[0],D[p]=D[p],D[0];out=[h]
    for x in ss:
        p=labels.index(x)+1;out.append(D[p]);D[0],D[p]=D[p],D[0]
    return out

def physical(C,R,h,ss):
    pos=[C.index(c) for c in range(83)]
    p=pos[h];pos=[p if x==0 else 0 if x==p else x for x in pos];out=[h]
    for s in ss:
        p=s+1;c=pos.index(p);out.append(c)
        pos=[p if x==0 else 0 if x==p else x for x in pos]
        pos=[0 if x==0 else 1+R[x-1] for x in pos]
    return out

def events(rows,u,labels):
    return sorted({(t,labels.index(x)) for row in rows for t,x in enumerate(ownership(row,u))})

def cycle_counts(gs,ev):
    B,m=gs.shape;flat=np.zeros((B,m),dtype=np.int64);starts=np.zeros((B,m),dtype=np.int64)
    offsets=np.zeros((B,m),dtype=np.int64);lengths=np.zeros((B,m),dtype=np.int64)
    for b,g in enumerate(gs.tolist()):
        unseen=set(range(m));filled=0
        while unseen:
            p=min(unseen);cyc=[]
            while p in unseen:
                unseen.remove(p);cyc.append(p);p=g[p]
            assert p==cyc[0]
            for j,x in enumerate(cyc):starts[b,x]=filled;offsets[b,x]=j;lengths[b,x]=len(cyc)
            flat[b,filled:filled+len(cyc)]=cyc;filled+=len(cyc)
        assert filled==m
    out=np.zeros((B,m),dtype=np.int64)
    if ev:
        ts=np.array([t for t,x in ev]);xs=np.array([x for t,x in ev]);br=np.arange(B)[:,None]
        ix=starts[:,xs]+(offsets[:,xs]+ts)%lengths[:,xs]
        dest=flat[br,ix];np.add.at(out,(br,dest),1)
    return out

def counts(g,ev):return cycle_counts(np.array([g],dtype=np.int64),ev)[0].tolist()
def score(c,K):return [sum(min(x,K) for x in c),sum(x!=0 for x in c),-sum(x*x for x in c)]

def neighbors(g,ev,K):
    m=len(g);pairs=list(itertools.combinations(range(m),2));gs=np.tile(np.array(g,dtype=np.int64),(len(pairs),1))
    for j,(p,q) in enumerate(pairs):gs[j,p],gs[j,q]=gs[j,q],gs[j,p]
    c=cycle_counts(gs,ev)
    vals=np.column_stack((np.minimum(c,K).sum(axis=1),(c!=0).sum(axis=1),-(c*c).sum(axis=1))).tolist()
    return pairs,vals

def state_check(s,g,ev,u,labels):
    assert s['g']==g and sorted(g)==list(range(82))
    c=counts(g,ev);A=[i for i,x in enumerate(c) if x]
    assert s['counts']==c and s['A_indices']==A
    assert s['key_sha256']==digest([u,labels,g,A])

def batch_check(b,pairs,vals,c,K,step):
    assert b['K']==K and b['pass']==step and b['candidate_count']==len(pairs)
    assert b['scores_sha256']==digest(vals)
    j=min(range(len(pairs)),key=lambda j:tuple(vals[j]))
    assert b['best_pair']==list(pairs[j]) and b['best_score']==vals[j]
    assert b['accepted']==(tuple(vals[j])<tuple(score(c,K)))
    return pairs[j]

def suffix_check(rows,u,labels,g,A):
    good=total=0
    for raw in rows:
        ss=ownership(raw,u)
        for t in range(2*len(raw)//3-1,len(ss)):
            p=labels.index(ss[t])
            for _ in range(t):p=g[p]
            total+=1;good+=p in A
    return {'admitted':good,'total':total}

def canonical_replay(prefix,u,labels,g,A):
    # Independent physical state: card positions, reserve map fixes output.
    R=[g[i] for i in range(82)];C=[u]+labels
    cells=0
    for raw in prefix:
        ss=ownership(raw,u);selected=[]
        for t,x in enumerate(ss):
            p=labels.index(x)
            for _ in range(t):p=g[p]
            assert p in A;selected.append(p)
        assert physical(C,R,raw[0],selected)==raw;cells+=len(ss)
    return cells

def preflight():
    rng=random.Random(208800);receipt=[]
    for i in range(64):
        m=2+i%5;g=list(range(m));rng.shuffle(g)
        ev=sorted({(rng.randrange(10),rng.randrange(m)) for _ in range(16)})
        for K in STAGES:
            pairs,vals=neighbors(g,ev,K);literal=[]
            for p,q in pairs:
                gg=g[:];gg[p],gg[q]=gg[q],gg[p];c=[0]*m
                for t,x in ev:
                    for _ in range(t):x=gg[x]
                    c[x]+=1
                literal.append(score(c,K))
            assert vals==literal;receipt.append([g,ev,K,vals])
    n=0
    for m in range(1,6):
        g=list(range(m));rng.shuffle(g);A=set(range((m+1)//2));ev=[]
        for t in range(8):
            for x in range(m):
                y=x
                for _ in range(t):y=g[y]
                if y in A:ev.append((t,x))
        assert sum(c>0 for c in counts(g,ev))<=len(A)
        for gg in itertools.permutations(range(m)):
            c=[0]*m
            for t,x in ev:
                for _ in range(t):x=gg[x]
                c[x]+=1
            assert counts(gg,ev)==c;n+=1
    return {'neighbor_cases':64,'stage_batches':len(receipt),'receipt_sha256':digest(receipt),'small_permutations':n}

def input_check(inp):
    corpus=json.loads((ROOT/'data/corpus.json').read_text())
    assert inp['lengths']==[len(corpus['full'][n]) for n in corpus['names']]
    assert sum(inp['lengths'])==1036
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert inp['numpy_version']==np.__version__ and inp['numpy_core_sha256']==sha(np._core._multiarray_umath.__file__)
    for p,h in inp['bindings'].items():assert sha(ROOT/p)==h
    assert len(inp['sources'])==2 and len(inp['jobs'])==6
    cells=0
    for j,src in enumerate(inp['sources']):
        rng=random.Random(208001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30))
        assert src['seed']==208001+j and src['C']==C and src['R']==R and src['S']==S
        rows=[];sels=[]
        for n in inp['lengths']:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)]
            rows.append(physical(C,R,h,ss));sels.append(ss);cells+=len(ss)
        assert src['rows']==rows and src['selected']==sels
        u=C[0];labels=sorted(set(range(83))-{u});G=[None if x==u else C[1+R[C.index(x)-1]] for x in range(83)]
        A=sorted(C[s+1] for s in S)
        assert src['u']==u and src['G']==G and src['A']==A
        assert src['key_sha256']==digest([C,R,S]) and src['normalized_key_sha256']==digest([u,G,A])
        pi=list(range(83));random.Random(208101+j).shuffle(pi);assert src['pi']==pi
        a,b,c=inp['jobs'][3*j:3*j+3]
        assert a=={'name':f'source{j}','pair':j,'kind':'source','u':u,'labels':labels,'rows':rows}
        globalrows=[[pi[x] for x in row] for row in rows]
        assert b=={'name':f'global{j}','pair':j,'kind':'global','u':pi[u],'labels':[pi[x] for x in labels],'rows':globalrows}
        rng=random.Random(208201+j);controls=[]
        for raw in rows:
            ss=ownership(raw,u);cut=2*len(raw)//3-1;p=ss[:cut];s=ss[cut:];rng.shuffle(p);rng.shuffle(s)
            rawcontrol=inverse(p+s,u,raw[0]);assert ownership(rawcontrol,u)==p+s;controls.append(rawcontrol)
        assert c=={'name':f'control{j}','pair':j,'kind':'split_token_shuffle','u':u,'labels':labels,'rows':controls}
        for raw,control in zip(rows,controls):
            cut=2*len(raw)//3-1;s=ownership(raw,u);z=ownership(control,u)
            assert raw[0]==control[0] and sorted(s[:cut])==sorted(z[:cut]) and sorted(s[cut:])==sorted(z[cut:])
        assert events([r[:2*len(r)//3] for r in rows],u,labels)==events([r[:2*len(r)//3] for r in globalrows],pi[u],b['labels'])
    return cells

def trace_check(r,job):
    assert r['name']==job['name'] and r['kind']==job['kind'] and r['head']==job['u'] and r['labels']==job['labels']
    prefix=[row[:2*len(row)//3] for row in job['rows']];ev=events(prefix,job['u'],job['labels'])
    assert r['events_sha256']==digest(ev) and r['unique_events']==len(ev)
    assert r['seed']==208501+job['pair']
    rng=random.Random(r['seed']);g=list(range(82));rng.shuffle(g)
    index=batch_index=0;stops=[];status='COMPLETE_STAGES';first_batch=None
    state_check(r['states'][0],g,ev,job['u'],job['labels'])
    for K in STAGES:
        if len(r['states'][index]['A_indices'])<=30:status='PREFIX_WITNESS';break
        stop='MOVE_CAP'
        for step in range(32):
            assert batch_index<len(r['batches'])
            b=r['batches'][batch_index];batch_index+=1;pairs,vals=neighbors(g,ev,K)
            p,q=batch_check(b,pairs,vals,r['states'][index]['counts'],K,step)
            if first_batch is None:first_batch=(b,pairs,vals,r['states'][index]['counts'],K,step)
            if not b['accepted']:stop='LOCAL_MINIMUM';break
            g[p],g[q]=g[q],g[p];index+=1
            state_check(r['states'][index],g,ev,job['u'],job['labels'])
            if len(r['states'][index]['A_indices'])<=30:stop='PREFIX_WITNESS';status=stop;break
        stops.append({'K':K,'reason':stop})
        if status=='PREFIX_WITNESS':break
    assert index+1==len(r['states']) and batch_index==len(r['batches'])
    assert r['stage_stops']==stops and r['status']==status and r['seconds']<120
    chosen=min(range(len(r['states'])),key=lambda j:(len(r['states'][j]['A_indices']),-sum(x*x for x in r['states'][j]['counts']),j))
    assert r['selected']==chosen
    s=r['states'][chosen];assert r['frozen_key_sha256']==s['key_sha256']
    expect=suffix_check(job['rows'],job['u'],job['labels'],s['g'],set(s['A_indices']))
    assert r['suffix']==expect
    passed=job['kind']!='split_token_shuffle' and len(s['A_indices'])<=30 and expect=={'admitted':348,'total':348}
    assert r['gate_passed']==passed
    cells=canonical_replay(prefix,job['u'],job['labels'],s['g'],set(s['A_indices']))
    return first_batch,cells

def main():
    inp=json.loads((P/'inputs.json').read_text());report=json.loads((P/'report.json').read_text())
    assert report['inputs_sha256']==sha(P/'inputs.json') and report['bindings']==inp['bindings']
    assert report['status']=='COMPLETE_N208_CONDITIONAL_CAPABILITY'
    assert report['full_corpus_cells']==1036 and report['body_prefix_cells']==679 and report['suffix_cells_unused_in_fit']==348
    assert report['actual_fits']==0 and preflight()==report['preflight']
    known_cells=input_check(inp);results=[];prefixcells=0;first=None;summaries=[];comparisons=[]
    assert len(report['jobs'])==6
    for job,meta in zip(inp['jobs'],report['jobs']):
        assert meta['name']==job['name'] and meta['path']==job['name']+'.json' and meta['sha256']==sha(P/meta['path'])
        r=json.loads((P/meta['path']).read_text());b,n=trace_check(r,job);prefixcells+=n
        if first is None:first=(r,job,b)
        assert meta['gate_passed']==r['gate_passed'];results.append(r)
        s=r['states'][r['selected']]
        summaries.append({'name':r['name'],'support':len(s['A_indices']),'moves':len(r['states'])-1,'batches':len(r['batches']),
                          'seconds':r['seconds'],'suffix':r['suffix'],'gate_passed':r['gate_passed']})
        if job['kind']!='split_token_shuffle':
            src=inp['sources'][job['pair']];pi=src['pi'];G=src['G'];labels=job['labels']
            truth=[labels.index(G[x]) for x in labels] if job['kind']=='source' else [labels.index(pi[G[pi.index(x)]]) for x in labels]
            ev=events([row[:2*len(row)//3] for row in job['rows']],job['u'],labels);c=counts(truth,ev)
            expected={'g':truth,'counts':c,'support':sum(x>0 for x in c),'stage_scores':[score(c,K) for K in STAGES]}
            assert r['postfit_truth']==expected and expected['support']<=30
            comparisons.append({'name':job['name'],'truth_support':expected['support'],
                                'truth_better_than_selected_each_stage':[tuple(score(c,K))<tuple(score(s['counts'],K)) for K in STAGES]})
    for j in [0,1]:
        a,b=results[3*j:3*j+2]
        for field in ['batches','stage_stops','selected','status','unique_events','events_sha256','postfit_truth']:
            assert a[field]==b[field]
        assert [(s['g'],s['counts'],s['A_indices']) for s in a['states']]==[(s['g'],s['counts'],s['A_indices']) for s in b['states']]
    assert report['source_gate_passed']==all(r['gate_passed'] for r in results if r['kind']!='split_token_shuffle')
    # Damage actual receipt fields through the same validation helpers.
    damages=0;r,job,firstbatch=first;b,pairs,vals,c,K,step=firstbatch
    for field in ['scores_sha256','best_pair']:
        bad=copy.deepcopy(b)
        if field=='scores_sha256':bad[field]='0'*64
        else:bad[field]=[0,0]
        try:batch_check(bad,pairs,vals,c,K,step)
        except AssertionError:damages+=1
        else:raise AssertionError('bad batch accepted')
    bad=copy.deepcopy(r['states'][r['selected']]);bad['A_indices']=[]
    try:state_check(bad,bad['g'],events([x[:2*len(x)//3] for x in job['rows']],job['u'],job['labels']),job['u'],job['labels'])
    except AssertionError:damages+=1
    else:raise AssertionError('bad support accepted')
    bad=copy.deepcopy(r['suffix']);bad['admitted']-=1;s=r['states'][r['selected']]
    try:assert bad==suffix_check(job['rows'],job['u'],job['labels'],s['g'],set(s['A_indices']))
    except AssertionError:damages+=1
    else:raise AssertionError('bad suffix accepted')
    out={'status':'PASS_DIRECT_SUPPORT_CONDITIONAL_AUDIT','source_gate_passed':report['source_gate_passed'],
         'known_physical_body_cells':known_cells,'selected_prefix_body_cells_replayed':prefixcells,
         'neighbor_batches_checked':sum(len(r['batches']) for r in results),
         'neighbor_scores_checked':3321*sum(len(r['batches']) for r in results),
         'preflight':report['preflight'],'summaries':summaries,'postfit_truth_comparisons':comparisons,
         'damage_cases':damages,'actual_fits':0,'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),
         'checker_sha256':sha(Path(__file__)),
         'scope':'All recorded neighbors audited by independent cycle coordinates; supplied-head synthetic capability only, no key/plaintext/language/model exclusion/solution.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
