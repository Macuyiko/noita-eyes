import itertools
import json
import random
import time
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))
CERTIFICATES={}

def digest(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def normalize(word):
    names={};out=[]
    for edge in word:
        for c in sorted(edge):
            if c not in names:names[c]=len(names)
        out.append(tuple(sorted(names[c] for c in edge)))
    return tuple(out)

@lru_cache(None)
def feasible(word):
    """Return a constructive initial head; None certifies local infeasibility."""
    k=len(set(itertools.chain.from_iterable(word)))
    assert set(itertools.chain.from_iterable(word))==set(range(k)) and k<=13
    for pivot in list(range(k))+([k] if k<13 else []):
        if pivot in word[0]:continue
        cards=list(range(k))+([k] if pivot==k else [])
        nonpivot=[c for c in cards if c!=pivot]
        tokens={c:i+1 for i,c in enumerate(nonpivot)};tokens[pivot]=0
        original={v:c for c,v in tokens.items()}
        def visit(at,head,loc,reach):
            if at==len(word):
                remaining=set(range(1,len(cards)));order=[]
                while remaining:
                    v=next(v for v in sorted(remaining)
                           if not any(reach[u-1]&(1<<(v-1)) for u in remaining if u!=v))
                    order.append(v);remaining.remove(v)
                return [pivot]+[original[v] for v in order]
            pair=word[at]
            if head in pair:return None
            for low in pair:
                if at+1<len(word) and low in word[at+1]:continue
                high=next(c for c in pair if c!=low)
                u,v=loc[low]-1,loc[high]-1
                assert u>=0 and v>=0
                if reach[v]&(1<<u):continue
                r=reach[:];add=r[v]|(1<<v)
                for x in range(len(r)):
                    if x==u or r[x]&(1<<u):r[x]|=add
                nxt=loc.copy();nxt[low]=0;nxt[high]=loc[low];nxt[head]=loc[high]
                found=visit(at+1,low,nxt,r)
                if found is not None:return found
            return None
        found=visit(0,pivot,tokens,[0]*(len(cards)-1))
        if found is not None:return found
    return None

def replay(head,word):
    h=list(head)
    for edge in word:
        a,b=sorted(h.index(c) for c in edge)
        if a==0:return False
        h[0],h[a],h[b]=h[a],h[b],h[0]
    return True

def star(word):
    last={}
    for j,edge in enumerate(word[:-1]):
        edge=tuple(edge)
        if edge in last and set.intersection(*(set(e) for e in word[last[edge]:j+2])):
            return True
        last[edge]=j
    return False

def check_chart(rows,chart):
    baseline=None;local=None
    for panel,row in enumerate(rows):
        normal=[(i,PAIRS[chart[c]]) for i,c in enumerate(row) if chart[c]<78]
        words=[e for i,e in normal]
        if baseline is None and star(words):baseline=panel
        if local is None:
            for s in range(len(normal)-4):
                w=normalize(words[s:s+5]);head=feasible(w)
                CERTIFICATES[w]=head
                if head is None:
                    local=dict(panel=panel,raw_positions=[i for i,e in normal[s:s+5]],
                               raw_interval=[normal[s][0],normal[s+4][0]+1],
                               normalized_pairs=w);break
                assert replay(head,w)
    return dict(star_rejected=baseline is not None,local_rejected=local is not None,
                local_certificate=local)

def main():
    start=time.monotonic();deadline=start+300
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    sourcespath=ROOT/'experiments/pair_lazy_physics/sources.json'
    candidatespath=ROOT/'experiments/pair_lazy_physics/source0.candidates.jsonl'
    sources=json.loads(sourcespath.read_bytes())
    # All physical length5 words on four specified card identities, plus one
    # initially unused pivot. Other untouched cards never affect feasibility.
    small=list(itertools.combinations(range(4),2));legal=set()
    def walk(h,word):
        if len(word)==5:legal.add(tuple(word));return
        for j,e in enumerate(small):
            a,b=sorted(h.index(c) for c in e)
            if not a:continue
            q=h[:];q[0],q[a],q[b]=q[a],q[b],q[0]
            walk(q,word+[j])
    for head in itertools.permutations(range(5)):walk(list(head),[])
    counts=dict(total=0,feasible=0,bad_no_double=0,beyond_star=0)
    for indices in itertools.product(range(6),repeat=5):
        word=tuple(small[j] for j in indices);w=normalize(word);head=feasible(w)
        assert (head is not None)==(indices in legal)
        if head is not None:assert replay(head,w)
        counts['total']+=1;counts['feasible']+=head is not None
        if head is None and all(a!=b for a,b in zip(indices,indices[1:])):
            counts['bad_no_double']+=1;counts['beyond_star']+=not star(word)
    assert counts==dict(total=7776,feasible=2646,bad_no_double=1104,beyond_star=624)
    rng=random.Random(748000);extra=[]
    for _ in range(64):
        w=normalize([rng.sample(range(6),2) for _ in range(5)])
        k=len(set(itertools.chain.from_iterable(w)));head=feasible(w)
        exhaustive=any(replay(h,w) for h in itertools.permutations(range(k+1)))
        assert (head is not None)==exhaustive
        extra.append(dict(word=w,feasible=exhaustive))
    positive=[]
    for source in sources:
        r=check_chart(source['rows'],source['chart']);assert not r['star_rejected'] and not r['local_rejected']
        positive.append(dict(seed=source['seed'],result=r))
    print('Preflight PASS: all7776+64 local oracles and two complete known source charts',flush=True)
    results=[]
    for line in candidatespath.open():
        assert time.monotonic()<deadline,'Budget exhausted: partial run, no aggregate claim'
        d=json.loads(line);r=check_chart(sources[0]['rows'],d['chart'])
        results.append(dict(iteration=d['iteration'],chart_sha256=sha256(json.dumps(d['chart']).encode()).hexdigest(),**r))
    assert len(results)==670
    save('local_witnesses.json',[dict(word=w,head=h) for w,h in sorted(CERTIFICATES.items())])
    out=dict(status='PASS',seconds=time.monotonic()-start,oracle_counts=counts,
             extra_oracles=extra,positive_charts=positive,candidate_records=results,
             candidates=len(results),star_rejected=sum(r['star_rejected'] for r in results),
             local_rejected=sum(r['local_rejected'] for r in results),
             additional_to_star=sum(r['local_rejected'] and not r['star_rejected'] for r in results),
             actual_fit=False,coordinates='zero-based/header-inclusive/half-open; explicit raw positions after static-aux removal',
             hashes={str(p.relative_to(ROOT)):digest(p) for p in
                     [ROOT/'data/corpus.json',sourcespath,candidatespath,HERE/'PLAN.md',Path(__file__),HERE/'local_witnesses.json']})
    save('result.json',out)
    print(json.dumps({k:out[k] for k in ['status','seconds','candidates','star_rejected','local_rejected','additional_to_star','actual_fit']}))

if __name__=='__main__':main()
