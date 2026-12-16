"""Independent source, physical occurrence-list, oracle and process audit."""
import copy,hashlib,itertools,json,random,re,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N128|'+s).encode()).digest()[:8],'big')
def physical(ring,order,texts):
    occ={c:[i for i,v in enumerate(ring) if v==c] for c in set(ring)};rows=[];traces=[]
    for text in texts:
        ip=0;op=0;row=[];trace=[]
        for c in text:
            dest=min(j if j>ip else j+len(ring) for j in occ[c]);d=dest-ip;before=ip;ip=dest%len(ring);op=(op+d)%len(order);row.append(order[op]);trace.append([before,d,ip])
        rows.append(row);traces.append(trace)
    return rows,traces
def decode(ring,q,rows):
    text=[];traces=[]
    for row in rows:
        ip=0;op=0;word=[];trace=[]
        for raw in row:
            d=0;dest=ip;pos=op
            while True:
                d+=1;dest=(dest+1)%len(ring);pos=(pos+1)%len(q)
                if pos==q[raw]:break
            char=ring[dest];occ=[j for j,v in enumerate(ring) if v==char];first=min(j if j>ip else j+len(ring) for j in occ);valid=first-ip==d
            word.append(char if valid else None);trace.append([ip,d,dest,valid]);ip=dest;op=pos
        text.append(word);traces.append(trace)
    return text,traces
def canonical(rows):
    seen=[]
    for row in rows:
        for v in row:
            if v not in seen:seen.append(v)
    seen.extend(v for v in range(83) if v not in seen)
    return [[seen.index(v) for v in row] for row in rows],seen
def validate_input(inp,prefix,ring):
    assert set(inp)=={'rows','ring','n','seed','wall'} and (inp['n'],inp['seed'],inp['wall'])==(83,128,300)
    assert inp['ring']==ring and inp['rows']==prefix and len(prefix)==9 and sum(map(len,prefix))==688 and all(0<=v<83 for row in prefix for v in row)
def validate_result(result,source,prep,ring):
    f=result['fit'];assert result['exitcode']==0 and result['reaped'] and not result['kill_requested'] and result['parent_limit']==360 and result['elapsed_seconds']<360
    assert f and f['native_limit']==300 and f['workers']==1 and f['seed']==128 and f['deterministic_limit'] is None and f['native_wall']<305
    assert f['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE','UNKNOWN']
    if f['q'] is None:assert result['evaluation']==dict(gate=False,reason='NO_COMPLETED_KEY');return
    q=f['q'];assert sorted(q)==list(range(83)) and f['key_sha256']==digest(q);decoded,traces=decode(ring,q,source['raw_rows']);cuts=prep['cuts'];truth=source['plain']
    good=[sum(a==b for r,t,c in zip(decoded,truth,cuts) for a,b in zip(r[:c] if part==0 else r[c:],t[:c] if part==0 else t[c:])) for part in (0,1)];invalid=[sum(not v[3] for trace,c in zip(traces,cuts) for v in (trace[:c] if part==0 else trace[c:])) for part in (0,1)]
    expected=dict(gate=invalid[0]==0 and good[0]>=.9*688 and good[1]>=.9*348,correct=good,totals=[688,348],invalid=invalid,exact_q=q==source['q'],q_matches=sum(a==b for a,b in zip(q,source['q'])),decoded=decoded,traces=traces)
    assert result['evaluation']==expected and invalid[0]==0 and f['prefix_positions']==[[v[2] for v in trace[:c]] for trace,c in zip(traces,cuts)]
def main():
    started=time.monotonic();index=read(OUT/'index.json');prep=read(OUT/'preparation.json');pre=read(HERE/'preflight.json');binding=read(OUT/'bindings.json')
    assert pre['status']=='PASS_MECHANICS_AND_TINY_CP_NOT_FULL_RECOVERY' and prep['preflight_sha256']==sha(HERE/'preflight.json') and binding['preparation_sha256']==sha(OUT/'preparation.json') and binding['run_sha256']==sha(HERE/'run.py')
    for record in [prep,pre]:
        for f,h in record['code'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    source=ROOT/'experiments/herm_source/herm.lua.txt';line=next(s for s in source.read_text().splitlines() if 'bdmagick' in s and not s.strip().startswith('--'));ring=''.join(re.findall(r'"([^"\\]*)"',line));assert len(ring)==114 and len(set(ring))==37 and digest(ring)==prep['source_ring_sha256']
    words=0;gapchecks=0
    for L in range(1,6):
        for tiny in itertools.product(range(2),repeat=L):
            positions={c:[j for j,v in enumerate(tiny) if v==c] for c in set(tiny)};G=[]
            for j,char in enumerate(tiny):G.append(min((j-p)%L or L for p in positions[char]))
            for ip in range(L):
                for d in range(1,L+1):
                    dest=(ip+d)%L;first=min(j if j>ip else j+L for j in positions[tiny[dest]]);assert (first-ip==d)==(d<=G[dest]);gapchecks+=1
            for N in range(2,5):
                for order in itertools.permutations(range(N)):
                    q=[order.index(v) for v in range(N)]
                    for text in itertools.product(sorted(set(tiny)),repeat=3):
                        rows,t=physical(tiny,order,[text])
                        if any(v[1]>=N for v in t[0]):continue
                        decoded,inferred=decode(tiny,q,rows);assert decoded==[list(text)] and all(v[3] for v in inferred[0]);assert [[v[:3] for v in tr] for tr in inferred]==t;words+=1
    assert words==pre['word_cases']==9316 and gapchecks==pre['backward_gap_equivalences']==1146 and pre['physical_cells']==3*words
    for oracle in pre['oracles']:
        compatible=[]
        for q in itertools.permutations(range(3)):
            _,t=decode(oracle['ring'],q,oracle['rows'])
            if all(v[3] and v[1]<3 for trace in t for v in trace):compatible.append(list(q))
        assert compatible==oracle['compatible'] and (oracle['status'] in ['OPTIMAL','FEASIBLE'])==bool(compatible)
        if compatible:assert oracle['key'] in compatible
    assert len(pre['oracles'])==32 and pre['zero_limit_status']=='UNKNOWN'
    corpus=read(ROOT/'data/corpus.json');lengths=[len(corpus['full'][n]) for n in corpus['names']];cuts=[2*n//3 for n in lengths];assert lengths==prep['lengths'] and cuts==prep['cuts'];sources={};canonical_records={};given_cells=0
    for i in range(4):
        rng=random.Random(seed(f'plant{i}|output'));order=rng.sample(range(83),83);rng=random.Random(seed(f'plant{i}|text'));plain=[[rng.choice(sorted(set(ring))) for _ in range(n)] for n in lengths];raw,traces=physical(ring,order,plain);permutation=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,rows in [(f'plant{i}',raw),(f'conjugate{i}',[[permutation[v] for v in row] for row in raw])]:
            folder=OUT/name;s=read(folder/'source.json');qorder=order if name.startswith('plant') else [permutation[c] for c in order];q=[qorder.index(v) for v in range(83)];assert s['raw_rows']==rows and s['plain']==plain and s['source_traces']==traces and s['q']==q and s['output_order']==qorder and s['key_sha256']==digest(q)
            assert (s['output_seed'],s['text_seed'])==(seed(f'plant{i}|output'),seed(f'plant{i}|text')) and s['prefix_coverage']==len(set(sum([r[:c] for r,c in zip(rows,cuts)],[])))
            decoded,t=decode(ring,q,rows);assert decoded==plain and all(v[3] and v[1]<=66 for tr in t for v in tr);given_cells+=1036
            prefix=[r[:c] for r,c in zip(rows,cuts)];validate_input(read(folder/'input.json'),prefix,ring);canon,labels=canonical(prefix);assert read(folder/'canonical.json')==dict(rows=canon,label_order=labels);canonical_records[name]=canon;sources[name]=s
    assert given_cells==8288
    results={};counter_totals=dict(branches=0,conflicts=0);events_checked=0
    for name in index['performed']:
        folder=OUT/name;result=read(folder/'result.json');assert sha(folder/'result.json')==index['result_hashes'][name]
        for f,h in result['hashes'].items():assert sha(folder/f)==h
        validate_result(result,sources[name],prep,ring);fit=result['fit'];assert fit['input_sha256']==sha(folder/'input.json')
        for f,h in fit['code'].items():assert sha(HERE/f)==h
        for f,h in fit['runtime_files'].items():assert sha(f)==h
        assert fit['canonical_label_order']==read(folder/'canonical.json')['label_order'] and fit['model_counts']['cells']==688 and fit['model_counts']['max_move']==66
        events=[json.loads(s) for s in (folder/'events.jsonl').read_text().splitlines()];assert [e['stage'] for e in events]==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT'];assert all(a['time']<=b['time'] for a,b in zip(events,events[1:]));assert abs((events[-1]['time']-events[-2]['time'])-fit['native_wall'])<1
        # Launchers and actual worker PIDs can differ; use the actual worker's events.
        assert len({e['pid'] for e in events})==1;assert fit['worker_seconds']<result['elapsed_seconds'];events_checked+=len(events)
        for k in counter_totals:assert isinstance(fit[k],int) and fit[k]>=0;counter_totals[k]+=fit[k]
        results[name]=result
    first=all(results[f'plant{i}']['evaluation']['gate'] for i in (0,1));assert index['first_stage_passed']==first
    expected=['plant0','plant1']
    if first:
        expected+=['plant2','plant3']
        if all(results[f'plant{i}']['evaluation']['gate'] for i in range(4)):expected +=[f'conjugate{i}' for i in range(4)]
    assert index['performed']==expected and index['capability_gate']==(len(expected)==8 and all(results[n]['evaluation']['gate'] for n in expected))
    alljobs=[f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)];assert index['unrun']==[n for n in alljobs if n not in expected] and index['actual_fits']==0 and index['solution_claim'] is False
    for i in range(4):
        assert canonical_records[f'plant{i}']==canonical_records[f'conjugate{i}']
        if f'conjugate{i}' in results:assert results[f'plant{i}']['fit']['model_proto_sha256']==results[f'conjugate{i}']['fit']['model_proto_sha256']
    negative=0;firstresult=results['plant0'];prefix=read(OUT/'plant0/input.json')['rows']
    for kind in ['suffix_input','status_key','process']:
        try:
            if kind=='suffix_input':
                damaged=read(OUT/'plant0/input.json');damaged['suffix']=sources['plant0']['plain'];validate_input(damaged,prefix,ring)
            else:
                damaged=copy.deepcopy(firstresult)
                if kind=='process':damaged['reaped']=False
                elif damaged['fit']['q'] is None:damaged['evaluation']['gate']=True
                else:damaged['fit']['q'][0]=damaged['fit']['q'][1]
                validate_result(damaged,sources['plant0'],prep,ring)
        except AssertionError:negative+=1
        else:raise AssertionError('Damaged artifact accepted:'+kind)
    assert negative==3
    tiny_scope=read(HERE/'tiny_scope.json');assert tiny_scope['preflight_sha256']==sha(HERE/'preflight.json') and tiny_scope['code_sha256']==sha(HERE/'tiny_scope.py')
    # The initial "half plants" label overstates restricted-model positives.
    rng=random.Random(seed('tiny-oracles'));within=[];outside=[]
    for i in range(32):
        tiny=[rng.randrange(2) for _ in range(5)];order=rng.sample(range(3),3)
        if i%2==0:
            texts=[[rng.choice(tiny) for _ in range(4)] for _ in range(2)];rows,traces=physical(tiny,order,texts)
            (within if all(v[1]<3 for tr in traces for v in tr) else outside).append(i)
        else:rows=[[rng.randrange(3) for _ in range(4)] for _ in range(2)]
        assert rows==pre['oracles'][i]['rows']
    assert tiny_scope['within_strict_move_model']==within==[4,10,26,30] and tiny_scope['outside_strict_move_model']==outside
    encoded=read(OUT/'encoded_witness_audit.json');assert encoded['status']=='PASS_ALL_GIVEN_KEY_ENCODED_WITNESSES_NOT_RECOVERY' and encoded['code_sha256']==sha(HERE/'encoded_witness.py') and encoded['frozen_model_sha256']==sha(HERE/'model.py')
    assert encoded['total_constraints']==21564 and encoded['total_variables']==27272 and encoded['prefix_cells']==5504 and encoded['damaged_assignments_rejected']==3
    assert {v['case'] for v in encoded['records']}==set(alljobs)
    for rec in encoded['records']:
        folder=OUT/rec['case'];assert rec['input_sha256']==sha(folder/'input.json') and rec['source_sha256']==sha(folder/'source.json')
        if rec['case'] in results:assert rec['proto_sha256']==results[rec['case']]['fit']['model_proto_sha256']
    report=dict(status='PASS_SCOPED_CAPABILITY_AUDIT',fits=len(results),capability_gate=index['capability_gate'],actual_fits=0,all_given_source_cells=given_cells,mechanical_word_cases=words,backward_gap_equivalences=gapchecks,tiny_CP_oracles=32,tiny_generated_within_move_bound=len(within),tiny_generated_outside_move_bound=len(outside),canonical_conjugacies=4,events=events_checked,counters=counter_totals,damaged_artifacts_rejected=negative,encoded_witness_audit_sha256=sha(OUT/'encoded_witness_audit.json'),tiny_scope_sha256=sha(HERE/'tiny_scope.json'),index_sha256=sha(OUT/'index.json'),code_sha256=sha(__file__),seconds=time.monotonic()-started,scope='Physical and artifact/runtime audit; no native proof for UNKNOWN, no actual Noita fit or arbitrary input-ring recovery. Launch PIDs may differ from worker event PIDs.')
    with (OUT/'audit.json').open('x') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
