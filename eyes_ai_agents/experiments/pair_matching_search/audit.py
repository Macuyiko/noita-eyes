"""Independent standard-library scoring, source generation and witness audit."""
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def integer_maps(maps):return [{int(k):v for k,v in m.items()} for m in maps]

def chart_check(positions,n):
    m=n*(n-1)//2
    assert sorted(v for v in positions if v>=0)==list(range(m))
    assert all(v>=-1 for v in positions)

def weights(positions,mapping,n):
    pairs=list(itertools.combinations(range(n),2));w=[[0]*n for _ in range(n)];base=0
    for x,y in mapping.items():
        a=positions[x];b=positions[y];base+=int(a>=0)+int(b>=0)
        if a<0 or b<0:continue
        for u in pairs[a]:
            for v in pairs[b]:w[u][v]+=1
    return tuple(map(tuple,w)),base

@lru_cache(maxsize=4096)
def assignment(matrix):
    # Subset dynamic programming, independent of native augmenting paths.
    n=len(matrix);values=[-10**9]*(1<<n);values[0]=0;full=(1<<n)-1
    for mask in range(full):
        row=mask.bit_count();remaining=full^mask;value=values[mask]
        while remaining:
            bit=remaining&-remaining;col=bit.bit_length()-1;target=mask|bit
            score=value+matrix[row][col]
            if score>values[target]:values[target]=score
            remaining^=bit
    return values[full]

def error(positions,direct,n):
    total=0
    for mapping in direct:
        matrix,base=weights(positions,mapping,n);total+=base-assignment(matrix)
    assert total>=0;return total

def brute_error(positions,direct,n):
    pairs=list(itertools.combinations(range(n),2));total=0
    for mapping in direct:
        best=10**9
        for perm in itertools.permutations(range(n)):
            mismatch=0
            for a,b in mapping.items():
                source=set(pairs[positions[a]]) if positions[a]>=0 else set()
                target=set(pairs[positions[b]]) if positions[b]>=0 else set()
                mismatch+=int(bool(source))+int(bool(target))-len({perm[x] for x in source}&target)
            best=min(best,mismatch)
        total+=best
    return total

def replay(direct,positions,permutations,n):
    chart_check(positions,n);pairs=list(itertools.combinations(range(n),2))
    for mapping,perm in zip(direct,permutations):
        assert sorted(perm)==list(range(n))
        for a,b in mapping.items():
            assert (positions[a]<0)==(positions[b]<0)
            if positions[a]>=0:assert {perm[x] for x in pairs[positions[a]]}==set(pairs[positions[b]])

def regenerate(seed,sizes):
    rng=random.Random(seed);pairs=list(itertools.combinations(range(13),2));pair_index={p:i for i,p in enumerate(pairs)}
    labels=rng.sample(range(83),83);chart=[-1]*83
    for i,label in enumerate(labels[:78]):chart[label]=i
    allmaps=[];cards=[];auxactions=[]
    for j in range(4):
        p=list(range(13));a=list(range(5))
        if j<3:rng.shuffle(p);rng.shuffle(a)
        else:
            cycle=rng.sample(range(13),3)
            p[cycle[0]]=cycle[1];p[cycle[1]]=cycle[2];p[cycle[2]]=cycle[0]
        m={label:labels[pair_index[tuple(sorted(p[x] for x in pairs[i]))]] for i,label in enumerate(labels[:78])}
        for i,label in enumerate(labels[78:]):m[label]=labels[78+a[i]]
        allmaps.append(m);cards.append(p);auxactions.append(a)
    direct=[]
    for j,size in enumerate(sizes):direct.append({x:allmaps[j][x] for x in rng.sample(range(83),size)})
    selected=rng.sample([x for x in labels[:78] if allmaps[3][x]==x],8)+rng.sample(labels[78:],2)
    outside=next(x for x in rng.sample(range(13),13) if x not in cycle)
    first=labels[pair_index[tuple(sorted((cycle[0],outside)))]];second=allmaps[3][first];third=allmaps[3][second]
    other=next(x for x in rng.sample(labels[:78],78) if allmaps[3][x]!=x and x not in {first,second,third} and allmaps[3][x] not in {first,second,third})
    final={x:x for x in selected};final[first]=second;final[second]=third;final[other]=allmaps[3][other];direct.append(final)
    return chart,cards,auxactions,allmaps,direct,cycle

def auxiliaries(direct,total,count):
    graph=[set() for _ in range(total)]
    for m in direct:
        for x,y in m.items():graph[x].add(y);graph[y].add(x)
    remaining=set(range(total));components=[]
    while remaining:
        found={min(remaining)};queue=list(found)
        while queue:
            for x in graph[queue.pop()]-found:found.add(x);queue.append(x)
        components.append(found);remaining-=found
    possibilities={()}
    for c in components:
        possibilities|={tuple(sorted(set(old)|c)) for old in list(possibilities) if len(old)+len(c)<=count}
    return {v for v in possibilities if len(v)==count},sorted([sorted(c) for c in components],key=lambda c:c[0])

def preflight_check():
    pre=read('preflight.json');assert pre['status']=='PASS' and len(pre['tiny'])==8
    for k,case in enumerate(pre['tiny']):
        direct=integer_maps(case['direct']);costs=[]
        for chart in itertools.permutations(range(6)):
            value=brute_error(chart,direct,4);assert value==error(chart,direct,4);costs.append(value)
        assert costs==case['costs'] and min(costs)==case['minimum']
        assert (min(costs)==0)==case['positive']==(k<4)
    source=read('source.json');sizes=[len(m) for m in source['direct'][:3]]
    chart,cards,auxactions,full,direct,cycle=regenerate(682000,sizes)
    assert source['seed']==682000 and (chart,cards,auxactions,full,direct,cycle)==(source['positions'],source['permutations'],source['auxiliary_permutations'],integer_maps(source['full']),integer_maps(source['direct']),source['stutter_cycle'])
    assert digest(direct)==source['direct_sha256'] and digest(chart)==source['chart_sha256']
    replay(direct,chart,cards,13);assert error(chart,direct,13)==pre['known_chart_error']==0
    candidates,components=auxiliaries(direct,83,5)
    assert pre['components']==components and pre['auxiliary_sets']==len(candidates)
    assert tuple(i for i,v in enumerate(chart) if v<0) in candidates
    rng=random.Random(682001);labels=[i for i,v in enumerate(chart) if v>=0];pos=chart[:]
    assert len(pre['incremental_checks'])==256
    for k,record in enumerate(pre['incremental_checks']):
        a,b=rng.sample(labels,2);assert record[:2]==[a,b]
        pos[a],pos[b]=pos[b],pos[a];assert error(pos,direct,13)==record[2]
        if k%2==0:pos[a],pos[b]=pos[b],pos[a]
    return dict(status='PASS',tiny_charts=5760,brute_inner_permutations=24,incremental_states=256,
                source_known_error=0,source_auxiliary_sets=len(candidates)),direct

def fit_check(result,direct):
    assert result['direct_sha256']==digest(direct) and result['chart_sha256']==digest(result['positions'])
    assert result['workers']==16 and result['budget']==600 and result['source_truth_supplied'] is False
    assert (result['proposals_per_batch'],result['temperatures'],result['final_temperature'],result['guide_percent'])==(25000,[.5,1.,2.,4.],.05,70)
    candidates,components=auxiliaries(direct,83,5)
    assert result['auxiliary_sets']==len(candidates) and result['component_sizes']==sorted(map(len,components),reverse=True)
    assert len(result['workers_result'])==16
    for worker in result['workers_result']:
        j=worker['worker'];assert worker['seed']==68200000+j+1
        if worker['batches']==0:
            assert worker['proposals']==worker['fresh_restarts']==0 and worker['error']==10**9
            assert worker['positions']==[-1]*83
            continue
        positions=worker['positions'];chart_check(positions,13)
        assert tuple(i for i,p in enumerate(positions) if p<0) in candidates
        assert error(positions,direct,13)==worker['error']
        assert worker['proposals']<=25000*worker['batches']
        assert worker['fresh_restarts']==(worker['batches']+3)//4
    assert result['total_proposals']==sum(w['proposals'] for w in result['workers_result'])
    assert result['total_batches']==sum(w['batches'] for w in result['workers_result'])
    assert result['fresh_restarts']==sum(w['fresh_restarts'] for w in result['workers_result'])
    winner=min(result['workers_result'],key=lambda r:(r['error'],r['worker']))
    assert result['positions']==winner['positions'] and result['error']==winner['error']
    assert error(result['positions'],direct,13)==result['error']
    pairs=list(itertools.combinations(range(13),2));actual_score=0
    for m,p in zip(direct,result['permutations']):
        assert sorted(p)==list(range(13))
        for a,b in m.items():
            if result['positions'][a]>=0 and result['positions'][b]>=0:
                actual_score+=len({p[x] for x in pairs[result['positions'][a]]}&set(pairs[result['positions'][b]]))
    base=sum(int(result['positions'][a]>=0)+int(result['positions'][b]>=0) for m in direct for a,b in m.items())
    assert base-actual_score==result['error']
    assert result['status']==('WITNESS' if result['error']==0 else 'UNKNOWN')
    if result['error']==0:replay(direct,result['positions'],result['permutations'],13)

def actual():
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    out=[]
    for a,start,end,b,other in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        m={}
        for i in range(start,end):
            x=rows[a][i];y=rows[b][other+i-start]
            assert x not in m or m[x]==y;m[x]=y
        assert len(set(m.values()))==len(m);out.append(m)
    return out

def main():
    start=time.perf_counter();pre,direct=preflight_check()
    if '--preflight' in sys.argv:
        pre['seconds']=time.perf_counter()-start
        (HERE/'calibration_audit.json').write_text(json.dumps(pre,indent=2)+'\n',encoding='utf-8');print(json.dumps(pre),flush=True);return
    receipt=read('result.json')
    for name,h in receipt['hashes'].items():assert sha(ROOT/name)==h,name
    source=read('source_fit.json');fit_check(source,direct)
    # Post-evaluation diagnostic only; never fed back into any search or gate.
    truth=read('source.json')['positions'];candidate=source['positions']
    pairlist=list(itertools.combinations(range(13),2));matrix=[[0]*13 for _ in range(13)]
    for a,b in zip(candidate,truth):
        if a>=0 and b>=0:
            for u in pairlist[a]:
                for v in pairlist[b]:matrix[u][v]+=1
    alignment=dict(incidence_matches_under_best_card_renaming=assignment(tuple(map(tuple,matrix))),
                   possible_incidence_matches=156,auxiliary_overlap=sum(a<0 and b<0 for a,b in zip(candidate,truth)),
                   supplied_to_fitter=False,interpretation='diagnostic, not planted-key recovery or uniqueness')
    gate=source['status']=='WITNESS';assert receipt['source_gate']==gate and receipt['target_admitted']==gate
    target=None
    if gate:target=read('target_fit.json');fit_check(target,actual())
    else:assert not (HERE/'target_fit.json').exists()
    result=dict(status='PASS',seconds=time.perf_counter()-start,calibration=pre,source_gate=gate,
                source_error=source['error'],target_error=target['error'] if target else None,
                source_truth_alignment=alignment,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
