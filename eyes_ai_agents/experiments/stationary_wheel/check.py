"""Independent occurrence-list, linear-system, score and selection audit."""
import copy,hashlib,json,math,random,re,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N129|'+s).encode()).digest()[:8],'big')
def physical(r,order,texts):
    positions={c:[j for j,v in enumerate(r) if v==c] for c in set(r)};rows=[];traces=[]
    for text in texts:
        ip=0;op=0;row=[];trace=[]
        for c in text:
            dest=min(j if j>ip else j+114 for j in positions[c]);d=dest-ip;before=ip;ip=dest%114;op=(op+d)%83;row.append(order[op]);trace.append([before,d,ip])
        rows.append(row);traces.append(trace)
    return rows,traces
def canonical(rows):
    labels=[]
    for row in rows:
        for v in row:
            if v not in labels:labels.append(v)
    labels.extend(v for v in range(83) if v not in labels);return [[labels.index(v) for v in row] for row in rows],labels
def direct_score(C,W,q):return sum(int(C[a,b])*float(W[(q[b]-q[a])%83]) for a,b in zip(*np.nonzero(C)))
def decoded(r,q,rows):
    positions={c:[j for j,v in enumerate(r) if v==c] for c in set(r)};texts=[];traces=[]
    for row in rows:
        ip=0;op=0;text=[];trace=[]
        for raw in row:
            output=q[raw];d=(output-op)%83 or 83;dest=(ip+d)%114;char=r[dest];nextpos=min(j if j>ip else j+114 for j in positions[char]);valid=nextpos-ip==d;text.append(char if valid else None);trace.append([ip,d,dest,valid]);ip=dest;op=output
        texts.append(text);traces.append(trace)
    return texts,traces
def next32(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
def apply(matrix,v):
    out=0
    while v:
        bit=v&-v;out^=matrix[bit.bit_length()-1];v-=bit
    return out
def jump_matrix(count):
    identity=[1<<i for i in range(32)];power=[next32(v) for v in identity];out=identity
    while count:
        if count&1:out=[apply(power,v) for v in out]
        power=[apply(power,v) for v in power];count>>=1
    return out
def validate_input(d,prefix,r):assert set(d)=={'rows','ring','seed'} and d['rows']==prefix and d['ring']==r and sum(map(len,prefix))==688
def validate_profile(profile,C,W,fitseed,initial_spectral):
    restart=profile['restart'];rng=random.Random(seed(f'{fitseed}|initial|{restart}'));initial=initial_spectral if restart==0 else rng.sample(range(83),83);assert profile['initial']==initial
    state=seed(f'{fitseed}|proposals|{restart}')&0xffffffff or 1;assert profile['proposal_seed']==state and profile['terminal_rng']==apply(jump_matrix(1000000),state)
    assert profile['steps']==250000 and 0<=profile['accepted']<=250000
    for field in ['initial','best','final']:assert sorted(profile[field])==list(range(83))
    fresh=direct_score(C,W,profile['best']);assert abs(fresh-profile['fresh_score'])<1e-7 and abs(fresh-profile['accumulated_best'])<1e-5
    assert abs(direct_score(C,W,profile['final'])-profile['accumulated_final'])<1e-5
def select(profiles,rows,r):
    positions={c:[j for j,v in enumerate(r) if v==c] for c in set(r)};gaps=[min((j-p)%114 or 114 for p in positions[c]) for j,c in enumerate(r)];candidates=[]
    for profile in profiles:
        for shift in range(83):
            q=[(v+shift)%83 for v in profile['best']];invalid=0;squared=0
            for row in rows:
                ip=0;op=0
                for raw in row:
                    d=(q[raw]-op)%83 or 83;ip=(ip+d)%114;excess=max(0,d-gaps[ip]);invalid+=int(excess>0);squared+=excess**2;op=q[raw]
            candidates.append(dict(restart=profile['restart'],shift=shift,invalid=invalid,squared_excess=squared,score=profile['fresh_score']))
    return candidates,min(candidates,key=lambda c:(c['invalid'],c['squared_excess'],-c['score'],c['restart'],c['shift']))
def main():
    started=time.monotonic();prep=read(OUT/'preparation.json');index=read(OUT/'index.json');pre=read(HERE/'preflight.json')
    assert prep['preflight_sha256']==sha(HERE/'preflight.json') and pre['status']=='PASS_STATIONARY_AND_ORDERING_MECHANICS' and pre['proposal_trace_steps']==2048 and pre['delta_checks']==1728 and pre['max_trace_error']<1e-7
    for rec in [prep,pre]:
        for f,h in rec['code'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    source=ROOT/'experiments/herm_source/herm.lua.txt';assert sha(source)=='7f7c525eb2b3716074167ff2ac6c963897b962e86dd3ab9dd33f9a7ccadb0cdb';line=next(s for s in source.read_text().splitlines() if 'bdmagick' in s and not s.strip().startswith('--'));r=''.join(re.findall(r'"([^"\\]*)"',line));assert len(r)==114
    # Solve stationarity as a linear system, unlike producer power iteration.
    positions={c:[j for j,v in enumerate(r) if v==c] for c in set(r)};P=np.zeros((114,114));moves=[]
    for ip in range(114):
        row=[]
        for c in sorted(set(r)):
            dest=min(j if j>ip else j+114 for j in positions[c]);d=dest-ip;assert d<=66;P[ip,dest%114]+=1/37;row.append(d)
        moves.append(row)
    A=P.T-np.eye(114);A[113]=1;b=np.zeros(114);b[113]=1;pi=np.linalg.solve(A,b);assert np.min(pi)>0 and abs(pi.sum()-1)<1e-12 and np.max(abs(pi@P-pi))<1e-12
    H=np.zeros(83)
    for ip,row in enumerate(moves):
        for d in row:H[d]+=pi[ip]/37
    W=np.log((H+1e-6/83)/(1+1e-6));theory=np.sum(H*np.exp(2j*np.pi*np.arange(83)/83))
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];cuts=[2*n//3 for n in lengths];assert lengths==prep['lengths'] and cuts==prep['cuts'];sources={};canonicals={};given=0
    for i in range(4):
        order=random.Random(seed(f'plant{i}|output')).sample(range(83),83);rng=random.Random(seed(f'plant{i}|text'));text=[[rng.choice(sorted(set(r))) for _ in range(n)] for n in lengths];raw,traces=physical(r,order,text);perm=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,rows,out in [(f'plant{i}',raw,order),(f'conjugate{i}',[[perm[c] for c in row] for row in raw],[perm[c] for c in order])]:
            folder=OUT/name;s=read(folder/'source.json');q=[out.index(v) for v in range(83)];assert s['raw_rows']==rows and s['plain']==text and s['q']==q and s['key_sha256']==digest(q) and s['output_order']==out and s['traces']==traces
            assert (s['output_seed'],s['text_seed'])==(seed(f'plant{i}|output'),seed(f'plant{i}|text'));decoded_truth,t=decoded(r,q,rows);assert decoded_truth==text and all(v[3] for tr in t for v in tr);given+=1036
            d=read(folder/'input.json');prefix=[row[:c] for row,c in zip(rows,cuts)];validate_input(d,prefix,r);assert d['seed']==seed(f'plant{i}|fit');canonicals[name]=canonical(prefix)[0];sources[name]=s
    for i in range(4):assert canonicals[f'plant{i}']==canonicals[f'conjugate{i}']
    records={};profiles_checked=0;candidates_checked=0;negative=0
    for name in index['performed']:
        folder=OUT/name;rec=read(folder/'result.json');fit=rec['fit'];d=read(folder/'input.json');s=sources[name];assert sha(folder/'result.json')==index['result_hashes'][name]
        for f,h in rec['hashes'].items():assert sha(folder/f)==h
        assert rec['exitcode']==0 and rec['reaped'] and not rec['kill_requested'] and rec['parent_limit']==120 and rec['elapsed_seconds']<120
        assert fit['status']=='HEURISTIC_CANDIDATE' and fit['proposals']==2000000 and fit['input_sha256']==sha(folder/'input.json') and not fit['global_optimum'] and fit['seconds']<90
        for f,h in fit['hashes'].items():assert sha(folder/f)==h
        for f,h in fit['code'].items():assert sha(HERE/f)==h
        rows,labels=canonical(d['rows']);C=np.zeros((83,83),np.int64)
        for row in rows:
            for a,bv in zip(row,row[1:]):C[a,bv]+=1
        assert C.sum()==679
        with np.load(folder/'kernel.npz',allow_pickle=False) as npz:
            assert np.array_equal(C,npz['counts']) and np.max(abs(P-npz['P']))<1e-14 and np.max(abs(pi-npz['pi']))<1e-12 and np.max(abs(H-npz['H']))<1e-12 and np.max(abs(W-npz['W']))<1e-11
        eigen=read(folder/'spectral.json');M=(C+.01)/(C.sum(axis=1)[:,None]+.83);assert np.max(abs(M-np.array(eigen['matrix'])))<1e-14 and eigen['labels']==labels
        expected=theory*np.mean(C.sum(axis=1)/(C.sum(axis=1)+.83));assert abs(complex(*eigen['theoretical_target'])-expected)<1e-12
        values=np.array([complex(*z) for z in eigen['eigenvalues']]);chosen=eigen['chosen'];assert chosen==int(np.argmin(abs(values-expected)));v=np.array([complex(*z) for z in eigen['vector']]);assert np.min(abs(v))>=1e-12 and np.max(abs(M@v-values[chosen]*v))<1e-10
        qspec=np.empty(83,dtype=np.int64);qspec[np.argsort(np.angle(v),kind='stable')]=np.arange(83);assert eigen['q']==qspec.tolist()
        profiles=read(folder/'profiles.json');assert len(profiles)==8
        for j,profile in enumerate(profiles):assert profile['restart']==j;validate_profile(profile,C,W,d['seed'],eigen['q']);profiles_checked+=1
        candidates,winner=select(profiles,rows,r);assert candidates==read(folder/'candidates.json') and winner==fit['selected'];candidates_checked+=len(candidates)
        qc=[(x+winner['shift'])%83 for x in profiles[winner['restart']]['best']];q=[qc[labels.index(v)] for v in range(83)];assert fit['q']==q and fit['key_sha256']==digest(q)
        text,traces=decoded(r,q,s['raw_rows']);good=[sum(a==b for row,t,c in zip(text,s['plain'],cuts) for a,b in zip(row[:c] if part==0 else row[c:],t[:c] if part==0 else t[c:])) for part in (0,1)];invalid=[sum(not v[3] for tr,c in zip(traces,cuts) for v in (tr[:c] if part==0 else tr[c:])) for part in (0,1)];errors=[sum(min((a+shift-b)%83,(b-a-shift)%83) for a,b in zip(q,s['q']))/83 for shift in range(83)];truth_score=direct_score(C,W,[s['q'][raw] for raw in labels]);e=rec['evaluation']
        assert e['correct']==good and e['invalid']==invalid and e['totals']==[688,348] and e['gate']==(invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348)
        assert e['exact_q']==(q==s['q']) and e['q_matches']==sum(a==b for a,b in zip(q,s['q'])) and abs(e['oracle_translation_min_mean_circular_error']-min(errors))<1e-12 and e['oracle_translation']==int(np.argmin(errors))
        assert abs(e['true_q_composite_score']-truth_score)<1e-7 and e['decoded']==text and e['traces']==traces
        if not negative:
            for kind in ['profile_score','proposal_rng','suffix_input']:
                try:
                    if kind=='suffix_input':
                        damaged=copy.deepcopy(d);damaged['suffix']=s['plain'];validate_input(damaged,d['rows'],r)
                    else:
                        damaged=copy.deepcopy(profiles[0])
                        if kind=='profile_score':damaged['fresh_score']+=1
                        else:damaged['terminal_rng']^=1
                        validate_profile(damaged,C,W,d['seed'],eigen['q'])
                except AssertionError:negative+=1
                else:raise AssertionError('Damaged artifact accepted')
        records[name]=rec
    first=all(records[f'plant{i}']['evaluation']['gate'] for i in range(2));assert index['first_stage_passed']==first
    expected=['plant0','plant1']
    if first:
        expected+=['plant2','plant3']
        if all(records[f'plant{i}']['evaluation']['gate'] for i in range(4)):expected +=[f'conjugate{i}' for i in range(4)]
    jobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)];assert index['performed']==expected and index['unrun']==[n for n in jobs if n not in expected] and index['capability_gate']==(len(expected)==8 and all(records[n]['evaluation']['gate'] for n in expected))
    assert index['actual_fits']==0 and index['solution_claim'] is False and negative==3
    audit=dict(status='PASS_STATIONARY_ORDERING_CAPABILITY_AUDIT',fits=len(records),capability_gate=index['capability_gate'],actual_fits=0,given_source_cells=given,profiles=profiles_checked,phase_candidates=candidates_checked,proposal_trace_steps=pre['proposal_trace_steps'],proposal_rng_endpoints=profiles_checked,damaged_artifacts_rejected=negative,index_sha256=sha(OUT/'index.json'),code_sha256=sha(__file__),seconds=time.monotonic()-started,scope='Independent linear-system stationarity, source/eigen/profile/phase/codec/RNG/budget/admission checks; not all full rejected moves or global optimum. Oracle alignment is diagnostic only; no actual fit or solution.')
    with (OUT/'audit.json').open('x') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
