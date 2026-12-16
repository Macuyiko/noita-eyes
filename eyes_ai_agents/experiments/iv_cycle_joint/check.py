"""Independent joint-placement audit. No model, producer or native imports."""
import copy,hashlib,itertools,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def image(lengths,t,p):
    start=0
    for size in lengths:
        if p<start+size:return start+(p-start+t)%size
        start+=size
    raise AssertionError('bad slot')

def formula(job):
    m=job['m'];out=[]
    for x in range(m):
        row=list(range(1+x*m,1+(x+1)*m));out.extend([['clause',row],['card',row,1]])
    for p in range(m):
        col=list(range(1+p,1+m*m,m));out.extend([['clause',col],['card',col,1]])
    out.append(['card',list(range(1+m*m,1+m*m+m)),job['cap']])
    for x in range(m):
        for p in range(m):
            needed={image(job['lengths'],t,p) for t,y in job['events'] if y==x}
            out.extend(['clause',[-(1+x*m+p),1+m*m+y]] for y in sorted(needed))
    return out

def metadata(j):
    h=hashlib.sha256();fs=formula(j)
    for f in fs:h.update(json.dumps(f,separators=(',',':')).encode()+b'\n')
    return dict(variables=j['m']**2+j['m'],clauses=sum(f[0]=='clause' for f in fs),cards=sum(f[0]=='card' for f in fs),formula_sha256=h.hexdigest())

def holds(frames,positive):
    for f in frames:
        truth=[(abs(v) in positive)==(v>0) for v in f[1]]
        if (not any(truth)) if f[0]=='clause' else sum(truth)>f[2]:return False
    return True

def witness(j,q,S):
    m=j['m'];assert sorted(q)==list(range(m)) and S==sorted(set(S)) and len(S)<=j['cap'] and set(S)<=set(range(m))
    assert all(image(j['lengths'],t,q[x]) in S for t,x in j['events'])
    pos={1+x*m+p for x,p in enumerate(q)}|{1+m*m+p for p in S}
    assert holds(formula(j),pos)
    return sorted(pos)

def oracle(j):
    return any(len({image(j['lengths'],t,q[x]) for t,x in j['events']})<=j['cap'] for q in itertools.permutations(range(j['m'])))

def ownership(raw,u):
    labels=[x for x in range(83) if x!=u];D=[u]+labels;p=D.index(raw[0]);D[0],D[p]=D[p],D[0];out=[]
    for c in raw[1:]:
        p=D.index(c);assert p>0;out.append(labels[p-1]);D[0],D[p]=D[p],D[0]
    return out

def inverse(ss,u,h):
    labels=[x for x in range(83) if x!=u];D=[u]+labels;p=D.index(h);D[0],D[p]=D[p],D[0];row=[h]
    for x in ss:
        p=labels.index(x)+1;row.append(D[p]);D[0],D[p]=D[p],D[0]
    return row

def physical(C,R,h,ss):
    pos=[C.index(c) for c in range(83)];p=pos[h];pos=[p if v==0 else 0 if v==p else v for v in pos];out=[h]
    for s in ss:
        p=s+1;out.append(pos.index(p));pos=[p if v==0 else 0 if v==p else v for v in pos]
        pos=[0 if v==0 else 1+R[v-1] for v in pos]
    return out

def cycles(R):
    unseen=set(range(len(R)));out=[]
    while unseen:
        c=[];p=min(unseen)
        while p in unseen:unseen.remove(p);c.append(p);p=R[p]
        assert p==c[0];out.append(c)
    return sorted(out,key=lambda c:(len(c),c[0]))

def encoding_checks(src):
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    assert src['process_copy_source_sha256']==sha(P/'process.py')==sha(ROOT/'experiments/iv_native_cardinality/process.py')
    corpus=json.loads((ROOT/'data/corpus.json').read_text());assert src['lengths']==[len(corpus['full'][n]) for n in corpus['names']]
    assert sum(src['lengths'])==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for name,meta in src['jobs'].items():assert meta['path']=='jobs/'+name+'.json' and meta['sha256']==sha(P/meta['path'])
    batch=json.loads((P/src['jobs']['batch']['path']).read_text());assert len(batch['tiny'])==32
    truths=[oracle(j) for j in batch['tiny']];assert truths==src['tiny_oracles']
    primary=0
    for j in batch['tiny']:
        m=j['m']
        if m>3:continue
        fs=formula(j)
        for bits in range(1<<(m*m+m)):
            pos={v+1 for v in range(m*m+m) if bits>>v&1};rows=[[p for p in range(m) if 1+x*m+p in pos] for x in range(m)]
            S={p for p in range(m) if 1+m*m+p in pos};valid=all(len(r)==1 for r in rows)
            if valid:
                q=[r[0] for r in rows];valid=len(set(q))==m and len(S)<=j['cap'] and all(image(j['lengths'],t,q[x]) in S for t,x in j['events'])
            assert holds(fs,pos)==valid;primary+=1
    known=0
    for jj,s in enumerate(src['sources']):
        rng=random.Random(s['seed']);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];selected=[]
        for n in src['lengths']:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));selected.append(ss);known+=len(ss)
        assert s['C']==C and s['R']==R and s['S']==S and s['rows']==rows and s['selected']==selected and s['key_sha256']==digest([C,R,S])
        cs=cycles(R);lengths=[len(c) for c in cs];flat=list(itertools.chain.from_iterable(cs));u=C[0];labels=sorted(set(range(83))-{u})
        q=[flat.index(C.index(x)-1) for x in labels];mask=sorted(flat.index(p) for p in S)
        assert s['u']==u and s['labels']==labels and s['true_q']==q and s['true_mask']==mask and s['cycle_lengths']==lengths
        pi=list(range(83));random.Random(s['seed']+100).shuffle(pi);assert s['pi']==pi
        originals,globalview,controlview=src['views'][3*jj:3*jj+3]
        assert originals['rows']==rows and originals['u']==u and originals['labels']==labels
        assert globalview['rows']==[[pi[c] for c in r] for r in rows] and globalview['u']==pi[u] and globalview['labels']==[pi[x] for x in labels]
        rng=random.Random(s['seed']+200);cr=[]
        for r in rows:
            ss=ownership(r,u);cut=2*len(r)//3-1;p=ss[:cut];tail=ss[cut:];rng.shuffle(p);rng.shuffle(tail);cr.append(inverse(p+tail,u,r[0]))
        assert controlview['rows']==cr and controlview['u']==u and controlview['labels']==labels
        for v in [originals,globalview,controlview]:
            job=json.loads((P/src['jobs'][v['name']]['path']).read_text())
            ev=sorted({(t,v['labels'].index(x)) for r in v['rows'] for t,x in enumerate(ownership(r[:2*len(r)//3],v['u']))})
            assert job==dict(mode='cipher',m=82,lengths=lengths,cap=30,events=[list(e) for e in ev])
            assert metadata(job)==src['formula_metadata'][v['name']]
            if v['kind']!='control':witness(job,q,mask)
    return dict(tiny_oracles=32,tiny_SAT=sum(truths),primary_assignments=primary,known_physical_body_cells=known)

def bool_oracle(C):
    n=max(abs(v) for row in C for v in row)
    return any(all(any(bool(bits>>(abs(v)-1)&1)==(v>0) for v in row) for row in C) for bits in range(1<<n))

def process_check(rec,src):
    name=rec['name'];runtime=next(iter(src['runtime']));meta=src['jobs'][name]
    assert rec['command']==[runtime,'-B',str(P/'worker.py'),str(P/meta['path']),str(P/(name+'.result.json'))]
    if rec['status']=='UNKNOWN_ZERO_BUDGET':assert rec['requested_seconds']==0 and not rec['launched'] and not rec['reaped'];return [],None
    assert rec['launched'] and rec['reaped'] and rec['pid']>0 and rec['elapsed']>=0
    assert abs(rec['elapsed']-(rec['end_monotonic']-rec['start_monotonic']))<1e-6
    assert abs(rec['communicate_timeout']-max(0,rec['requested_seconds']-(rec['after_launch_monotonic']-rec['start_monotonic'])))<1e-6
    for stream in ['stdout','stderr']:assert rec[stream]==name+'.'+stream and rec[stream+'_sha256']==sha(P/rec[stream])
    assert not (P/rec['stderr']).read_text().strip()
    events=[json.loads(l) for l in (P/rec['stdout']).read_text().splitlines()]
    assert events[0]['event']=='WORKER_ENTER' and events[0]['job_sha256']==meta['sha256'] and events[0]['runtime']==src['runtime'] and events[0]['pysat']=='1.9.dev17'
    if rec['status']=='UNKNOWN_TIMEOUT':assert rec['killed'] and rec['returncode']!=0 and rec['elapsed']>=rec['requested_seconds'] and not (P/(name+'.result.json')).exists();return events,None
    assert rec['status']=='PROCESS_EXIT0' and rec['returncode']==0 and not rec['killed']
    path=P/(name+'.result.json');assert rec['result_sha256']==sha(path) and events[-1]['event']=='END' and events[-1]['result_sha256']==sha(path)
    return events,json.loads(path.read_text())

def native_result(j,r):
    assert all(r[k]==v for k,v in metadata(j).items())
    if r['status']=='SAT':assert r['positive_primary']==witness(j,r['q'],r['S'])
    else:assert r['status']=='UNSAT_UNVERIFIED'

def runtime_checks(src):
    rr=json.loads((P/'runtime_report.json').read_text());assert rr['inputs_sha256']==sha(P/'inputs.json')
    assert [r['name'] for r in rr['records']]==['zero','spin','php','batch']
    for rec in rr['records']:
        ev,r=process_check(rec,src)
        if rec['name']=='zero':assert rec['status']=='UNKNOWN_ZERO_BUDGET'
        elif rec['name'] in ['spin','php']:
            assert rec['requested_seconds']==1 and rec['status']=='UNKNOWN_TIMEOUT'
            if rec['name']=='php':assert any(e['event']=='SOLVE_ENTER' for e in ev)
        else:
            assert rec['requested_seconds']==30 and r['status']=='BATCH_COMPLETE'
            j=json.loads((P/src['jobs']['batch']['path']).read_text());assert r['booleans']==[bool_oracle(C) for C in j['booleans']]
            assert r['cards']==[sum(f['bits'][abs(v)-1]==(v>0) for v in f['lits'])<=f['bound'] for f in j['cards']]
            assert len(r['tiny'])==32
            for job,result,truth in zip(j['tiny'],r['tiny'],src['tiny_oracles']):native_result(job,result);assert (result['status']=='SAT')==truth

def main():
    src=json.loads((P/'inputs.json').read_text());counts=encoding_checks(src);mode=sys.argv[1]
    if mode=='--launch-failure':
        missing=next(iter(src['runtime']));assert not Path(missing).exists()
        assert not (P/'runtime_report.json').exists() and not list(P.glob('*.stdout')) and not list(P.glob('*.result.json'))
        for path,h in list(src['runtime'].items())[1:]:assert sha(path)==h
        out=dict(status='PASS_N210_ENCODING_AUDIT_PRELAUNCH_FAILURE',**counts,native_calls=0,full_fits=0,missing_runtime_path=missing,
                 inputs_sha256=sha(P/'inputs.json'),checker_sha256=sha(Path(__file__)),scope='Correctly encoded supplied-partition formulation; native runtime never launched; no key-recovery/model-exclusion claim.')
        (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    runtime_checks(src)
    for path,h in src['runtime'].items():assert sha(path)==h
    if mode=='--preflight':
        paths=['check.py']
        bindings={**src['bindings'],**{str((P/p).relative_to(ROOT)).replace('\\','/'):sha(P/p) for p in paths}}
        out=dict(status='PASS_N210_PREFLIGHT',**counts,native_boolean_cases=64,native_card_cases=128,native_tiny_cases=32,
                 inputs_sha256=sha(P/'inputs.json'),runtime_report_sha256=sha(P/'runtime_report.json'),bindings=bindings)
        (P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='bindings'}));return
    assert mode=='--final'
    raise AssertionError('final auditing is not implemented yet; do not admit full fits before adding it')

if __name__=='__main__':main()
