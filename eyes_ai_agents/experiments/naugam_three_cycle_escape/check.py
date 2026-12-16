import hashlib,importlib.util,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def decode(key,rows):
    result={}
    for n,row in rows.items():
        deck=key.copy();heads=[]
        for c in row:
            head=deck.index(c);heads.append(head);j=(head+33)%83
            deck[head],deck[j]=deck[j],deck[head];deck=deck[-8:]+deck[:-8]
        result[n]=heads
    return result
def bad(key,rows):return sum(h>=41 for w in decode(key,rows).values()for h in w)
def cycled(key,cycle):
    out=key.copy()
    for source,dest in zip(cycle,cycle[1:]+cycle[:1]):out[dest]=key[source]
    return out
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());prior_path=ROOT/'experiments/naugam_descent_limit/result.json'
    sources_path=ROOT/'experiments/naugam_descent_limit/sources.json';prior=json.loads(prior_path.read_bytes());sources=json.loads(sources_path.read_bytes())
    assert sha(prior_path)==rec['prior_sha256']and sha(sources_path)==rec['sources_sha256']and sha(ROOT/'data/corpus.json')==rec['corpus_sha256']
    assert sha(HERE/'run.py')==rec['code_sha256']and sha(ROOT/'experiments/naugam_local_basin/run.py')==rec['dependency_sha256']
    spec=importlib.util.spec_from_file_location('scan',HERE/'run.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan)
    # Independent ordered-tuple description: rotate each cycle so its minimum
    # is first; the remaining two orientations stay distinct.
    expected={cycle for cycle in itertools.permutations(range(83),3)if cycle[0]<min(cycle[1:])}
    indexed=[cycle for a,b,c in scan.TRIPLES for cycle in [(a,b,c),(a,c,b)]]
    assert len(indexed)==len(set(indexed))==183762 and set(indexed)==expected
    # Exhaust every permutation and every three-cycle of five selected slots,
    # embedded in the83-card evaluator with a short actual source prefix.
    small_rows={n:r[:3]for n,r in sources[0]['payload'].items()};small_indices=[i for i,c in enumerate(indexed)if max(c)<5]
    oracle_count=0
    for perm in itertools.permutations(range(5)):
        key=list(perm)+list(range(5,83));keys=[]
        for index in small_indices:
            physical=cycled(key,list(indexed[index]));generated=scan.batch(key,index,index+1)[0].tolist()
            assert physical==generated;keys.append(generated)
        values=scan.basin.score(keys,small_rows)
        assert values==[bad(k,small_rows)for k in keys];oracle_count+=len(keys)
    out=[]
    for trial in rec['trials']:
        old=prior['trials'][trial['prior_trial']];src=sources[old['source']];train={n:r[:src['cuts'][n]]for n,r in src['payload'].items()}
        initial=old['path'][-1]['key'];assert digest(initial)==trial['initial_key_sha256']and bad(initial,train)==trial['initial_score']
        assert sum(trial['histogram'].values())==trial['scanned']and trial['complete']==(trial['scanned']==183762)
        assert sum(v for k,v in trial['histogram'].items()if int(k)<trial['initial_score'])==trial['improving']
        best=cycled(initial,list(indexed[trial['best_index']]))
        assert best==trial['best_key']and bad(best,train)==trial['best_score']==min(map(int,trial['histogram']))
        for index,value in trial['samples']:assert bad(cycled(initial,list(indexed[index])),train)==value
        path=trial['path']
        for item in path:assert sorted(item['key'])==list(range(83))and bad(item['key'],train)==item['score']
        if path:
            assert path[0]['key']==best and path[0]['score']<trial['initial_score']
            for a,b in zip(path,path[1:]):
                key=a['key'].copy();i,j=b['swap'];key[i],key[j]=key[j],key[i]
                assert key==b['key']and b['score']<a['score']
            endpoint=path[-1]['key'];assert digest(endpoint)==trial['endpoint_key_sha256']
            if trial['stop']=='local_minimum':
                minimum=818
                for i,j in itertools.combinations(range(83),2):
                    key=endpoint.copy();key[i],key[j]=key[j],key[i];minimum=min(minimum,bad(key,train))
                assert minimum==trial['endpoint_neighbour_min']>=path[-1]['score']>0
            elif trial['stop']=='zero':assert path[-1]['score']==0
            words=decode(endpoint,src['payload'])
            assert sum(h>=41 for n,w in words.items()for h in w[src['cuts'][n]:])==trial['reserve_illegal']
            assert (endpoint==src['key'])==trial['exact_key']
            assert sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n]))==trial['source_head_mismatches']
        # Post-selection explanation only: each chosen3-cycle has three
        # decompositions into two transpositions. Score their first steps.
        first_scores=[]
        for i,j in itertools.combinations(indexed[trial['best_index']],2):
            key=initial.copy();key[i],key[j]=key[j],key[i];first_scores.append(bad(key,train))
        summary=dict(prior_trial=trial['prior_trial'],initial=trial['initial_score'],cycle=trial['best_score'],improving=trial['improving'],
            selected_cycle_first_swap_scores=first_scores,selected_cycle_minimum_uphill=min(first_scores)-trial['initial_score'],
            stop=trial['stop'],endpoint=path[-1]['score']if path else None,exact=trial.get('exact_key'),reserve_illegal=trial.get('reserve_illegal'))
        out.append(summary);print(summary,flush=True)
    audit=dict(status='PASS',result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),small_oracle_cases=oracle_count,
        cycle_count=len(indexed),trials=out,seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print('PASS',round(audit['seconds'],3),flush=True)
if __name__=='__main__':main()
