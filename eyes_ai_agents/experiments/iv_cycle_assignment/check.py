"""Independent N209 occurrence-tensor/integer-dual checker. No SciPy imports."""
import copy,hashlib,itertools,json,random
from pathlib import Path
import numpy as np
assert np.__version__=='2.5.4'
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def parts(R):
    todo=set(range(len(R)));cs=[]
    while todo:
        c=[];p=min(todo)
        while p in todo:todo.remove(p);c.append(p);p=R[p]
        assert p==c[0];cs.append(c)
    return sorted(cs,key=lambda c:(len(c),c[0]))

def slots(lengths,T):
    m=sum(lengths);out=np.zeros((T,m),dtype=np.int64);start=0
    for n in lengths:
        for p in range(start,start+n):
            for t in range(T):out[t,p]=start+(p-start+t)%n
        start+=n
    return out

def tensor(H,lengths):
    m,T=H.shape;dest=slots(lengths,T);out=np.zeros((m,m,m),dtype=np.int64)
    for x in range(m):
        for t,value in enumerate(H[x].tolist()):
            if value:np.add.at(out,(x,np.arange(m),dest[t]),value)
    return out

def costs(B,mask):return B.sum(axis=2)-B[:,:,mask].sum(axis=2)
def hist(B,q):return B[np.arange(len(q)),q,:].sum(axis=0)

def dual(C,q):
    m=len(q);assert sorted(q)==list(range(m));q=np.array(q)
    inv=np.argsort(q);D=C[inv,:]-C[inv,np.arange(m)][:,None];v=np.zeros(m,dtype=np.int64)
    for _ in range(m):
        nxt=np.minimum(v,(v[:,None]+D).min(axis=0))
        if np.array_equal(nxt,v):break
        v=nxt
    u=C[np.arange(m),q]-v[q]
    assert np.all(u[:,None]+v[None,:]<=C)
    value=int(C[np.arange(m),q].sum())
    assert int(u.sum()+v.sum())==value
    return value,digest([u.tolist(),v.tolist()])

def ownership(raw,u):
    tokens=[x for x in range(83) if x!=u];D=[u]+tokens;p=D.index(raw[0]);D[0],D[p]=D[p],D[0];out=[]
    for c in raw[1:]:
        p=D.index(c);assert p>0;out.append(tokens[p-1]);D[0],D[p]=D[p],D[0]
    return out

def inverse(ss,u,h):
    ts=[x for x in range(83) if x!=u];D=[u]+ts;p=D.index(h);D[0],D[p]=D[p],D[0];out=[h]
    for x in ss:
        p=ts.index(x)+1;out.append(D[p]);D[0],D[p]=D[p],D[0]
    return out

def physical(C,R,h,ss):
    pos=[C.index(c) for c in range(83)];p=pos[h];pos=[p if x==0 else 0 if x==p else x for x in pos];out=[h]
    for s in ss:
        p=s+1;out.append(pos.index(p));pos=[p if x==0 else 0 if x==p else x for x in pos]
        pos=[0 if x==0 else 1+R[x-1] for x in pos]
    return out

def table(rows,u,labels):
    H=np.zeros((len(labels),max(len(r)-1 for r in rows)),dtype=np.int64)
    for row in rows:
        for t,x in enumerate(ownership(row,u)):H[labels.index(x),t]+=1
    return H

def mask_check(s,h,k):
    expected=sorted(sorted(range(len(h)),key=lambda p:(-int(h[p]),p))[:k])
    assert s['histogram']==h.tolist() and s['mask']==expected
    assert s['error']==int(h.sum()-h[expected].sum())

def trace(r,H,restarts,iterations,seed,rolling):
    m=len(H);k=r['cap'];B=tensor(H,r['cycle_lengths'])
    assert sum(r['cycle_lengths'])==m and r['cycle_lengths']==sorted(r['cycle_lengths'])
    assert r['status']=='FINISHED' and r['seed']==seed and r['table_sha256']==digest(H.tolist())
    assert len(r['states'])==restarts*iterations and len(r['starts'])==restarts
    for rr in range(restarts):
        mask=sorted(random.Random(seed+1000*rr).sample(range(m),k));assert r['starts'][rr]==mask
        previous=None
        for it in range(iterations):
            s=r['states'][rr*iterations+it];assert s['restart']==rr and s['iteration']==it and s['mask_before']==mask
            C=costs(B,mask);assert s['cost_sha256']==digest(C.tolist())
            value,receipt=dual(C,s['q']);rolling.update(receipt.encode())
            assert s['assignment_error']==value and (previous is None or value<=previous)
            h=hist(B,s['q']);mask_check(s,h,k);assert s['error']<=value
            mask=s['mask'];previous=s['error']
    assert r['selected']==min(range(len(r['states'])),key=lambda j:(r['states'][j]['error'],j))
    return B

def diagnosis(rows,u,labels,q,mask,lengths,replay=False):
    # Direct occurrence decoding with modular cycle coordinates, no subtraction of tables.
    image=slots(lengths,max(len(r)-1 for r in rows));R=image[1].tolist();G=[q.index(R[q[x]]) for x in range(82)]
    errors=hits=total=0;required=set();bodycells=0
    C=[u]+[labels[q.index(p)] for p in range(82)]
    for row in rows:
        selected=[];cut=2*len(row)//3-1
        for t,x in enumerate(ownership(row,u)):
            p=int(image[t,q[labels.index(x)]]);selected.append(p)
            if t<cut:errors+=p not in mask;required.add(p)
            else:hits+=p in mask;total+=1
        if replay:assert physical(C,R,row[0],selected)==row;bodycells+=len(selected)
    return {'prefix_errors':errors,'required_prefix_support':len(required),'suffix_admitted':hits,'suffix_total':total,
            'g':G,'key_sha256':digest([u,labels,q,mask,lengths])},bodycells

def preflight(report,rolling):
    pre=json.loads((P/'preflight.json').read_text());assert sha(P/'preflight.json')==report['preflight_sha256']
    assert report=={'assignment_matrices':32,'cost_histogram_fixtures':48,'tiny_traces':16,'tiny_assignments':160,'preflight_sha256':sha(P/'preflight.json')}
    rng=random.Random(209800)
    for i,(C,q,value) in enumerate(pre['matrices']):
        m=2+i%5;assert C==[[rng.randrange(21) for _ in range(m)] for _ in range(m)]
        assert value==min(sum(C[x][p[x]] for x in range(m)) for p in itertools.permutations(range(m)))
        val,rec=dual(np.array(C,dtype=np.int64),q);assert val==value;rolling.update(rec.encode())
    rng=random.Random(209900)
    for i,(R,H,mask,q,C,h) in enumerate(pre['cost_fixtures']):
        m=2+i%5;rr=list(range(m));rng.shuffle(rr);hh=[[rng.randrange(3) for _ in range(7)] for _ in range(m)]
        k=(m+2)//3;mm=sorted(rng.sample(range(m),k));qq=list(range(m));rng.shuffle(qq)
        assert (R,H,mask,q)==(rr,hh,mm,qq)
        # This fixture's R is not canonical; directly repeat each slot, build literal counts.
        b=np.zeros((m,m,m),dtype=np.int64)
        for x in range(m):
            for p in range(m):
                cur=p
                for t in range(7):b[x,p,cur]+=H[x][t];cur=R[cur]
        assert C==costs(b,mask).tolist() and h==hist(b,q).tolist()
        chosen=sorted(sorted(range(m),key=lambda p:(-h[p],p))[:k])
        assert sum(h[p] for p in chosen)==max(sum(h[p] for p in s) for s in itertools.combinations(range(m),k))
    rng=random.Random(209950)
    for i,v in enumerate(pre['traces']):
        m=2+i%5;R=list(range(m));rng.shuffle(R);lengths=[len(c) for c in parts(R)]
        H=[[rng.randrange(3) for _ in range(7)] for _ in range(m)]
        assert v['H']==H and v['fit']['cycle_lengths']==lengths
        trace(v['fit'],np.array(H,dtype=np.int64),2,5,209951+i,rolling)

def inputs_check(inp):
    corpus=json.loads((ROOT/'data/corpus.json').read_text())
    assert inp['lengths']==[len(corpus['full'][n]) for n in corpus['names']] and sum(inp['lengths'])==1036
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for p,h in inp['bindings'].items():assert sha(ROOT/p)==h
    deps=inp['dependencies'];assert deps['numpy_version']==np.__version__ and deps['scipy_version']=='1.18.1'
    assert deps['numpy_core_sha256']==sha(np._core._multiarray_umath.__file__)
    # Locate the pinned assignment binary without importing SciPy.
    scipy_root=Path(np.__file__).parents[1]/'scipy'/'optimize'
    bins=list(scipy_root.glob('_lsap*.pyd'));assert len(bins)==1 and sha(bins[0])==deps['scipy_lsap_sha256']
    assert len(inp['sources'])==2 and len(inp['jobs'])==6;body=0
    for j,src in enumerate(inp['sources']):
        rng=random.Random(209001+j);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];sels=[]
        for n in inp['lengths']:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));sels.append(ss);body+=len(ss)
        assert src['seed']==209001+j and src['C']==C and src['R']==R and src['S']==S and src['rows']==rows and src['selected']==sels
        assert src['key_sha256']==digest([C,R,S])
        cs=parts(R);lens=[len(c) for c in cs];flat=list(itertools.chain.from_iterable(cs));u=C[0];labels=sorted(set(range(83))-{u})
        q=[flat.index(C.index(x)-1) for x in labels];mask=sorted(flat.index(s) for s in S)
        assert src['u']==u and src['cycle_lengths']==lens and src['true_q']==q and src['true_mask']==mask
        expected,_=diagnosis(rows,u,labels,q,mask,lens,True);assert src['truth']==expected and expected['prefix_errors']==0 and expected['suffix_admitted']==348
        pi=list(range(83));random.Random(209101+j).shuffle(pi);assert src['pi']==pi
        a,b,c=inp['jobs'][3*j:3*j+3]
        assert a==dict(name=f'source{j}',pair=j,kind='source',u=u,labels=labels,rows=rows,cycle_lengths=lens)
        gr=[[pi[x] for x in raw] for raw in rows]
        assert b==dict(name=f'global{j}',pair=j,kind='global',u=pi[u],labels=[pi[x] for x in labels],rows=gr,cycle_lengths=lens)
        rng=random.Random(209201+j);controls=[]
        for raw in rows:
            ss=ownership(raw,u);cut=2*len(raw)//3-1;p=ss[:cut];s=ss[cut:];rng.shuffle(p);rng.shuffle(s)
            control=inverse(p+s,u,raw[0]);assert ownership(control,u)==p+s;controls.append(control)
        assert c==dict(name=f'control{j}',pair=j,kind='split_token_shuffle',u=u,labels=labels,rows=controls,cycle_lengths=lens)
    return body

def main():
    inp=json.loads((P/'inputs.json').read_text());report=json.loads((P/'report.json').read_text());rolling=hashlib.sha256()
    assert report['inputs_sha256']==sha(P/'inputs.json') and report['bindings']==inp['bindings']
    assert report['status']=='COMPLETE_N209_ORACLE_CYCLE_PARTITION' and report['actual_fits']==0
    assert (report['full_corpus_cells'],report['body_prefix_cells'],report['suffix_cells_unused_in_fit'])==(1036,679,348)
    preflight(report['preflight'],rolling);known=inputs_check(inp);results=[];summary=[];cells=0;first=None
    for job,meta in zip(inp['jobs'],report['jobs']):
        assert meta['name']==job['name'] and meta['path']==job['name']+'.json' and meta['sha256']==sha(P/meta['path'])
        r=json.loads((P/meta['path']).read_text());assert r['name']==job['name'] and r['kind']==job['kind']
        prefix=[row[:2*len(row)//3] for row in job['rows']];H=table(prefix,job['u'],job['labels'])
        assert int(H.sum())==679 and r['cap']==30 and r['cycle_lengths']==job['cycle_lengths'] and r['seconds']<120
        B=trace(r,H,8,50,209501+job['pair'],rolling);s=r['states'][r['selected']]
        expected,n=diagnosis(job['rows'],job['u'],job['labels'],s['q'],s['mask'],job['cycle_lengths'],True);cells+=n
        assert r['diagnosis']==expected and expected['prefix_errors']==s['error']
        gate=job['kind']!='split_token_shuffle' and s['error']==0 and expected['suffix_admitted']==348
        assert r['gate_passed']==meta['gate_passed']==gate
        if job['kind']!='split_token_shuffle':
            truth=inp['sources'][job['pair']]['truth'];post={'prefix_errors':0,'suffix_admitted':348,'G_edge_agreement':sum(x==y for x,y in zip(expected['g'],truth['g']))}
            assert r['postfit_truth']==post
        summary.append({'name':job['name'],'prefix_errors':s['error'],'prefix_support':expected['required_prefix_support'],
                        'suffix_admitted':expected['suffix_admitted'],'assignments':len(r['states']),'seconds':r['seconds'],'gate_passed':gate})
        results.append(r)
        if first is None:first=(r,B,job)
        print('Audited',job['name'],len(r['states']),'assignments',flush=True)
    assert len(results)==6 and report['assignments']==sum(len(r['states']) for r in results)==2400
    for j in [0,1]:
        a,b=results[3*j:3*j+2]
        for field in ['states','selected','starts','status','table_sha256','postfit_truth']:assert a[field]==b[field]
    assert report['source_gate_passed']==all(r['gate_passed'] for r in results if r['kind']!='split_token_shuffle')
    r,B,job=first;s=r['states'][r['selected']];damages=0
    C=costs(B,s['mask_before']);badq=[0]*82
    try:dual(C,badq)
    except AssertionError:damages+=1
    else:raise AssertionError('bad assignment accepted')
    for field in ['mask','error']:
        bad=copy.deepcopy(s)
        if field=='mask':bad[field]=[]
        else:bad[field]+=1
        try:mask_check(bad,hist(B,s['q']),30)
        except AssertionError:damages+=1
        else:raise AssertionError('bad mask/error accepted')
    bad=copy.deepcopy(r['diagnosis']);bad['suffix_admitted']+=1
    try:assert bad==diagnosis(job['rows'],job['u'],job['labels'],s['q'],s['mask'],job['cycle_lengths'])[0]
    except AssertionError:damages+=1
    else:raise AssertionError('bad suffix accepted')
    out={'status':'PASS_ORACLE_CYCLE_ASSIGNMENT_AUDIT','source_gate_passed':report['source_gate_passed'],
         'preflight_ordering_limitation':'Producer generated16tinytraces and checked descent before fits; their full optimality/mask/selection audit was first performed here AFTER full fits. This falls short of the frozen preflight ordering; no gate rescue or rerun.',
         'known_physical_body_cells':known,'selected_full_body_cells_decoded':cells,'full_assignment_iterations':2400,
         'tiny_assignment_iterations':160,'tiny_assignment_matrices':32,'tiny_cost_fixtures':48,
         'integer_dual_receipt_sha256':rolling.hexdigest(),'summaries':summary,'damage_cases':damages,'actual_fits':0,
         'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(Path(__file__)),
         'scope':'Supplied TRUEu and TRUEcyclelengths; every fixed-mask assignment optimal, alternating method not globally optimal; no historical key/plaintext/language/model exclusion/solution.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
