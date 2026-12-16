"""Independent interval-intersection oracle, no producer imports."""
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def inspect(rows,q,n=13):
    pairs=list(itertools.combinations(range(n),2));masks=[sum(1<<x for x in pair) for pair in pairs]
    for row in rows:
        events=[(c,masks[q[c]]) for c in row if q[c]<len(pairs)]
        if any(a[0]==b[0] for a,b in zip(events,events[1:])):return 'normal_double'
    for row in rows:
        events=[(c,masks[q[c]]) for c in row if q[c]<len(pairs)];last={}
        for j,(c,mask) in enumerate(events):
            if c in last and j+1<len(events):
                common=mask
                for k in range(last[c]+1,j+2):
                    common&=events[k][1]
                    if not common:break
                if common:return 'star'
            last[c]=j
    return 'pass'


def small():
    count=0
    for n in range(3,6):
        pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(heads,repeat=4):
                state=list(initial);out=[]
                for i,j in word:
                    out.append(pairs.index(tuple(sorted((state[i],state[j])))))
                    prev=state[:]
                    state[0]=prev[i];state[i]=prev[j];state[j]=prev[0]
                assert inspect([out],list(range(len(pairs))),n)=='pass';count+=1
    pairs=list(itertools.combinations(range(4),2));shared=[pairs.index((0,1)),pairs.index((0,2))]*2
    assert inspect([shared],list(range(6)),4)=='star'
    # Exhaust all relevant initial orders: overlapping ABAB really cannot decode.
    legal=0
    for initial in itertools.permutations(range(4)):
        state=list(initial)
        for c in shared:
            a,b=pairs[c];i,j=sorted((state.index(a),state.index(b)))
            if i==0:break
            prev=state[:];state[0]=prev[i];state[i]=prev[j];state[j]=prev[0]
        else:legal+=1
    assert legal==0
    state=[4,0,1,2,3];trace=[]
    for pair in [(0,1),(2,3)]*8:
        i,j=sorted(state.index(x) for x in pair);assert i>0
        trace.append(pair);prev=state[:];state[0]=prev[i];state[i]=prev[j];state[j]=prev[0]
    return count


def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    sources=json.loads((ROOT/'experiments/two_read_pivot/sources.json').read_bytes())
    datasets=[[full[x] for x in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']]]+[s['rows'] for s in sources]
    checked=[]
    for index,(rows,receipt) in enumerate(zip(datasets,r['results'])):
        assert sum(map(len,rows))==1036 and digest(rows)==receipt['input_sha256']
        allowed=[]
        for c in range(83):
            if all((x!=c and y!=c) or x==y for a,s,b,t,l in WINDOWS for x,y in zip(rows[a][s:s+l],rows[b][t:t+l])):allowed.append(c)
        assert allowed==receipt['eligible']
        choices=list(itertools.combinations(allowed,5));badchoices=[]
        for aux in choices:
            bad=None
            for p,row in enumerate(rows):
                events=[(t,c) for t,c in enumerate(row) if c not in aux]
                for a,b in zip(events,events[1:]):
                    if a[1]==b[1]:bad=[p,a[0],b[0],a[1]];break
                if bad is not None:break
            if bad is not None:badchoices.append(dict(auxiliary=list(aux),witness=bad))
        assert badchoices==receipt['auxiliary_rejections']
        assert len(choices)-len(badchoices)==receipt['normal_double_surviving_auxiliary']
        rng=random.Random(receipt['seed']);counts=Counter();bounds=[]
        for k in range(4096):
            aux=rng.choice(choices);q=[None]*83
            for s,c in enumerate(aux,78):q[c]=s
            assignments=rng.sample(range(78),78)
            for c in range(83):
                if q[c] is None:q[c]=assignments.pop()
            counts[inspect(rows,q)]+=1
            if k in (0,4095):bounds.append(digest(q))
        assert dict(counts)==receipt['counts'] and bounds==receipt['boundary_chart_hashes']
        witness=receipt['first_star_rejection']
        if witness:assert inspect(rows,witness['chart'])=='star'
        if index:
            s=sources[index-1];assert inspect(rows,s['chart'])=='pass'
            assert digest(s['chart'])==receipt['supplied_key_sha256']
        checked.append(dict(name=receipt['name'],counts=dict(counts)))
    out=dict(status='PASS',arbitrary_initial_head_words=small(),probes_rechecked=12288,
             source_supplied_keys=2,results=checked,result_sha256=sha(HERE/'result.json'),
             auditor_sha256=sha(Path(__file__)),scope='Local-rule verification and finite probe counts; no chart fit, feasible-key-space estimate or exclusion')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
