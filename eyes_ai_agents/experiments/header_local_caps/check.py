"""Independent schema/circular/process audit; no producer or native imports."""
import copy,hashlib,itertools,json,random,sys
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def counter(xs,k,top):
    if k>=len(xs):return [],[],top
    if k==0:return [[-x] for x in xs],[],top
    states=[[top+1+i*k+j for j in range(k)] for i in range(len(xs)-1)];top+=(len(xs)-1)*k;out=[]
    for i,row in enumerate(states):
        out.append([-xs[i],row[0]])
        if i>0:
            out.extend([-states[i-1][j],row[j]] for j in range(k));out.extend([-xs[i],-states[i-1][j-1],row[j]] for j in range(1,k))
    out.extend([-xs[i],-states[i-1][-1]] for i in range(1,len(xs)));return out,states,top
def reference(rows,n,cap):
    Q=[[1+c*n+r for r in range(n)] for c in range(n)];U=[n*n+1+s for s in range(n)];B=[[n*n+n+1+m*n+z for z in range(n)] for m in range(len(rows))];top=n*n+n+len(rows)*n;clauses=[];cs=[]
    for inputs in Q+[[Q[c][r] for c in range(n)] for r in range(n)]:
        clauses.append(inputs[:]);out,state,top=counter(inputs,1,top);clauses.extend(out);cs.append((inputs,state))
    out,state,top=counter(U,cap,top);clauses.extend(out);cs.append((U,state))
    for bs in B:
        out,state,top=counter(bs,cap,top);clauses.extend(out);cs.append((bs,state))
    clauses.append([Q[0][0]])
    for m,row in enumerate(rows):
        for rank in range(n):
            for z in range(n):clauses.append([-Q[row[0]][rank],-B[m][z],U[(z-rank)%n]]);clauses.append([-Q[row[0]][rank],B[m][z],-U[(z-rank)%n]])
        for t,c in enumerate(row[1:]):
            clauses.extend([-Q[c][r],B[m][(r-t)%n]] for r in range(n))
    return {'Q':Q,'U':U,'B':B,'counters':cs,'variables':top,'clauses':clauses}
def text(ctx):return ('p cnf %d %d\n'%(ctx['variables'],len(ctx['clauses']))+''.join(' '.join(str(l) for l in c)+' 0\n' for c in ctx['clauses'])).encode()
def truth_assignment(ctx,rows,q,S):
    n=len(q);true={ctx['Q'][c][r] for c,r in enumerate(q)}|{ctx['U'][s] for s in S}
    for row,bs in zip(rows,ctx['B']):true.update(v for z,v in enumerate(bs) if (z-q[row[0]])%n in S)
    for xs,states in ctx['counters']:
        for i,items in enumerate(states):
            count=sum(v in true for v in xs[:i+1]);true.update(v for j,v in enumerate(items) if count>j)
    return true
def oracle(rows,n,cap):
    for tail in itertools.permutations(range(1,n)):
        q=(0,)+tail;support=set()
        for row in rows:
            circle=sorted(range(n),key=lambda c:q[c]);at=circle.index(row[0]);circle=circle[at:]+circle[:at]
            for t,c in enumerate(row[1:]):support.add((circle.index(c)-t)%n)
        if len(support)<=cap:return True
    return False

def process_check(p):
    assert p['reaped'] and p['requested_seconds'] in (.02,90) and p['end_monotonic']>=p['start_monotonic'] and abs(p['seconds_total']-(p['end_monotonic']-p['start_monotonic']))<1e-6
    assert sha(P/p['stdout'])==p['stdout_sha256'] and sha(P/p['stderr'])==p['stderr_sha256'];lines=(P/p['stdout']).read_text().splitlines()
    if lines:assert p['entry']==json.loads(lines[0]) and p['entry']['event']=='SOLVE_ENTER' and p['start_monotonic']<=p['entry']['time']<=p['end_monotonic']
    if p['status']=='UNKNOWN_TIMEOUT':
        assert p['returncode']!=0 and p['kill_reason'] in ('SOLVE_BUDGET','SPAWN_SAFETY')
        if p['kill_reason']=='SOLVE_BUDGET':assert p['end_monotonic']-p['entry']['time']>=p['requested_seconds']
        else:assert p['seconds_total']>=p['requested_seconds']+15
    elif p['status']=='PROCESS_EXIT0':assert p['returncode']==0 and p['kill_reason'] is None
    else:assert p['status']=='UNKNOWN_NONZERO_EXIT' and p['returncode']!=0 and p['kill_reason'] is None
def inputs(s):
    for n,h in s['bindings'].items():assert sha(ROOT/n)==h
    assert (s['n'],s['cap'],s['seconds'])==(83,37,90)
    mapping=json.loads((P/'copy_map.json').read_text())
    for item in mapping['files']:
        assert sha(P/item['name'])==item['result_sha256'] and sha(P.parent/'header_rank_sat'/item['name'])==item['source_sha256']
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(actual.values());assert s['names']==list(actual) and s['lengths']==list(map(len,full)) and sum(s['lengths'])==1036 and s['actual_sha256']==digest(full)
    pre=json.loads((P/'preflight.json').read_text());assert pre['status']=='PASS_LOCAL_COUNTER_PREFLIGHT' and pre['counter_assignments']==764 and pre['structural_cases']==96
    for n,h in pre['code'].items():assert sha(P/n)==h
    prior=P.parent/'header_rank_phase/preflight.json';assert pre['prior_fixture_sha256']==sha(prior);tiny=json.loads(prior.read_text())['cases']
    assert len(pre['new_schema_hashes'])==len(tiny)
    for c,new in zip(tiny,pre['new_schema_hashes']):assert oracle(c['rows'],c['n'],c['cap'])==c['sat'] and (new['n'],new['j'])==(c['n'],c['j']) and hashlib.sha256(text(reference(c['rows'],c['n'],c['cap']))).hexdigest()==new['cnf_sha256']
    smoke=json.loads((P/'process_smoke.json').read_text());assert smoke['process_sha256']==sha(P/'process.py') and smoke['code_sha256']==sha(P/'process_smoke.py');process_check(smoke['result'])
    sourcecells=0
    for j,p in enumerate(s['sources']):
        rng=random.Random(181001+j);q=rng.sample(list(range(83)),83);zero=q[0];q=[(r-zero)%83 for r in q];C=sorted(range(83),key=lambda c:q[c]);S=sorted(rng.sample(list(range(83)),(26,37)[j]));assert p['seed']==181001+j and p['K']==(26,37)[j] and p['q']==q and p['C']==C and p['S']==S and p['key_sha256']==digest([q,S]);raw=[];body=[]
        for n in s['lengths']:
            h=rng.randrange(83);codes=[rng.choice(S) for _ in range(n-1)];circle=C[C.index(h):]+C[:C.index(h)];raw.append([h]+[circle[(v+t)%83] for t,v in enumerate(codes)]);body.append(codes);sourcecells+=n-1
        assert raw==p['raw'] and body==p['body_codes'] and p['body_sha256']==digest(body);rename=list(range(83));random.Random(181101+j).shuffle(rename);assert rename==p['rename'];conj=[(q[rename.index(c)]-q[rename.index(0)])%83 for c in range(83)];assert p['conjugate_q']==conj and p['conjugate_raw']==[[rename[c] for c in row] for row in raw] and p['conjugate_key_sha256']==digest([conj,S])
        for rows,key in ((raw,q),(p['conjugate_raw'],conj)):
            prefix=[r[:2*len(r)//3] for r in rows];ctx=reference(prefix,83,37);truth=truth_assignment(ctx,prefix,key,set(S));assert all(any((l>0)==(abs(l) in truth) for l in clause) for clause in ctx['clauses'])
    globalmap=list(range(83));random.Random(181501).shuffle(globalmap);assert globalmap==s['global_map'] and s['global_raw']==[[globalmap[c] for c in r] for r in full]
    old=json.loads((P.parent/'fixed_top_iv/inputs.json').read_text())['controls'][:2];mask=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices']
    assert len(s['controls'])==2
    for j,c in enumerate(s['controls']):
        assert c['name']=='matched'+str(j) and c['prior_name']==old[j]['name'] and c['raw']==old[j]['rows'] and c['raw_sha256']==digest(c['raw'])
        for name,row,new in zip(actual,full,c['raw']):
            cut=2*len(row)//3;assert row[0]==new[0] and Counter(row[:cut])==Counter(new[:cut]) and Counter(row[cut:])==Counter(new[cut:]) and all(row[t]==new[t] for t in mask[name]);a={};b={};assert [a.setdefault(x,len(a)) for x in row]==[b.setdefault(x,len(b)) for x in new] and all(x!=y for x,y in zip(new,new[1:]))
    return sourcecells,pre['native_sha256']
def validate(wrapper,raw,native):
    process_check(wrapper['process']);name=wrapper['name'];jobpath=P/(name+'_job.json');job=json.loads(jobpath.read_text());assert wrapper['job_sha256']==sha(jobpath) and job['name']==name and (job['n'],job['cap'],job['seconds'])==(83,37,90) and job['prefix']==[r[:2*len(r)//3] for r in raw] and sum(len(r)-1 for r in job['prefix'])==679 and job['bindings']=={n:sha(P/n) for n in ('encoding.py','worker.py')};ctx=reference(job['prefix'],83,37);cnf=P/(name+'.cnf');assert cnf.read_bytes()==text(ctx)
    fit=wrapper['fit'];p=wrapper['process']
    if fit is not None:
        assert wrapper['fit_sha256']==sha(P/(name+'_fit.json')) and fit==json.loads((P/(name+'_fit.json')).read_text()) and fit['job_sha256']==sha(jobpath) and fit['cnf_sha256']==sha(cnf) and (fit['variables'],fit['clauses'])==(ctx['variables'],len(ctx['clauses'])) and fit['worker_sha256']==sha(P/'worker.py') and fit['encoding_sha256']==sha(P/'encoding.py') and fit['native_sha256']==native and fit['pysat_version']=='1.9.dev17'
    else:assert wrapper['fit_sha256'] is None
    if p['status']!='PROCESS_EXIT0' or fit is None:return None
    if fit['status']!='SAT':assert fit['status']=='UNSAT_UNVERIFIED';return None
    values=set(fit['assignment']);assert len(values)==ctx['variables'] and all((-l not in values) for l in values) and {abs(l) for l in values}==set(range(1,ctx['variables']+1)) and all(any(l in values for l in clause) for clause in ctx['clauses']);q=[]
    for row in ctx['Q']:
        found=[r for r,v in enumerate(row) if v in values];assert len(found)==1;q.append(found[0])
    S=[s for s,v in enumerate(ctx['U']) if v in values];assert sorted(q)==list(range(83)) and q[0]==0 and len(S)<=37;C=sorted(range(83),key=lambda c:q[c]);codes=[]
    for row in raw:
        circle=C[C.index(row[0]):]+C[:C.index(row[0])];out=[(circle.index(c)-t)%83 for t,c in enumerate(row[1:])];assert [row[0]]+[circle[(v+t)%83] for t,v in enumerate(out)]==row;codes.append(out)
    assert all(p in S for r,row in zip(raw,codes) for p in row[:2*len(r)//3-1]);return q,S,codes
def main():
    s=json.loads((P/'inputs.json').read_text());cells,native=inputs(s);code={n:sha(P/n) for n in ('check.py','run.py','worker.py','process.py','encoding.py','prepare.py','PROTOCOL.md')}
    if '--preflight' in sys.argv:
        out={'status':'PASS_LOCAL_COUNTER_INPUT_AUDIT','inputs_sha256':sha(P/'inputs.json'),'source_body_cells':cells,'native_sha256':native,'process_smoke_sha256':sha(P/'process_smoke.json'),'code':code};(P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert report['inputs_sha256']==pre['inputs_sha256']==sha(P/'inputs.json') and report['preflight_audit_sha256']==sha(P/'preflight_audit.json') and report['run_sha256']==sha(P/'run.py') and pre['code']==code;datasets={'target':list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values()),'global':s['global_raw'],**{c['name']:c['raw'] for c in s['controls']}}
    for j,p in enumerate(s['sources']):datasets[f'plant{j}_original']=p['raw'];datasets[f'plant{j}_conjugate']=p['conjugate_raw']
    summary=[];first=None;requested=0
    for rec in report['records']:
        name=rec['name'];path=P/(name+'_process.json');assert sha(path)==rec['process_sha256'];wrapper=json.loads(path.read_text());result=validate(wrapper,datasets[name],native);requested+=90;ev=rec['evaluation'];item={'name':name,'process_status':wrapper['process']['status'],'returncode':wrapper['process']['returncode'],'seconds':wrapper['process']['seconds_total'],'passed':result is not None}
        if result is not None:
            q,S,codes=result;suffix=sum(p in S for raw,row in zip(datasets[name],codes) for p in row[2*len(raw)//3-1:]);prefixsize=len({p for raw,row in zip(datasets[name],codes) for p in row[:2*len(raw)//3-1]});assert ev['status']=='CHECKED_SAT_PREFIX_WITNESS' and ev['passed'] and ev['q']==q and ev['S']==S and ev['declared_support_size']==len(S) and ev['prefix_support_size']==prefixsize and ev['prefix_membership']==679 and ev['suffix_membership']==suffix and ev['body_codes']==codes and ev['body_sha256']==digest(codes) and ev['frozen_key_sha256']==digest([q,S]);item.update(support_size=len(S),suffix_membership=suffix,key_sha256=digest([q,S]))
            if name.startswith('plant'):
                source=s['sources'][int(name[5])];truthq=source['conjugate_q'] if name.endswith('conjugate') else source['q'];assert ev['source_q_matches']==sum(x==y for x,y in zip(q,truthq)) and ev['source_S_matches']==(S==source['S']) and ev['exact_suffix_codes']==sum(p==truth[t] for raw,row,truth in zip(datasets[name],codes,source['body_codes']) for t,p in enumerate(row) if t>=2*len(raw)//3-1)
        else:assert not ev['passed']
        summary.append(item);first=first or (wrapper,datasets[name])
    cal=[x for x in summary if x['name'].startswith('plant')];assert len(cal) in (2,4) and (len(cal)==4)==all(x['passed'] for x in cal[:2]);gate=len(cal)==4 and all(x['passed'] for x in cal);assert gate==report['gate_passed']
    if gate:assert report['actual_control_fits']==4 and not report['unrun'] and [r['name'] for r in report['records']]==['plant0_original','plant0_conjugate','plant1_original','plant1_conjugate','target','global','matched0','matched1']
    else:assert report['actual_control_fits']==0 and report['unrun']==(['plant1_original','plant1_conjugate'] if len(cal)==2 else [])+['target','global','matched0','matched1']
    damages=0;wrapper,raw=first
    for k in range(3):
        bad=copy.deepcopy(wrapper)
        if k==0:bad['job_sha256']='0'*64
        elif k==1:bad['process']['reaped']=False
        else:bad['process']['stdout_sha256']='0'*64
        try:validate(bad,raw,native)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_LOCAL_COUNTER_DECISION_AUDIT','summary':summary,'gate_passed':gate,'actual_control_fits':report['actual_control_fits'],'source_body_cells':cells,'requested_solve_seconds':requested,'damage_cases':damages,'raw_symbols':1036,'prefix_body_cells':679,'suffix_body_cells':348,'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(Path(__file__)),'scope':'SAT witnesses only; native UNSAT unverified, UNKNOWN not exclusion. Source decision calibration not historical key/character recovery; no automatic solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
