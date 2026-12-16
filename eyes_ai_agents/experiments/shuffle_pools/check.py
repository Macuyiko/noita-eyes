"""Independent boundary-residue/tree verifier and bag-set automaton oracle."""
from fractions import Fraction
from functools import lru_cache
import copy,hashlib,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def mask_phase(sequence,size):
    allowed=(1<<size)-1;last={}
    for j,c in enumerate(sequence):
        if c in last:
            i=last[c];distance=j-i
            if distance<size:
                offset=(i+1)%size;bits=(1<<distance)-1;allowed&=((bits<<offset)|(bits>>(size-offset)))&((1<<size)-1)
                if not allowed:return None
        last[c]=j
    return (allowed&-allowed).bit_length()-1
def prepare_positions(rows):
    result=[]
    for row in rows:
        positions={c:[] for c in range(83)}
        for j,c in enumerate(row):positions[c].append(j)
        result.append(positions)
    return result
def proof(positions,pool):
    phases=[]
    for panel,pos in enumerate(positions):
        occurrences=sorted((i,c) for c in pool for i in pos[c]);sequence=[c for _,c in occurrences];offset=mask_phase(sequence,len(pool))
        if offset is None:return False,panel
        phases.append(offset)
    return True,phases
def header(r):
    assert r['node_count']==len(r['nodes'])<=r['node_cap']==200000 and r['time_cap']==10.
    if not r['complete']:
        assert r['maxima'] is None and r['dual_fraction'] is None and r['integer_lower_bound'] is None and r['conclusion']=='UNKNOWN_INCOMPLETE'
        assert r['stop_reason'] in ['NODE_LIMIT','TIME_LIMIT']
        if r['stop_reason']=='NODE_LIMIT':assert r['node_count']==r['node_cap']
        else:assert r['seconds']>=10.
    else:assert r['stop_reason'] is None and r['seconds']<=10.
def validate(r,full):
    header(r);ranges=[[r['policy'],2*len(row)//3 if r['part']=='prefix' else len(row)] for row in full];assert ranges==r['ranges'];rows=[row[a:b] for row,(a,b) in zip(full,ranges)];assert sum(map(len,rows))==r['cells'] and digest(full)==r['raw_full_sha256']
    universe=sorted(set(sum(rows,[])));assert universe==r['universe'];positions=prepare_positions(rows);adj={c:set() for c in universe};pairproof={}
    for i,a in enumerate(universe):
        for b in universe[i+1:]:
            valid,p=proof(positions,[a,b])
            if valid:adj[a].add(b);adj[b].add(a);pairproof[a,b]=p
    assert {str(c):sorted(adj[c]) for c in universe}==r['pair_neighbors'];assert r['pair_prechecks']==len(universe)*(len(universe)-1)//2
    cursor=0;families=[];maximum={c:1 for c in universe}
    class EndPartial(Exception):pass
    def walk(prefix,candidates):
        nonlocal cursor
        for i,c in enumerate(candidates):
            if cursor==len(r['nodes']):
                assert not r['complete'];raise EndPartial()
            record=r['nodes'][cursor];pool=prefix+[c];assert record['pool']==pool;cursor+=1
            if len(pool)==1:valid,p=True,[0]*len(rows)
            elif len(pool)==2:valid,p=True,pairproof[tuple(pool)]
            else:valid,p=proof(positions,pool)
            assert record['valid']==valid
            if valid:
                assert record['phases']==p and 'bad_panel' not in record;families.append(tuple(pool))
                for v in pool:maximum[v]=max(maximum[v],len(pool))
                walk(pool,[v for v in candidates[i+1:] if v in adj[c]])
            else:assert record['bad_panel']==p and 'phases' not in record
    try:walk([],universe)
    except EndPartial:pass
    assert cursor==len(r['nodes']) and len(families)==r['valid_pool_count'] and digest([list(p) for p in families])==r['valid_family_sha256']
    if r['complete']:
        expected=[maximum[c] for c in universe];assert r['maxima']==expected;den=math.lcm(*expected);weights={c:den//maximum[c] for c in universe}
        assert all(sum(weights[c] for c in p)<=den for p in families);total=Fraction(sum(weights.values()),den);assert [total.numerator,total.denominator]==r['dual_fraction'] and math.ceil(total)==r['integer_lower_bound'];assert r['conclusion']==('EXCLUDES_K_LE_30' if total>30 else 'UNKNOWN_FOR_CAP30')
    return dict(nodes=cursor,valid_pools=len(families),complete=r['complete'],universe=universe,families=families,maxima=maximum if r['complete'] else None)
def bag_automaton(sequence,pool):
    mapping={c:1<<i for i,c in enumerate(pool)};allmembers=(1<<len(pool))-1;states=set(range(1<<len(pool)))
    for c in sequence:
        bit=mapping[c];states={((state or allmembers)^bit) for state in states if (state or allmembers)&bit}
        if not states:return False
    return bool(states)
def main():
    started=time.monotonic();report=read(OUT/'report.json');bindings=read(OUT/'bindings.json');pre=read(HERE/'preflight.json');assert sha(OUT/'bindings.json')==report['bindings_sha256'] and not report['solution_claim'];assert pre['status']=='PASS_NECESSITY_ENUMERATION'
    for f,h in bindings['code'].items():assert sha(HERE/f)==h
    assert sha(HERE/'preflight.json')==bindings['preflight_sha256'];corpus=ROOT/'data/corpus.json';assert sha(corpus)==bindings['corpus_sha256']==pre['corpus_sha256'];data=read(corpus);full=[data['full'][n] for n in data['names']];controlfile=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(controlfile)==bindings['controls_source_sha256'];controls={f'control{c["index"]}':c['rows'] for c in read(controlfile)['controls']}
    summaries=[];actual={};counts=dict(nodes=0,valid_partial_pools=0,complete_graphs=0,source_cells=0,source_subsets=0,tiny_words=0,tiny_pool_predicates=0)
    for record in report['results']:
        assert sha(OUT/record['path'])==record['sha256'];r=read(OUT/record['path']);rows=full if r['case']=='actual' else controls[r['case']];v=validate(r,rows);counts['nodes']+=v['nodes'];counts['valid_partial_pools']+=v['valid_pools'];counts['complete_graphs']+=int(v['complete'])
        for field in ['complete','conclusion','dual_fraction','integer_lower_bound','seconds']:assert record[field]==r[field]
        if r['case']=='actual':actual[r['policy'],r['part']]=(r,v)
        else:
            p=r['bijection'];assert sorted(p)==list(range(83)) and rows==[[p[c] for c in row] for row in full];origin,ov=actual[r['policy'],r['part']];assert origin['complete']
            if r['complete']:
                assert {tuple(sorted(p[c] for c in group)) for group in ov['families']}==set(v['families']);assert all(v['maxima'][p[c]]==ov['maxima'][c] for c in ov['universe']);assert r['dual_fraction']==origin['dual_fraction']
        summaries.append(dict(case=r['case'],policy=r['policy'],part=r['part'],complete=r['complete'],conclusion=r['conclusion'],nodes=v['nodes'],valid_pools=v['valid_pools'],dual_fraction=r['dual_fraction']));print('AUDITED',r['case'],r['policy'],r['part'],r['conclusion'],flush=True)
    expected_unrun={(case,policy,part) for case in controls for (policy,part),(r,_) in actual.items() if not r['complete']};assert {(u['case'],u['policy'],u['part']) for u in report['unrun_controls']}==expected_unrun
    assert report['graphs_run']==len(summaries)==4+16*sum(r['complete'] for r,_ in actual.values())
    # Independently replay exhaustive small bag-state automata, not block slicing.
    for n in range(1,6):
        for word in itertools.product(range(n),repeat=6):
            family={}
            for bits in range(1,1<<n):
                pool=[c for c in range(n) if bits&(1<<c)];sequence=[c for c in word if c in pool];valid=bag_automaton(sequence,pool);assert valid==(mask_phase(sequence,len(pool)) is not None);counts['tiny_pool_predicates']+=1
                if valid:family[bits]=pool
            maxima={c:max(len(p) for p in family.values() if c in p) for c in range(n)};dual=sum((Fraction(1,maxima[c]) for c in range(n)),Fraction(0))
            @lru_cache(None)
            def minimum(mask):
                if not mask:return 0
                bit=mask&-mask;return 1+min(minimum(mask^p) for p in family if p&bit and p&mask==p)
            assert dual<=minimum((1<<n)-1);counts['tiny_words']+=1
    for plant in pre['plants']:
        pools=plant['pools'];assert sorted(sum(pools,[]))==list(range(83)) and digest(pools)==plant['key_sha256'];inverse={c:i for i,p in enumerate(pools) for c in p};rg=random.Random(120900+plant['policy']*8+plant['index'])
        for raw,plain,traces,complete in zip(plant['raw_rows'],plant['plain'],plant['round_traces'],plant['full_rows']):
            assert [inverse[c] for c in raw]==plain;counts['source_cells']+=len(raw);bags=[];used=[0]*len(pools)
            for pool,trace in zip(pools,traces):
                assert sorted(trace['initial_order'])==sorted(pool) and 0<=trace['initial_skip']<len(pool);assert all(sorted(round_)==sorted(pool) for round_ in trace['refills']);bags.append(trace['initial_order'][trace['initial_skip']:].copy())
            for c,actualsymbol in zip(plain,raw):
                if not bags[c]:bags[c]=traces[c]['refills'][used[c]].copy();used[c]+=1
                assert bags[c].pop(0)==actualsymbol
            assert all(n==len(t['refills']) for n,t in zip(used,traces));assert complete[plant['policy']:]==raw
        positions=prepare_positions(plant['raw_rows'])
        for pool in pools:
            assert proof(positions,pool)[0]
            subsets=list(itertools.chain.from_iterable(itertools.combinations(pool,k) for k in range(1,len(pool)+1))) if len(pool)<=8 else [tuple(c for c in pool if rg.randrange(2)) for _ in range(256)]
            for subset in subsets:
                if subset:assert proof(positions,subset)[0];counts['source_subsets']+=1
    # Reject all four corrupt certificate kinds on the actual validation path.
    original=read(OUT/report['results'][0]['path']);negative=[]
    for damage in ['phase','maxpool','bound','tree']:
        bad=copy.deepcopy(original)
        if damage=='phase':bad['nodes'][0]['phases'][0]=len(bad['nodes'][0]['pool'])
        if damage=='maxpool':bad['maxima']=[0]*len(bad['universe'])
        if damage=='bound':bad['dual_fraction']=[999999,1]
        if damage=='tree':bad['nodes'][0]['pool']=[99]
        try:validate(bad,full)
        except (AssertionError,KeyError,IndexError):negative.append(damage)
        else:raise AssertionError('Accepted damaged '+damage)
    result=dict(status='PASS',summary=summaries,counts=counts,negative_checks=negative,report_sha256=sha(OUT/'report.json'),bindings_sha256=sha(OUT/'bindings.json'),preflight_sha256=sha(HERE/'preflight.json'),code_sha256=sha(HERE/'check.py'),seconds=time.monotonic()-started,scope='Independent boundary-residue/subtree audit, explicit UNKNOWN for incomplete families, tiny bag-set automata/minpartition and fullknownbag replay. No pool/key/plaintext/language recovery or capexclusion from partial maxima.')
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
