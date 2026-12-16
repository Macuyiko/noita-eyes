"""Independent projections/set-neighbor search and raw certificate verifier."""
import copy,hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def neighbors(full,names,ranges):
    rows={name:row[start:stop] for name,row,(start,stop) in zip(names,full,ranges)};adj={c:set() for c in range(83)}
    for a,b in itertools.combinations(range(83),2):
        bad=False
        for row in rows.values():
            filtered=[c for c in row if c==a or c==b]
            if any(x==y for x,y in zip(filtered,filtered[1:])):bad=True;break
        if bad:adj[a].add(b);adj[b].add(a)
    return adj,sorted(set(c for row in rows.values() for c in row))
def search(adj,eligible):
    best=[];starts=0
    for first in eligible:
        starts+=1;chosen=[first];remaining=set(eligible)&adj[first]
        while remaining and len(chosen)<31:
            nextone=min(remaining,key=lambda c:(-len(remaining&adj[c]),c));chosen.append(nextone);remaining&=adj[nextone]
        if len(chosen)>len(best):best=chosen
        if len(best)>=31:break
    return best,starts
def verify_witness(full,names,ranges,witness,certificates):
    assert len(witness)==len(set(witness)) and len(witness)>=1
    expected={tuple(sorted((a,b))) for a,b in itertools.combinations(witness,2)};actual={}
    limits=dict(zip(names,ranges));corpus=dict(zip(names,full))
    for cert in certificates:
        a,b=cert['a'],cert['b'];assert 0<=a<b<83 and (a,b) in expected and (a,b) not in actual
        assert cert['panel'] in limits;start,stop=limits[cert['panel']];row=corpus[cert['panel']];i,j=cert['endpoints'];assert start<=i<j<stop and cert['interval']==[i,j+1]
        repeated=cert['repeated'];assert repeated in [a,b] and row[i]==row[j]==repeated
        assert all(c not in [a,b] for c in row[i+1:j]);actual[a,b]=cert
    assert set(actual)==expected
    observed={c for row,(start,stop) in zip(full,ranges) for c in row[start:stop]};assert set(witness)<=observed
    return len(expected)
def main():
    report=read(HERE/'report.json');pre=read(HERE/'preflight.json');corpus=ROOT/'data/corpus.json';assert sha(corpus)==report['corpus_sha256']==pre['corpus_sha256'];assert report['graph_searches']==68 and not report['solution_claim']
    for name,h in report['code'].items():assert sha(HERE/name)==h
    assert sha(HERE/'preflight.json')==report['preflight_sha256'];data=read(corpus);names=data['names'];full=[data['full'][n] for n in names];controlfile=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(controlfile)==report['controls_source_sha256'];controls={c['index']:c['rows'] for c in read(controlfile)['controls']}
    counts=dict(actual_pair_certificates=0,control_pair_certificates=0,transported_pair_certificates=0,graphs=0,plant_pool_pairs=0,plant_decoded_cells=0);actualgraphs={}
    def check_scope(rows,scope):
        policy=scope['policy'];part=scope['part'];ranges=[[policy,2*len(r)//3 if part=='prefix' else len(r)] for r in rows];assert ranges==scope['ranges'] and sum(b-a for a,b in ranges)==scope['cells']
        adj,eligible=neighbors(rows,names,ranges);assert eligible==scope['eligible'];best,starts=search(adj,eligible);assert best==scope['search']['witness'] and starts==scope['search']['starts'] and len(best)==scope['search']['lower_bound'];assert scope['search']['found_target']==(len(best)>=31)
        assert scope['conclusion']==('EXCLUDES_K_LE_30' if len(best)>=31 else 'LOWER_BOUND_ONLY_CAP30_UNKNOWN')
        bitgraph=[hex(sum(1<<b for b in adj[a])) for a in range(83)];assert digest(bitgraph)==scope['graph_sha256'] and sum(map(len,adj.values()))//2==scope['incompatible_pairs'];counts['graphs']+=1
        pairs=verify_witness(rows,names,ranges,best,scope['certificates']);return adj,pairs
    for name,scope in report['actual'].items():
        graph,pairs=check_scope(full,scope);actualgraphs[name]=graph;counts['actual_pair_certificates']+=pairs
    for control in report['controls']:
        rows=controls[control['index']];assert digest(rows)==control['raw_sha256'];p=control['bijection'];assert sorted(p)==list(range(83))
        assert rows==[[p[c] for c in row] for row in full]
        assert all(rows[i][0]==full[i][0] for i in range(9)) and p[66]==66 and p[5]==5
        for name,scope in control['scopes'].items():
            adj,pairs=check_scope(rows,scope);counts['control_pair_certificates']+=pairs
            for a in range(83):assert adj[p[a]]=={p[b] for b in actualgraphs[name][a]}
            transported=scope['transported_actual'];assert transported['witness']==[p[c] for c in report['actual'][name]['search']['witness']]
            counts['transported_pair_certificates']+=verify_witness(rows,names,scope['ranges'],transported['witness'],transported['certificates'])
    # Full mechanical known sources, not proof of recovered cipher keys.
    assert pre['tiny_cyclic_cases']==66157 and pre['exhaustive_graph_cases']==1099 and len(pre['plants'])==16
    for plant in pre['plants']:
        pools=plant['pools'];k=plant['k'];assert k==len(pools) and sorted(sum(pools,[]))==list(range(83));inverse={c:j for j,pool in enumerate(pools) for c in pool}
        assert digest(dict(pools=pools,panel_orders=plant['panel_orders'],panel_phases=plant['panel_phases']))==plant['key_sha256']
        for panel,(raw,plain,orders,phases) in enumerate(zip(plant['raw_rows'],plant['plain'],plant['panel_orders'],plant['panel_phases'])):
            assert [inverse[c] for c in raw]==plain;counts['plant_decoded_cells']+=len(raw)
            for c in range(k):
                assert sorted(orders[c])==sorted(pools[c]);projected=[v for v in raw if v in pools[c]];expected=[orders[c][(phases[c]+j)%len(orders[c])] for j in range(len(projected))];assert projected==expected
                for a,b in itertools.combinations(pools[c],2):
                    pair=[v for v in raw if v==a or v==b];assert all(x!=y for x,y in zip(pair,pair[1:]));counts['plant_pool_pairs']+=1
        ranges=[[plant['policy'],len(row)] for row in plant['full_rows']];adj,eligible=neighbors(plant['full_rows'],names,ranges);best,starts=search(adj,eligible);assert best==plant['search']['witness'] and starts==plant['search']['starts'] and len(best)<=k
    # Same raw-certificate verifier sees actual damaged certificates/witnesses.
    scope=report['actual']['h0_prefix'];w=scope['search']['witness'];certs=scope['certificates'];negative=[]
    for damage in ['endpoint','interval','duplicate_label']:
        bad=copy.deepcopy(certs);labels=w.copy()
        if damage=='endpoint':bad[0]['endpoints'][1]=bad[0]['endpoints'][0]
        if damage=='interval':bad[0]['interval'][1]-=1
        if damage=='duplicate_label':labels[-1]=labels[0]
        try:verify_witness(full,names,scope['ranges'],labels,bad)
        except AssertionError:negative.append(damage)
        else:raise AssertionError('Accepted damaged '+damage)
    result=dict(status='PASS',counts=counts,negative_checks=negative,report_sha256=sha(HERE/'report.json'),preflight_sha256=sha(HERE/'preflight.json'),code_sha256=sha(HERE/'check.py'),actual_summary={name:dict(witness_size=len(s['search']['witness']),cells=s['cells'],incompatible_pairs=s['incompatible_pairs'],conclusion=s['conclusion']) for name,s in report['actual'].items()},scope='All68graphs independently rebuilt/researched, allactual/control/transported rawpaircertificates verified, all16knownsources replayed. Exactconditional fixedcyclicpool cap bound only; invariantcontrols no statistical evidence.')
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
