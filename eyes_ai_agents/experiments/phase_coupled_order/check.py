"""Pipeline audit: independent source/score/physical checks and hint lineage."""
import copy,hashlib,importlib.util,itertools,json,random,re,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N130|'+s).encode()).digest()[:8],'big')
def tinyvalid(r,q,rows):
    for row in rows:
        ip=0;op=0
        for raw in row:
            d=(q[raw]-op)%len(q) or len(q);dest=(ip+d)%len(r);c=r[dest]
            occurrences=[p for p,v in enumerate(r) if v==c];first=min(p if p>ip else p+len(r) for p in occurrences)
            if d>=len(q) or first-ip!=d:return False
            ip=dest;op=q[raw]
    return True
def validate_exact_hint(d,hint,est,est_hash,labels,rows,r):
    assert set(d)=={'rows','ring','n','seed','wall','estimator_stdout_sha256'} and (d['n'],d['seed'],d['wall'])==(83,130,300) and d['ring']==r and d['rows']==rows and d['estimator_stdout_sha256']==est_hash
    qc=[est['q'][raw] for raw in labels];phase=qc[0];assert hint==dict(source_stdout_sha256=est_hash,q_canonical=qc,relative=[(v-phase)%83 for v in qc],phase=phase)
def main():
    started=time.monotonic();prep=read(OUT/'preparation.json');ix=read(OUT/'index.json');pre=read(HERE/'preflight.json');derivation=read(HERE/'derivation.json');binding=read(OUT/'bindings.json');estdir=Path(derivation['estimator_directory'])
    assert prep['preflight_sha256']==sha(HERE/'preflight.json') and prep['derivation_sha256']==sha(HERE/'derivation.json') and binding['preparation_sha256']==sha(OUT/'preparation.json') and binding['run_sha256']==sha(HERE/'run.py')
    for rec in [prep,pre]:
        for f,h in rec['code'].items():assert sha(HERE/f)==h
    for f,h in derivation['estimator'].items():assert sha(estdir/f)==h
    original=Path(derivation['old_common']).read_bytes();assert hashlib.sha256(original).hexdigest()==derivation['common_source_sha256'] and (HERE/'common.py').read_bytes()==original.replace(b'N128|',b'N130|') and sha(HERE/'common.py')==derivation['common_derived_sha256']
    # Reuse the pinned independent scalar/eigen-selection checker helpers, not
    # the estimator or compiled optimizer. Source generation is new N130 below.
    spec=importlib.util.spec_from_file_location('n130_pinned_independent_estimator_audit',estdir/'check.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
    assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    equations=0
    for N in range(2,6):
        for q in itertools.permutations(range(N)):
            phase=q[0];rel=[(v-phase)%N for v in q];assert rel[0]==0 and [(v+phase)%N for v in rel]==list(q)
            for a in range(N):
                assert (rel[a]+phase)%N==q[a];equations+=1
                for b in range(N):assert (rel[b]-rel[a])%N==(q[b]-q[a])%N;equations+=1
    assert pre['status']=='PASS_PHASE_EQUIVALENCE_AND_SOFT_HINT_TINY_ORACLES' and pre['modular_equations']==equations==4164 and pre['valid_tiny_positives']==16 and pre['zero_limit_status']=='UNKNOWN'
    for oracle in pre['oracles']:
        compatible=[list(q) for q in itertools.permutations(range(3)) if tinyvalid(oracle['ring'],q,oracle['rows'])];assert compatible==oracle['compatible'] and bool(compatible)==(oracle['status'] in ['OPTIMAL','FEASIBLE'])
        if compatible:assert oracle['q'] in compatible
        if oracle['valid_positive']:assert oracle['true_q'] in compatible
    assert len(pre['oracles'])==32 and sum(o['valid_positive'] for o in pre['oracles'])==16
    source=ROOT/'experiments/herm_source/herm.lua.txt';assert sha(source)=='7f7c525eb2b3716074167ff2ac6c963897b962e86dd3ab9dd33f9a7ccadb0cdb';line=next(s for s in source.read_text().splitlines() if 'bdmagick' in s and not s.strip().startswith('--'));ring=''.join(re.findall(r'"([^"\\]*)"',line));assert len(ring)==114 and len(set(ring))==37
    positions={c:[j for j,v in enumerate(ring) if v==c] for c in set(ring)};P=np.zeros((114,114));moves=[]
    for ip in range(114):
        ds=[]
        for c in sorted(set(ring)):
            dest=min(j if j>ip else j+114 for j in positions[c]);d=dest-ip;assert d<=66;P[ip,dest%114]+=1/37;ds.append(d)
        moves.append(ds)
    A=P.T-np.eye(114);A[113]=1;b=np.zeros(114);b[113]=1;pi=np.linalg.solve(A,b);H=np.zeros(83)
    for ip,ds in enumerate(moves):
        for d in ds:H[d]+=pi[ip]/37
    assert np.max(abs(pi@P-pi))<1e-12;W=np.log((H+1e-6/83)/(1+1e-6));lam=np.sum(H*np.exp(2j*np.pi*np.arange(83)/83))
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];cuts=[2*n//3 for n in lengths];assert lengths==prep['lengths'] and cuts==prep['cuts'];sources={};canonicals={};given=0
    for i in range(4):
        order=random.Random(seed(f'plant{i}|output')).sample(range(83),83);rng=random.Random(seed(f'plant{i}|text'));text=[[rng.choice(sorted(set(ring))) for _ in range(n)] for n in lengths];raw,traces=S.physical(ring,order,text);perm=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,rows,out in [(f'plant{i}',raw,order),(f'conjugate{i}',[[perm[v] for v in row] for row in raw],[perm[v] for v in order])]:
            folder=OUT/name;s=read(folder/'source.json');q=[out.index(v) for v in range(83)];assert s['raw_rows']==rows and s['plain']==text and s['q']==q and s['key_sha256']==digest(q) and s['output_order']==out and s['traces']==traces and (s['output_seed'],s['text_seed'])==(seed(f'plant{i}|output'),seed(f'plant{i}|text'))
            decoded,t=S.decoded(ring,q,rows);assert decoded==text and all(v[3] for trace in t for v in trace);given+=1036;d=read(folder/'input.json');prefix=[row[:c] for row,c in zip(rows,cuts)];assert set(d)=={'rows','ring','seed'} and d['rows']==prefix and d['ring']==ring and d['seed']==seed(f'plant{i}|estimator');canonicals[name]=S.canonical(prefix)[0];sources[name]=s
    for i in range(4):assert canonicals[f'plant{i}']==canonicals[f'conjugate{i}']
    results={};profiles=0;candidates=0;events=0;negative=0;native_counters=dict(branches=0,conflicts=0)
    for name in ix['performed']:
        folder=OUT/name;root=read(folder/'result.json');assert sha(folder/'result.json')==ix['result_hashes'][name];ef=folder/'estimator';xf=folder/'exact';er=read(ef/'result.json');xr=read(xf/'result.json');estimate=er['fit'];exact=xr['fit'];rootinput=read(folder/'input.json');s=sources[name]
        assert root['estimator_result_sha256']==sha(ef/'result.json') and root['exact_result_sha256']==sha(xf/'result.json')
        for stage,limit in [(er,120),(xr,360)]:
            path=ef if limit==120 else xf
            assert stage['exitcode']==0 and stage['reaped'] and not stage['kill_requested'] and stage['parent_limit']==limit and stage['elapsed_seconds']<limit
            for f,h in stage['hashes'].items():assert sha(path/f)==h
        assert read(ef/'input.json')==rootinput and estimate['status']=='HEURISTIC_CANDIDATE' and estimate['proposals']==2000000 and estimate['input_sha256']==sha(ef/'input.json')
        for f,h in estimate['code'].items():assert sha(estdir/f)==h==derivation['estimator'][f]
        for f,h in estimate['hashes'].items():assert sha(ef/f)==h
        rows,labels=S.canonical(rootinput['rows']);C=np.zeros((83,83),np.int64)
        for row in rows:
            for a,bv in zip(row,row[1:]):C[a,bv]+=1
        assert C.sum()==679
        with np.load(ef/'kernel.npz',allow_pickle=False) as stored:
            assert np.array_equal(C,stored['counts']) and np.max(abs(P-stored['P']))<1e-14 and np.max(abs(pi-stored['pi']))<1e-12 and np.max(abs(H-stored['H']))<1e-12 and np.max(abs(W-stored['W']))<1e-11
        eigen=read(ef/'spectral.json');M=(C+.01)/(C.sum(axis=1)[:,None]+.83);target=lam*np.mean(C.sum(axis=1)/(C.sum(axis=1)+.83));assert np.max(abs(M-np.array(eigen['matrix'])))<1e-14 and eigen['labels']==labels and abs(complex(*eigen['theoretical_target'])-target)<1e-12
        values=np.array([complex(*z) for z in eigen['eigenvalues']]);choice=eigen['chosen'];vec=np.array([complex(*z) for z in eigen['vector']]);assert choice==int(np.argmin(abs(values-target))) and np.max(abs(M@vec-values[choice]*vec))<1e-10
        spectralq=np.empty(83,dtype=np.int64);spectralq[np.argsort(np.angle(vec),kind='stable')]=np.arange(83);assert eigen['q']==spectralq.tolist();ps=read(ef/'profiles.json');assert len(ps)==8
        for j,p in enumerate(ps):assert p['restart']==j;S.validate_profile(p,C,W,rootinput['seed'],eigen['q']);profiles+=1
        cs,winner=S.select(ps,rows,ring);assert cs==read(ef/'candidates.json') and winner==estimate['selected'];candidates+=len(cs);cq=[(v+winner['shift'])%83 for v in ps[winner['restart']]['best']];qhint=[cq[labels.index(v)] for v in range(83)];assert estimate['q']==qhint and estimate['key_sha256']==digest(qhint)
        d=read(xf/'input.json');hint=read(xf/'hint.json');validate_exact_hint(d,hint,estimate,sha(ef/'stdout.txt'),labels,rootinput['rows'],ring);assert exact['hint_sha256']==sha(xf/'hint.json') and exact['input_sha256']==sha(xf/'input.json') and exact['canonical_labels']==labels
        assert exact['native_limit']==300 and exact['workers']==1 and exact['seed']==130 and exact['repair_hint'] is True and exact['hint_conflict_limit']==10000 and exact['deterministic_limit'] is None and exact['native_wall']<305
        for f,h in exact['code'].items():assert sha(HERE/f)==h
        for f,h in exact['runtime_files'].items():assert sha(f)==h
        evs=[json.loads(s) for s in (xf/'events.jsonl').read_text().splitlines()];assert [e['stage'] for e in evs]==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT'];assert all(a['time']<=b['time'] for a,b in zip(evs,evs[1:])) and len({e['pid'] for e in evs})==1 and abs(evs[-1]['time']-evs[-2]['time']-exact['native_wall'])<1;events+=len(evs)
        for k in native_counters:assert isinstance(exact[k],int) and exact[k]>=0;native_counters[k]+=exact[k]
        if exact['q'] is None:assert exact['status'] in ['UNKNOWN','INFEASIBLE'] and root['evaluation']==dict(gate=False,reason='NO_COMPLETED_EXACT_KEY')
        else:
            q=exact['q'];assert exact['status'] in ['OPTIMAL','FEASIBLE'] and sorted(q)==list(range(83)) and exact['key_sha256']==digest(q) and exact['relative'][0]==0 and sorted(exact['relative'])==list(range(83));qc=[(v+exact['phase'])%83 for v in exact['relative']];assert q==[qc[labels.index(v)] for v in range(83)]
            text,t=S.decoded(ring,q,s['raw_rows']);good=[sum(a==b for row,tr,c in zip(text,s['plain'],cuts) for a,b in zip(row[:c] if part==0 else row[c:],tr[:c] if part==0 else tr[c:])) for part in (0,1)];invalid=[sum(not v[3] for trace,c in zip(t,cuts) for v in (trace[:c] if part==0 else trace[c:])) for part in (0,1)];e=root['evaluation'];assert e==dict(gate=invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348,correct=good,totals=[688,348],invalid=invalid,exact_q=q==s['q'],q_matches=sum(a==b for a,b in zip(q,s['q'])),decoded=text,traces=t) and invalid[0]==0 and exact['prefix_positions']==[[v[2] for v in trace[:c]] for trace,c in zip(t,cuts)]
        if not negative:
            for kind in ['hint_hash','hint_relative','profile_score']:
                try:
                    if kind=='profile_score':
                        damaged=copy.deepcopy(ps[0]);damaged['fresh_score']+=1;S.validate_profile(damaged,C,W,rootinput['seed'],eigen['q'])
                    else:
                        badinput=copy.deepcopy(d);badhint=copy.deepcopy(hint)
                        if kind=='hint_hash':badinput['estimator_stdout_sha256']='0'*64
                        else:badhint['relative'][1]=(badhint['relative'][1]+1)%83
                        validate_exact_hint(badinput,badhint,estimate,sha(ef/'stdout.txt'),labels,rootinput['rows'],ring)
                except AssertionError:negative+=1
                else:raise AssertionError('Damaged hint/profile accepted')
        results[name]=root
    first=all(results[f'plant{i}']['evaluation']['gate'] for i in range(2));assert ix['first_stage_passed']==first;expected=['plant0','plant1']
    if first:
        expected+=['plant2','plant3']
        if all(results[f'plant{i}']['evaluation']['gate'] for i in range(4)):expected +=[f'conjugate{i}' for i in range(4)]
    jobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)];assert ix['performed']==expected and ix['unrun']==[n for n in jobs if n not in expected] and ix['capability_gate']==(len(expected)==8 and all(results[n]['evaluation']['gate'] for n in expected)) and ix['actual_fits']==0 and ix['solution_claim'] is False and negative==3
    witness=read(OUT/'encoded_witness_audit.json');assert witness['status']=='PASS_GIVEN_KEYS_PHASE_MODEL_CONSTRAINTS_NOT_RECOVERY' and witness['code_sha256']==sha(HERE/'encoded_witness.py') and witness['model_sha256']==sha(HERE/'model.py') and witness['prefix_cells']==5504 and witness['damaged_assignments_rejected']==3
    for rec in witness['records']:
        folder=OUT/rec['case'];assert rec['input_sha256']==sha(folder/'input.json') and rec['source_sha256']==sha(folder/'source.json')
        if rec['case'] in results:fit=read(folder/'exact/result.json')['fit'];assert rec['base_proto_sha256']==fit['model_base_sha256'] and rec['proto_sha256']==fit['model_proto_sha256']
    audit=dict(status='PASS_PHASE_COUPLED_PIPELINE_AUDIT',cases=len(results),estimator_profiles=profiles,phase_candidates=candidates,given_source_cells=given,valid_tiny_positives=16,tiny_CP_oracles=32,modular_equations=equations,hint_lineages=len(results),native_events=events,native_counters=native_counters,damaged_artifacts_rejected=negative,capability_gate=ix['capability_gate'],actual_fits=0,encoded_witness_audit_sha256=sha(OUT/'encoded_witness_audit.json'),index_sha256=sha(OUT/'index.json'),code_sha256=sha(__file__),seconds=time.monotonic()-started,scope='Source/eigen/profile/selection/hint/native-witness/runtime/admission audit, not every rejected proposal/native branch. Supplied ring hypothesis only; UNKNOWN is not exclusion or recovered key.')
    with (OUT/'audit.json').open('x') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
