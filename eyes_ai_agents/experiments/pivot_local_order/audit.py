"""Independent inverse-position/exhaustive checks; imports no producer."""
import itertools
import json
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))

def normalize(word):
    rename={};result=[]
    for a,b in word:
        for c in sorted((a,b)):
            if c not in rename:rename[c]=len(rename)
        result.append(tuple(sorted((rename[a],rename[b]))))
    return tuple(result)

def decode(initial,word,trace=False):
    pos={c:i for i,c in enumerate(initial)};head=initial[0];commands=[]
    for a,b in word:
        if head in (a,b):return None
        if pos[a]>pos[b]:a,b=b,a
        commands.append((pos[a],pos[b]))
        x,y=pos[a],pos[b]
        pos[head]=y;pos[b]=x;pos[a]=0;head=a
    return (head,commands) if trace else True

def star(word):
    for j in range(len(word)-1):
        previous=[i for i in range(j) if word[i]==word[j]]
        if previous:
            i=previous[-1];mask=(1<<13)-1
            for a,b in word[i:j+2]:mask&=(1<<a)|(1<<b)
            if mask:return True
    return False

def relative_maps(chart,rows):
    windows=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
    for a,s,b,t,n in windows:
        edges=list(zip(rows[a][s:s+n],rows[b][t:t+n],strict=True))
        domains=[set(range(13)) for _ in range(13)]
        for c,d in edges:
            assert (chart[c]<78)==(chart[d]<78)
            if chart[c]>=78:assert c==d;continue
            for v in PAIRS[chart[c]]:domains[v]&=set(PAIRS[chart[d]])
        owner={}
        def match(v,seen):
            for y in sorted(domains[v]-seen):
                seen.add(y)
                if y not in owner or match(owner[y],seen):owner[y]=v;return True
            return False
        assert all(match(v,set()) for v in sorted(range(13),key=lambda v:len(domains[v])))
        p={v:y for y,v in owner.items()}
        for c,d in edges:
            if chart[c]<78:assert sorted(p[v] for v in PAIRS[chart[c]])==list(PAIRS[chart[d]])

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert sha256((ROOT/name).read_bytes()).hexdigest()==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    receipts={tuple(tuple(e) for e in r['word']):r['head'] for r in json.loads((HERE/'local_witnesses.json').read_bytes())}
    good=bad=0
    for word,head in receipts.items():
        if head is not None:
            assert decode(head,word);good+=1
        else:
            n=len(set(itertools.chain.from_iterable(word)))
            assert n<=6,'Independent exhaustive certificate budget would be exceeded'
            assert not any(decode(h,word) for h in itertools.permutations(range(n+1)))
            bad+=1
    sources=json.loads((ROOT/'experiments/pair_lazy_physics/sources.json').read_bytes())
    def examine(raw,chart):
        old=False;first=None
        for p,row in enumerate(raw):
            normal=[(i,PAIRS[chart[c]]) for i,c in enumerate(row) if chart[c]<78]
            word=[e for _,e in normal];old|=star(word)
            if first is None:
                for s in range(len(normal)-4):
                    w=normalize(word[s:s+5]);assert w in receipts
                    if receipts[w] is None:
                        first=dict(panel=p,raw_positions=[i for i,e in normal[s:s+5]],
                                   raw_interval=[normal[s][0],normal[s+4][0]+1],normalized_pairs=[list(e) for e in w]);break
        return old,first
    full_cells=0
    for src in sources:
        assert sorted(src['chart'])==list(range(83))
        for row in src['rows']:
            normal=[PAIRS[src['chart'][c]] for c in row if src['chart'][c]<78]
            assert decode(range(13),normal)
            full_cells+=len(row)
        assert examine(src['rows'],src['chart'])==(False,None)
    candidates=[json.loads(line) for line in (ROOT/'experiments/pair_lazy_physics/source0.candidates.jsonl').open()]
    assert len(candidates)==len(result['candidate_records'])==670
    for cand,receipt in zip(candidates,result['candidate_records'],strict=True):
        assert cand['iteration']==receipt['iteration']
        assert sha256(json.dumps(cand['chart']).encode()).hexdigest()==receipt['chart_sha256']
        relative_maps(cand['chart'],sources[0]['rows'])
        old,first=examine(sources[0]['rows'],cand['chart'])
        assert old==receipt['star_rejected'] and (first is not None)==receipt['local_rejected']
        assert first==receipt['local_certificate']
    assert result['star_rejected']==0 and result['local_rejected']==result['additional_to_star']==18
    certificates={json.dumps(r['local_certificate'],sort_keys=True) for r in result['candidate_records'] if r['local_rejected']}
    assert len(certificates)==1
    # Newly derived general cycle lemma: exhaustive at k3..6 with one unused
    # pivot, plus many thirteen-card initial heads for every cycle length3..13.
    import random
    rng=random.Random(748100);cycle_checks=0;legal_cycles=0
    for k in range(3,14):
        word=[(i,i+1) for i in range(k-1)]+[(k-1,0)]
        heads=(itertools.permutations(range(k+1)) if k<=6 else
               (rng.sample(range(13),13) for _ in range(1024)))
        for head in heads:
            cycle_checks+=1;r=decode(head,word,True)
            if r is None:continue
            pivot,commands=r;legal_cycles+=1
            assert pivot==k-1
            assert len({x for x,y in commands})==1
            assert commands[1]==commands[-1]
    # Both five-output discovery examples are independently impossible.
    for word in [[(0,1),(0,2),(0,3),(1,3),(2,3)],
                 [(0,1),(1,2),(2,3),(0,3),(3,4)]]:
        n=len(set(itertools.chain.from_iterable(word)))
        assert not any(decode(h,word) for h in itertools.permutations(range(n+1)))
    out=dict(status='PASS',accepted_word_witnesses_replayed=good,
             rejected_word_types_exhaustively_verified=bad,candidate_judgments_replayed=670,
             independent_rejection_events=1,known_full_source_cells=full_cells,
             relative_map_extensions_checked=2680,
             cycle_lemma_initial_heads_checked=cycle_checks,cycle_lemma_legal_cases=legal_cycles,
             actual_fit=False,result_sha256=sha256((HERE/'result.json').read_bytes()).hexdigest(),
             auditor_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
