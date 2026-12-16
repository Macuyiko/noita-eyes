"""Independent inverse-position codec and full physical-source verification."""
import itertools
import json
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))
HEADS=list(itertools.combinations(range(1,13),2))
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']

def sha(p):return sha256(p.read_bytes()).hexdigest()
def digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def pattern(word):return [word.index(c) for c in word]

def profile(rows,windows):
    maps=[];graph={i:set() for i in range(83)}
    for a,s,b,t,n in windows:
        zipped=list(zip(rows[a][s:s+n],rows[b][t:t+n],strict=True));m=dict(zipped)
        assert all(m[x]==y for x,y in zipped) and len(set(m.values()))==len(m)
        maps.append(m)
        for x,y in m.items():graph[x].add(y);graph[y].add(x)
    remaining=set(graph);components=[]
    while remaining:
        start=min(remaining);seen={start};stack=[start]
        while stack:
            for b in graph[stack.pop()]-seen:seen.add(b);stack.append(b)
        components.append(sorted(seen));remaining-=seen
    return dict(domains=[len(m) for m in maps],fixed=[sum(a==b for a,b in m.items()) for m in maps],
                maps=[{str(a):b for a,b in m.items()} for m in maps],
                components=sorted(components,key=lambda c:(-len(c),c)))

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];actual=[corpus[n] for n in NAMES]
    assert sum(map(len,actual))==1036 and profile(actual,result['windows'])==result['actual_profile']
    sources=json.loads((HERE/'sources.json').read_bytes());reports=[];total=0;inverse=0;pivot_checks=0
    for source in sources:
        rows=source['rows'];chart=source['chart'];labels=source['labels']
        assert list(map(len,rows))==list(map(len,actual))
        assert sorted(chart)==sorted(labels)==list(range(83))
        assert all(labels[chart[c]]==c for c in range(83))
        assert digest(chart)==source['key_sha256'] and digest(rows)==source['rows_sha256']
        assert digest(source['inputs'])==source['inputs_sha256']
        assert set(itertools.chain.from_iterable(rows))==set(range(83))
        assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
        assert len({row[0] for row in rows})==9 and all(row[1:3]==[66,5] for row in rows)
        histories=[]
        for panel,(row,ops) in enumerate(zip(rows,source['inputs'],strict=True)):
            positions=list(range(13));hist=[positions[:]]
            for eye,op in zip(row,ops,strict=True):
                slot=chart[eye]
                if slot>=78:
                    decoded=66+slot-78
                    assert op==decoded
                else:
                    a,b=PAIRS[slot];i,j=sorted((positions[a],positions[b]))
                    assert i>0
                    decoded=HEADS.index((i,j));assert decoded==op
                    # Infer selected identities from input positions independently.
                    low=positions.index(i);high=positions.index(j);pivot=positions.index(0)
                    assert {low,high}=={a,b}
                    positions[low]=0;positions[high]=i;positions[pivot]=j
                assert sorted(positions)==list(range(13));hist.append(positions[:]);total+=1
            for t in range(len(ops)-1,-1,-1):
                op=ops[t]
                if op<66:
                    i,j=HEADS[op];low=positions.index(0);high=positions.index(i);old=positions.index(j)
                    positions[low]=i;positions[high]=j;positions[old]=0
                assert positions==hist[t];inverse+=1
            assert positions==list(range(13))
            assert source['prefixes'][panel]==ops[:33] and hist[33]==list(range(13))
            histories.append(hist)
            normal=[(t,set(PAIRS[chart[c]])) for t,c in enumerate(row) if chart[c]<78]
            for t in range(len(row)+1):
                last=next((e for i,e in reversed(normal) if i<t),{0})
                nextpair=next((e for i,e in normal if i>=t),set())
                assert hist[t].index(0) in last-nextpair;pivot_checks+=1
        m=profile(rows,result['windows']);assert m==source['profile']
        maps=[{int(a):b for a,b in d.items()} for d in m['maps']]
        for j,(a,s,b,t,n) in enumerate(result['windows']):
            assert source['inputs'][a][s:s+n]==source['inputs'][b][t:t+n]
            left,right=histories[a][s],histories[b][t]
            # positions are identity->position; p maps identities occupying
            # corresponding physical positions in the two entry states.
            p=[right.index(left[c]) for c in range(13)]
            for k in range(n+1):
                assert all(histories[b][t+k][p[c]]==histories[a][s+k][c] for c in range(13))
            for x,y in maps[j].items():
                if chart[x]>=78:assert x==y;continue
                assert sorted(p[v] for v in PAIRS[chart[x]])==list(PAIRS[chart[y]])
        assert histories[0][34]==list(range(13))
        expected=[2,0,1]+list(range(3,13)) # inverse positions of head [1,2,0,...]
        assert histories[1][34]==expected
        fourth=maps[-1];assert len(fourth)==13 and sum(a==b for a,b in fourth.items())==10
        moved={a:b for a,b in fourth.items() if a!=b};starts=set(moved)-set(moved.values());paths=[]
        for start in sorted(starts):
            path=[start]
            while path[-1] in moved:path.append(moved[path[-1]]);assert len(path)<5
            paths.append(path)
        assert sorted(map(len,paths))==[2,3] and sum(len(p)-1 for p in paths)==len(moved)
        assert sum(a==b and chart[a]>=78 for a,b in fourth.items())==2
        assert sum(a==b and chart[a]<78 for a,b in fourth.items())==8
        assert pattern(rows[0][34:50])==pattern(actual[0][34:50])
        roles={int(c):slot for c,slot in source['roles'].items()}
        assert rows[0][34:50]==[labels[roles[c]] for c in actual[0][34:50]]
        # The same union of label correspondences matches the actual relation,
        # including its two nonfixed path targets absent from the left word.
        assignment={}
        for a,s,b,t,n in result['windows'][-1:]:
            for real,synth in zip(actual[a][s:s+n]+actual[b][t:t+n],rows[a][s:s+n]+rows[b][t:t+n],strict=True):
                assert real not in assignment or assignment[real]==synth
                assignment[real]=synth
        assert len(set(assignment.values()))==len(assignment)
        reports.append(dict(seed=source['seed'],full_cells=sum(map(len,rows)),domains=m['domains'],fixed=m['fixed'],
                            main_component=len(m['components'][0]),stutter_nonfixed_paths=paths,
                            input_alphabet_size=len(set(itertools.chain.from_iterable(source['inputs'])))))
    out=dict(status='PASS',source_reports=reports,forward_decode_cells=total,backward_moves=inverse,
             known_pivot_domains_checked=pivot_checks,all_four_input_words_verified=True,
             actual_stutter_union_pattern_matched=True,actual_fit=False,unknown_key_recovery=False,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
