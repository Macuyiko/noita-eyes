"""Independent BFS, direct scores and exhaustive tiny context checks."""
import collections,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
from experiments.polyphonic_pair_blocks.audit_helpers import source_counts,validate
from .order import reconstruct,physical
sha=lambda b:hashlib.sha256(b).hexdigest()

def graph(key):
    degree=collections.Counter(key);adj={v:set() for v in degree}
    for a,b in zip(key[::2],key[1::2]):adj[a].add(b);adj[b].add(a)
    seen=set();todo={next(iter(degree))}
    while todo:
        seen.update(todo);todo=set.union(*(adj[v] for v in todo))-seen
    return dict(odd=sorted(v for v,n in degree.items() if n%2),connected=len(seen)==len(degree))

def brute(rows,texts,pairs):
    for C in itertools.permutations(range(len(pairs))):
        for lower in sorted(set(pairs[C[0]])):
            current=pairs[C[0]][1] if lower==pairs[C[0]][0] else pairs[C[0]][0]
            F=[current]
            for c in C[1:]:
                a,b=pairs[c]
                if current==a:current=b
                elif current==b:current=a
                else:break
                F.append(current)
            else:
                if physical(rows,list(C),F)==texts:return True
    return False

def tiny_order_checks():
    cases=[]
    for n in (3,4,5):
        C=list(reversed(range(n)));rows=[list(range(n))+[1,0],list(reversed(range(n)))+[1,0]]
        for kind in range(3):
            F=[i%(kind+1) for i in range(n)];q={c:i for i,c in enumerate(C)}
            pairs=[[F[q[c]],F[q[c]-1]] for c in range(n)];plain=physical(rows,C,F)
            good=reconstruct(rows,plain,pairs);assert brute(rows,plain,pairs) and good['status']=='SAT'
            assert physical(rows,good['witness']['C'],good['witness']['F'])==plain
            bad=[list(row) for row in plain];bad[0][2]=99
            wrong=reconstruct(rows,bad,pairs);assert not brute(rows,bad,pairs) and wrong['status']=='UNSAT_LEARNED_MAP_AND_TEXT'
            cases.append(dict(n=n,kind=kind,positive=good['status'],negative=wrong['status']))
    return cases

def trace_audit(path,rows,m,lang):
    t=np.load(path);_,probs,scoregram,cache=source_counts(lang,m,sha)
    current=t['initial'].tolist();_,score=validate(rows,current,m,probs,scoregram)
    assert abs(score-float(t['initial_score']))<1e-6 and graph(current)==dict(odd=[],connected=True)
    best=score;bestkey=list(current);stats=[0]*6
    for k in range(len(t['trialkeys'])):
        trial=t['trialkeys'][k].tolist();state=t['statekeys'][k].tolist();skip,valid_graph,accepted=map(bool,t['flags'][k]);kind,i,j=map(int,t['meta'][k]);stats[kind]+=1
        info=graph(trial);assert not info['odd']
        before,trialscore,after,bestscore=map(float,t['scores'][k]);assert abs(before-score)<1e-6
        if skip:assert trial==current and not accepted;stats[2]+=1
        else:
            assert 0<=i<166 and 0<=j<166 and i!=j
            expected=list(current)
            if kind==0:expected[i],expected[j]=expected[j],expected[i]
            else:
                assert current[i]==current[j] and trial[i]==trial[j] and trial[i]!=current[i]
                expected[i]=expected[j]=trial[i]
            assert trial==expected and valid_graph==info['connected']
            if valid_graph:
                _,value=validate(rows,trial,m,probs,scoregram);assert abs(value-trialscore)<1e-6;stats[4]+=1
                temp=15*math.exp(math.log(.5/15)*k/max(len(t['trialkeys'])-1,1));assert abs(temp-float(t['temps'][k]))<1e-12
                accept=trialscore>=before or float(t['draws'][k])<math.exp((trialscore-before)/temp)
                assert accept==accepted
            else:assert math.isnan(trialscore) and not accepted;stats[3]+=1
        expected=trial if accepted else current;assert state==expected and graph(state)==dict(odd=[],connected=True)
        if accepted:score=trialscore;stats[5]+=1
        assert abs(after-score)<1e-6
        if score>best:best=score;bestkey=list(state)
        assert abs(bestscore-best)<1e-6;current=state
    assert stats==t['stats'].tolist() and bestkey==t['bestkey'].tolist() and abs(best-float(t['bestscore']))<1e-6
    return dict(steps=len(t['trialkeys']),stats=stats,trace_sha256=sha(Path(path).read_bytes()),source_grams=len(cache),scope='Everyrecordedtrial-state-graph-score-acceptance; notalllargefitproposals')
