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
    b=0;previous=None
    for c,n in enumerate(job['lengths']):
        F=lambda x:1+m*m+m+c*(m+1)+x
        out.extend([['clause',[-F(0)]],['clause',[F(m)]]])
        for x in range(m):
            v=1+x*m+b
            out.extend([['clause',[-F(x),F(x+1)]],['clause',[-v,F(x+1)]],['clause',[F(x),v,-F(x+1)]]])
        for x in range(m):
            for p in range(b+1,b+n):out.append(['clause',[-(1+x*m+p),F(x)]])
        if previous is not None and previous[1]==n:
            for x in range(m):out.append(['clause',[-(1+x*m+b),1+m*m+m+previous[0]*(m+1)+x]])
        previous=(c,n);b+=n
    return out

def metadata(j):
    h=hashlib.sha256();fs=formula(j)
    for f in fs:h.update(json.dumps(f,separators=(',',':')).encode()+b'\n')
    primary=j['m']**2+j['m'];aux=len(j['lengths'])*(j['m']+1)
    return dict(variables=primary+aux,primary_variables=primary,auxiliary_variables=aux,
                clauses=sum(f[0]=='clause' for f in fs),cards=sum(f[0]=='card' for f in fs),formula_sha256=h.hexdigest())

def auxiliary(j,positive):
    m=j['m'];b=0;out=set()
    for c,n in enumerate(j['lengths']):
        seen=False
        for x in range(m+1):
            if seen:out.add(1+m*m+m+c*(m+1)+x)
            if x<m and 1+x*m+b in positive:seen=True
        b+=n
    return out

def canonical_ok(lengths,q):
    b=0;last={}
    for n in lengths:
        least=min(x for x,p in enumerate(q) if b<=p<b+n)
        if q[least]!=b or (n in last and last[n]>=least):return False
        last[n]=least;b+=n
    return True

def canonical_key(lengths,q,S):
    inverse=[q.index(p) for p in range(len(q))];words=[];b=0
    for n in lengths:
        word=inverse[b:b+n];j=word.index(min(word));word=word[j:]+word[:j];words.append((n,word));b+=n
    words.sort(key=lambda v:(v[0],v[1][0]));flat=[x for n,w in words for x in w]
    qq=[flat.index(x) for x in range(len(q))];h=[qq[inverse[p]] for p in range(len(q))]
    return h,qq,sorted(h[p] for p in S)

def holds(frames,positive):
    for f in frames:
        truth=[(abs(v) in positive)==(v>0) for v in f[1]]
        if (not any(truth)) if f[0]=='clause' else sum(truth)>f[2]:return False
    return True

def witness(j,q,S):
    m=j['m'];assert sorted(q)==list(range(m)) and S==sorted(set(S)) and len(S)<=j['cap'] and set(S)<=set(range(m))
    assert all(image(j['lengths'],t,q[x]) in S for t,x in j['events'])
    assert canonical_ok(j['lengths'],q)
    pos={1+x*m+p for x,p in enumerate(q)}|{1+m*m+p for p in S}
    assert holds(formula(j),pos|auxiliary(j,pos))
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
    old=P.parent/'iv_cycle_joint_stable'
    assert sha(P/'base.py')==sha(old/'model.py') and sha(P/'process.py')==sha(old/'process.py')
    before=(old/'worker.py').read_text()
    line="            out['positive_primary']=[v for v in sorted(positive) if v<=m*m+m]"
    after=line+"\n            out['positive_auxiliary']=[v for v in sorted(positive) if m*m+m<v<=meta['variables']]"
    assert (P/'worker.py').read_text()==before.replace(line,after)
    previous=json.loads((old/'inputs.json').read_text())
    assert sorted(src['runtime'].values())==sorted(previous['runtime'].values())
    assert json.loads((old/'report.json').read_text())['status']=='COMPLETE_N213_JOINT_CYCLE_ORACLE'.replace('213','211')
    for p,h in src['gauge_prior_bindings'].items():assert sha(ROOT/p)==h
    g=P.parent/'iv_cycle_gauge';ga=json.loads((g/'audit.json').read_text());gr=json.loads((g/'report.json').read_text())
    assert ga['status']=='PASS_CYCLE_GAUGE_AUDIT' and ga['cases']==28962 and ga['report_sha256']==sha(g/'report.json')
    assert ga['checker_sha256']==sha(g/'check.py') and ga['receipt_sha256']==gr['receipt_sha256']
    for p,h in src['bindings'].items():assert sha(ROOT/p)==h
    assert src['process_copy_source_sha256']==sha(P/'process.py')==sha(ROOT/'experiments/iv_native_cardinality/process.py')
    corpus=json.loads((ROOT/'data/corpus.json').read_text());assert src['lengths']==[len(corpus['full'][n]) for n in corpus['names']]
    assert sum(src['lengths'])==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for name,meta in src['jobs'].items():assert meta['path']=='jobs/'+name+'.json' and meta['sha256']==sha(P/meta['path'])
    batch=json.loads((P/src['jobs']['batch']['path']).read_text());assert len(batch['tiny'])==32
    rng=random.Random(213800);expected_tiny=[]
    for i in range(32):
        m=2+i%3;R=list(range(m));rng.shuffle(R);lengths=sorted(len(c) for c in cycles(R));cap=1+(i//3)%(m-1)
        if i%2==0:
            q=list(range(m));rng.shuffle(q);S=set(rng.sample(range(m),cap))
            ev=sorted({(t,x) for t in range(5) for x in range(m) if image(lengths,t,q[x]) in S and rng.randrange(2)})
        else:ev=[(t,x) for t in range(5) for x in range(m) if rng.randrange(3)==0]
        expected_tiny.append(dict(mode='cipher',m=m,lengths=lengths,cap=cap,events=[list(e) for e in ev]))
    assert batch['tiny']==expected_tiny
    rng=random.Random(213900);expected_bool=[];expected_cards=[]
    for i in range(64):
        n=3+i%5;expected_bool.append([[rng.choice([-1,1])*rng.randrange(1,n+1) for _ in range(1+rng.randrange(3))] for _ in range(4+i%9)])
    for i in range(128):
        n=1+i%7;expected_cards.append(dict(bits=[rng.randrange(2) for _ in range(n)],lits=[rng.choice([-1,1])*(j+1) for j in range(n)],bound=rng.randrange(n+1)))
    assert batch['booleans']==expected_bool and batch['cards']==expected_cards
    truths=[oracle(j) for j in batch['tiny']];assert truths==src['tiny_oracles']
    primary=auxassignments=0
    for a,b,c in itertools.product([False,True],repeat=3):
        cnf=(not a or c) and (not b or c) and (a or b or not c)
        assert cnf==(c==(a or b))
    for j in batch['tiny']:
        m=j['m']
        if m>3:continue
        fs=formula(j)
        for bits in range(1<<(m*m+m)):
            pos={v+1 for v in range(m*m+m) if bits>>v&1};rows=[[p for p in range(m) if 1+x*m+p in pos] for x in range(m)]
            S={p for p in range(m) if 1+m*m+p in pos};valid=all(len(r)==1 for r in rows)
            if valid:
                q=[r[0] for r in rows];valid=len(set(q))==m and len(S)<=j['cap'] and all(image(j['lengths'],t,q[x]) in S for t,x in j['events'])
                if valid:valid=canonical_ok(j['lengths'],q)
            assert holds(fs,pos|auxiliary(j,pos))==valid;primary+=1
            if m<=2:
                aux_ids=list(range(1+m*m+m,1+metadata(j)['variables']));extensions=0
                for abits in range(1<<len(aux_ids)):
                    aa={v for k,v in enumerate(aux_ids) if abits>>k&1};yes=holds(fs,pos|aa);extensions+=yes;auxassignments+=1
                    if yes:assert aa==auxiliary(j,pos)
                assert extensions==int(valid)
    known=0
    for jj,s in enumerate(src['sources']):
        rng=random.Random(s['seed']);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];selected=[]
        for n in src['lengths']:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(n-1)];rows.append(physical(C,R,h,ss));selected.append(ss);known+=len(ss)
        assert s['C']==C and s['R']==R and s['S']==S and s['rows']==rows and s['selected']==selected and s['key_sha256']==digest([C,R,S])
        cs=cycles(R);lengths=[len(c) for c in cs];flat=list(itertools.chain.from_iterable(cs));u=C[0];labels=sorted(set(range(83))-{u})
        rawq=[flat.index(C.index(x)-1) for x in labels];rawmask=sorted(flat.index(p) for p in S)
        h,q,mask=canonical_key(lengths,rawq,rawmask)
        assert s['raw_q']==rawq and s['raw_mask']==rawmask and s['slot_gauge']==h
        assert s['normalized_key_sha256']==digest([u,lengths,q,mask])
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
    return dict(tiny_oracles=32,tiny_SAT=sum(truths),primary_assignments=primary,auxiliary_assignments=auxassignments,
                local_OR_truth_cases=8,known_physical_body_cells=known)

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
    if r['status']=='SAT':
        assert r['positive_primary']==witness(j,r['q'],r['S'])
        assert r['positive_auxiliary']==sorted(auxiliary(j,set(r['positive_primary'])))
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

def payload_check(v,j):
    ev=sorted({(t,v['labels'].index(x)) for r in v['rows'] for t,x in enumerate(ownership(r[:2*len(r)//3],v['u']))})
    assert j==dict(mode='cipher',m=82,lengths=v['cycle_lengths'],cap=30,events=[list(e) for e in ev])

def diagnostic(v,key):
    good=total=prefix=0;first=None;u=v['u'];labels=v['labels'];q=key['q'];S=key['S'];lengths=v['cycle_lengths']
    C=[u]+[labels[q.index(p)] for p in range(82)];R=[image(lengths,1,p) for p in range(82)]
    for i,row in enumerate(v['rows']):
        chosen=[];cut=2*len(row)//3-1
        for t,x in enumerate(ownership(row,u)):
            p=image(lengths,t,q[labels.index(x)]);chosen.append(p)
            if t<cut:assert p in S;prefix+=1
            else:
                yes=p in S;good+=yes;total+=1
                if not yes and first is None:first=[i,t+1]
        # Physical prefix replay under the actual selected support is mandatory.
        end=2*len(row)//3;assert physical(C,R,row[0],chosen[:end-1])==row[:end]
    assert prefix==679 and total==348
    return dict(suffix_admitted=good,suffix_total=total,first_failure_panel_fullpos=first)

def damage_checks(src):
    rr=json.loads((P/'runtime_report.json').read_text());batch=json.loads((P/'batch.result.json').read_text())
    jobs=json.loads((P/src['jobs']['batch']['path']).read_text())['tiny'];idx=next(i for i,r in enumerate(batch['tiny']) if r['status']=='SAT')
    j=jobs[idx];r=batch['tiny'][idx];damage=0
    bad=copy.deepcopy(r);bad['formula_sha256']='0'*64
    try:native_result(j,bad)
    except AssertionError:damage+=1
    else:raise AssertionError('bad formula accepted')
    bad=copy.deepcopy(r);bad['q']=[0]*j['m']
    try:native_result(j,bad)
    except AssertionError:damage+=1
    else:raise AssertionError('bad key accepted')
    bad=copy.deepcopy(r);bad['positive_auxiliary']=[]
    try:native_result(j,bad)
    except AssertionError:damage+=1
    else:raise AssertionError('bad auxiliary bits accepted')
    v=src['views'][0];j=json.loads((P/src['jobs'][v['name']]['path']).read_text());j['cap']=29
    try:payload_check(v,j)
    except AssertionError:damage+=1
    else:raise AssertionError('bad worker payload accepted')
    bad=copy.deepcopy(next(x for x in rr['records'] if x['name']=='spin'));bad['killed']=False
    try:process_check(bad,src)
    except AssertionError:damage+=1
    else:raise AssertionError('bad timeout receipt accepted')
    s=src['sources'][0];key=dict(q=s['true_q'],S=s['true_mask']);good=diagnostic(v,key);bad=copy.deepcopy(good);bad['suffix_admitted']-=1
    try:assert bad==diagnostic(v,key)
    except AssertionError:damage+=1
    else:raise AssertionError('bad supplied-key suffix diagnostic accepted')
    return damage

def main():
    src=json.loads((P/'inputs.json').read_text());counts=encoding_checks(src);mode=sys.argv[1]
    if mode=='--launch-failure':
        missing=next(iter(src['runtime']));assert not Path(missing).exists()
        assert not (P/'runtime_report.json').exists() and not list(P.glob('*.stdout')) and not list(P.glob('*.result.json'))
        for path,h in list(src['runtime'].items())[1:]:assert sha(path)==h
        out=dict(status='PASS_N213_ENCODING_AUDIT_PRELAUNCH_FAILURE',**counts,native_calls=0,full_fits=0,missing_runtime_path=missing,
                 inputs_sha256=sha(P/'inputs.json'),checker_sha256=sha(Path(__file__)),scope='Correctly encoded supplied-partition formulation; native runtime never launched; no key-recovery/model-exclusion claim.')
        (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    runtime_checks(src)
    for path,h in src['runtime'].items():assert sha(path)==h
    if mode=='--preflight':
        damages=damage_checks(src)
        paths=['check.py']
        bindings={**src['bindings'],**{str((P/p).relative_to(ROOT)).replace('\\','/'):sha(P/p) for p in paths}}
        out=dict(status='PASS_N213_PREFLIGHT',**counts,native_boolean_cases=64,native_card_cases=128,native_tiny_cases=32,
                 damage_cases=damages,suffix_damage_fixture='SUPPLIED_SOURCE_KEY_NOT_NATIVE_FULL_CANDIDATE',
                 inputs_sha256=sha(P/'inputs.json'),runtime_report_sha256=sha(P/'runtime_report.json'),bindings=bindings)
        (P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='bindings'}));return
    assert mode=='--final'
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text())
    assert report['status']=='COMPLETE_N213_JOINT_CYCLE_ORACLE' and report['inputs_sha256']==sha(P/'inputs.json') and report['actual_fits']==0
    assert report['preflight_audit_sha256']==sha(P/'preflight_audit.json') and pre['status']=='PASS_N213_PREFLIGHT'
    assert pre['inputs_sha256']==sha(P/'inputs.json') and pre['runtime_report_sha256']==sha(P/'runtime_report.json')
    for path,h in pre['bindings'].items():assert sha(ROOT/path)==h
    nativeviews=[v for v in src['views'] if v['kind']!='global']
    assert len(report['records'])==len(nativeviews)==4 and len(src['views'])==6
    summary=[];positives={};contradictions=0
    for v,rec in zip(nativeviews,report['records']):
        assert rec['name']==v['name'] and rec['requested_seconds']==120
        # This proves the independent preflight receipt existed before each worker launch.
        assert (P/'preflight_audit.json').stat().st_mtime<=(P/rec['stdout']).stat().st_mtime
        j=json.loads((P/src['jobs'][v['name']]['path']).read_text());payload_check(v,j)
        events,r=process_check(rec,src);entered=sum(e['event']=='SOLVE_ENTER' for e in events);returned=sum(e['event']=='SOLVE_RETURN' for e in events)
        assert entered<=1 and returned<=entered
        meta=metadata(j);ready=[e for e in events if e['event']=='FORMULA_DONE']
        if ready:assert len(ready)==1 and all(ready[0][k]==val for k,val in meta.items())
        status=None if r is None else r['status'];assert rec['worker_result_status']==status
        diag=None;keyhash=None
        if r is not None:
            assert entered==returned==1;native_result(j,r)
            if status=='SAT':
                diag=diagnostic(v,r);assert rec['frozen_diagnostic']==diag
                positives[v['name']]=(r['q'],r['S']);keyhash=digest([v['u'],v['labels'],r['q'],r['S'],v['cycle_lengths']])
            elif v['kind']!='control':contradictions+=1
        gate=v['kind']!='control' and status=='SAT' and diag['suffix_admitted']==348
        assert rec['gate_passed']==gate
        summary.append(dict(name=v['name'],process_status=rec['status'],result_status=status,query_entered=entered,query_returned=returned,
                            elapsed=rec['elapsed'],formula=meta,frozen_diagnostic=diag,frozen_key_sha256=keyhash,gate_passed=gate,
                            stats=r['stats'] if r else 'UNAVAILABLE'))
    for j in range(2):
        a,b=f'source{j}',f'global{j}'
        assert src['jobs'][a]['sha256']==src['jobs'][b]['sha256']
        assert not (P/(b+'.stdout')).exists() and not (P/(b+'.result.json')).exists()
        entry=report['global_transports'][j];assert entry['name']==b and entry['source']==a
        if a in positives:
            v=next(v for v in src['views'] if v['name']==b);key=dict(q=positives[a][0],S=positives[a][1]);diag=diagnostic(v,key)
            source_rec=next(r for r in report['records'] if r['name']==a)
            assert entry==dict(name=b,source=a,status='TRANSPORTED_KEY_CHECK',source_result_sha256=source_rec['result_sha256'],frozen_diagnostic=diag)
        else:assert entry==dict(name=b,source=a,status='UNRUN_NO_SOURCE_WITNESS')
    assert report['source_gate_passed']==all(x['gate_passed'] for x in summary if not x['name'].startswith('control'))
    out=dict(status='PASS_N213_JOINT_CYCLE_AUDIT',**counts,source_gate_passed=report['source_gate_passed'],source_native_unverified_contradictions=contradictions,
             full_SAT_prefix_witnesses=len(positives),full_job_summaries=summary,global_transports=report['global_transports'],damage_cases=damage_checks(src),actual_fits=0,
             preflight_audit_sha256=sha(P/'preflight_audit.json'),report_sha256=sha(P/'report.json'),inputs_sha256=sha(P/'inputs.json'),checker_sha256=sha(Path(__file__)),
             scope='Only supplied TRUEtop and TRUEcyclelengths diagnostic; full false results UNVERIFIED and timeouts UNKNOWN; no historical key/plaintext/language/model exclusion/solution.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
