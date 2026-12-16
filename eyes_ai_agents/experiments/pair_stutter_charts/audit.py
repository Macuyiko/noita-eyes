"""Independent standard-library audit; no constructor, moves or producer import."""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('independent_pair_audit',ROOT/'experiments/pair_matching_search/audit.py')
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def maps(value):return [{int(k):v for k,v in m.items()} for m in value]
def rank(a,b,n):
    if a>b:a,b=b,a
    assert a!=b;return a*(2*n-a-1)//2+b-a-1

def cycles(p):
    remaining=set(range(len(p)));out=[]
    while remaining:
        first=min(remaining);c=[first];v=p[first]
        while v!=first:c.append(v);v=p[v]
        remaining-=set(c);out.append(c)
    return out

def type_inventory(n):
    # Enumerate multiplicities of cycle sizes, rather than sorted partitions.
    result=[]
    def visit(size,left,selected):
        if size>n:
            if left==0:result.append(tuple(selected))
            return
        for count in range(left//size+1):visit(size+1,left-count*size,selected+[size]*count)
    visit(1,n,[]);return set(result)

def verify_templates(templates,n):
    assert {tuple(t['type']) for t in templates}==type_inventory(n)
    assert len(templates)==len(type_inventory(n))
    pairs=list(itertools.combinations(range(n),2))
    for t in templates:
        p=t['permutation'];assert sorted(p)==list(range(n))
        assert sorted(map(len,cycles(p)))==t['type']
        q=[rank(p[a],p[b],n) for a,b in pairs];assert q==t['slots']
        assert [i for i,j in enumerate(q) if i==j]==t['fixed']
        f=t['type'].count(1);assert len(t['fixed'])==f*(f-1)//2+t['type'].count(2)
        orbits=cycles(q);first=[];second=[]
        for orbit in orbits:
            for j,s in enumerate(orbit):
                if len(orbit)>=3:first.append((s,{orbit[j],orbit[(j+1)%len(orbit)],orbit[(j+2)%len(orbit)]}))
                if len(orbit)>=2:second.append((s,{orbit[j],orbit[(j+1)%len(orbit)]}))
        expected=sorted([s,t0] for s,x in first for t0,y in second if not x&y)
        assert expected==t['frames']

def valid(pos,stutter,cardperm,n):
    A.chart_check(pos,n);pairs=list(itertools.combinations(range(n),2))
    for a,b in stutter.items():
        assert (pos[a]<0)==(pos[b]<0)
        if pos[a]>=0:assert {cardperm[x] for x in pairs[pos[a]]}==set(pairs[pos[b]])
        else:assert a==b

def canonical(pos,n):
    pairs=list(itertools.combinations(range(n),2))
    return min(tuple(rank(p[a],p[b],n) for a,b in [pairs[s] for s in pos]) for p in itertools.permutations(range(n)))

def preflight_check():
    pre=read('preflight.json');templates=read('templates.json');verify_templates(templates,13);assert len(templates)==101
    for case in pre['tiny']:
        n=4;pairs=list(itertools.combinations(range(n),2));stutter={int(k):v for k,v in case['stutter'].items()}
        good=set();count=0
        for chart in itertools.permutations(range(6)):
            for p in itertools.permutations(range(4)):
                if all({p[x] for x in pairs[chart[a]]}==set(pairs[chart[b]]) for a,b in stutter.items()):
                    good.add(canonical(chart,4));count+=1;break
        assert count==case['valid_charts'] and case['exhaustive_charts']==720
        assert [list(c) for c in sorted(good)]==case['canonical_classes']
        assert bool(good)==(case['fixed_count']==0)
        # Independently enumerate the constructor's canonical actions and all
        # their fixed/path/free placements; don't rely only on its stored assertion.
        representatives={}
        for p in itertools.permutations(range(4)):
            typ=tuple(sorted(map(len,cycles(p))))
            representatives[typ]=min(representatives.get(typ,p),p)
        represented=set();fixed=[x for x,y in stutter.items() if x==y]
        for p in representatives.values():
            q=[rank(p[a],p[b],4) for a,b in pairs];fslots=[i for i,v in enumerate(q) if i==v]
            for injection in itertools.permutations(fslots,len(fixed)):
                for s,t0 in itertools.product(range(6),repeat=2):
                    slots=[s,q[s],q[q[s]],t0,q[t0]]
                    if len(set(slots))!=5:continue
                    chart=[-1]*6
                    for label,slot in zip(fixed,injection):chart[label]=slot
                    for label,slot in zip([0,1,2,3,4],slots):chart[label]=slot
                    if len({v for v in chart if v>=0})!=5+len(fixed):continue
                    free=[i for i,v in enumerate(chart) if v<0]
                    unused=set(range(6))-{v for v in chart if v>=0}
                    for rest in itertools.permutations(sorted(unused)):
                        completed=chart[:]
                        for label,slot in zip(free,rest):completed[label]=slot
                        represented.add(canonical(completed,4))
        assert represented==good
    assert len(pre['tiny'])==2
    kinds={};checked_scores=0
    for c in pre['move_checks']:
        t=templates[c['type']];r=c['r'];stutter={int(k):v for k,v in c['stutter'].items()}
        assert len(t['fixed'])>=r and t['frames']
        valid(c['before'],stutter,t['permutation'],13);valid(c['after'],stutter,t['permutation'],13)
        assert [i for i,p in enumerate(c['before']) if p<0]==[i for i,p in enumerate(c['after']) if p<0]==list(range(78,83))
        changed=[i for i,(a,b) in enumerate(zip(c['before'],c['after'])) if a!=b];kind=c['kind'];kinds[str(kind)]=kinds.get(str(kind),0)+1
        if kind<0:assert not changed
        if kind in (0,1):
            assert len(changed)==2;a,b=changed
            assert (c['before'][a],c['before'][b])==(c['after'][b],c['after'][a])
        if kind==1:assert c['mode']<70
        if kind in (2,3):
            assert (90<=c['mode']<95) if kind==2 else c['mode']>=95
            group=set(range(r,r+3)) if kind==2 else set(range(r+3,r+5))
            constrained=set(stutter)|set(stutter.values())
            assert not ((constrained-group)&set(changed))
        if 'error' in c:
            assert A.error(c['after'],maps(c['primary_maps']),13)==c['error'];checked_scores+=1
    assert pre['type_counts']=={str(r):sum(len(t['fixed'])>=r and bool(t['frames']) for t in templates) for r in (7,8,9,10)}
    assert len(pre['move_checks'])==32*sum(pre['type_counts'].values())
    source=read('source.json');chart,cards,auxactions,full,direct,cycle=A.regenerate(684000,[len(m) for m in source['direct'][:3]])
    assert (chart,cards,auxactions,full,direct,cycle)==(source['positions'],source['permutations'],source['auxiliary_permutations'],maps(source['full']),maps(source['direct']),source['stutter_cycle'])
    assert source['seed']==684000 and A.digest(direct)==source['direct_sha256'] and A.digest(chart)==source['chart_sha256']
    # Independent explicit conjugation into ascending canonical cycles.
    original_cycles=sorted(cycles(cards[3]),key=lambda c:(len(c),min(c)));rename={};offset=0
    for c in original_cycles:
        for j,v in enumerate(c):rename[v]=offset+j
        offset+=len(c)
    pairs=list(itertools.combinations(range(13),2));normal=[rank(rename[pairs[s][0]],rename[pairs[s][1]],13) if s>=0 else -1 for s in chart]
    assert normal==pre['normalized_source_chart']
    t=templates[pre['normalized_source_type']]
    assert t['type']==list(map(len,original_cycles));valid(normal,direct[3],t['permutation'],13)
    assert A.error(normal,direct,13)==pre['known_source_error']==0
    aux,components=A.auxiliaries(direct,83,5)
    assert len(aux)==pre['source_auxiliary_sets'] and components==pre['source_components']
    for subset in aux:assert all(x==y for x,y in direct[3].items() if x in subset)
    return dict(status='PASS',tiny_charts=1440,move_transitions=len(pre['move_checks']),move_kinds=kinds,independent_objective_states=checked_scores,type_counts=pre['type_counts'],source_known_error=0),templates,direct

def fit_check(result,direct,templates):
    assert result['direct_sha256']==A.digest(direct) and result['chart_sha256']==A.digest(result['positions'])
    assert (result['workers'],result['budget'],result['proposals_per_batch'])==(16,600,25000)
    assert result['source_truth_supplied'] is False and result['temperatures']==[.5,1.,2.,4.] and result['final_temperature']==.05
    assert result['proposal_percentages']==[70,20,5,5] and result['max_move_attempts']==16
    aux,components=A.auxiliaries(direct,83,5)
    assert len(aux)==result['auxiliary_sets'] and result['component_sizes']==sorted(map(len,components),reverse=True)
    fixed={x for x,y in direct[3].items() if x==y}
    assert result['eligible_type_counts']=={str(r):sum(len(t['fixed'])>=r and bool(t['frames']) for t in templates) for r in {len(fixed-set(a)) for a in aux}}
    assert len(result['workers_result'])==16
    for w in result['workers_result']:
        assert (w['seed'],w['restart_seed'])==(68400001+w['worker'],68410001+w['worker'])
        assert sum(w['type_trials'].values())==w['batches']
        assert sum(w['kinds'])==w['proposals'] and w['proposals']<=25000*w['batches']
        assert w['fresh_restarts']==(w['batches']+3)//4
        if w['batches']==0:assert w['type']==-1 and w['error']==10**9;continue
        t=templates[w['type']];valid(w['positions'],direct[3],t['permutation'],13)
        assert tuple(i for i,p in enumerate(w['positions']) if p<0) in aux
        assert A.error(w['positions'],direct[:3],13)==w['error']
    winner=min(result['workers_result'],key=lambda w:(w['error'],w['worker']))
    assert (result['positions'],result['type'],result['error'])==(winner['positions'],winner['type'],winner['error'])
    assert result['total_batches']==sum(w['batches'] for w in result['workers_result'])
    assert result['total_proposals']==sum(w['proposals'] for w in result['workers_result'])
    assert result['fresh_restarts']==sum(w['fresh_restarts'] for w in result['workers_result'])
    assert result['permutations'][3]==templates[result['type']]['permutation']
    for j,p in enumerate(result['permutations']):
        assert sorted(p)==list(range(13))
        matrix,base=A.weights(result['positions'],direct[j],13)
        score=sum(matrix[u][p[u]] for u in range(13))
        assert score==A.assignment(matrix)
    assert A.error(result['positions'],direct,13)==result['error']
    assert result['status']==('WITNESS' if result['error']==0 else 'UNKNOWN')
    if result['error']==0:A.replay(direct,result['positions'],result['permutations'],13)

def main():
    start=time.perf_counter();calibration,templates,direct=preflight_check()
    if '--preflight' in sys.argv:
        calibration['seconds']=time.perf_counter()-start
        (HERE/'calibration_audit.json').write_text(json.dumps(calibration,indent=2)+'\n',encoding='utf-8');print(json.dumps(calibration),flush=True);return
    receipt=read('result.json')
    for name,h in receipt['hashes'].items():assert sha(ROOT/name)==h,name
    source=read('source_fit.json');fit_check(source,direct,templates);gate=source['status']=='WITNESS'
    assert receipt['source_gate']==gate and receipt['target_admitted']==gate
    target=None
    if gate:target=read('target_fit.json');fit_check(target,A.actual(),templates)
    else:assert not (HERE/'target_fit.json').exists()
    result=dict(status='PASS',seconds=time.perf_counter()-start,calibration=calibration,source_gate=gate,source_error=source['error'],target_error=target['error'] if target else None,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'),audit_helper_sha256=sha(Path(A.__file__)))
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
