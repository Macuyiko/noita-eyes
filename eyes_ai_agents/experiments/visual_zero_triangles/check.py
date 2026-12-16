import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,value in r['dependencies'].items():assert sha((R/name).read_bytes())==value
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
rawrows={};current=None
for line in (R/'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
    line=line.strip();match=re.fullmatch(r'Message \d+ \((East|West) (\d+)\)',line)
    if match:current=match[1][0]+match[2];rawrows[current]=[]
    elif not line:current=None
    elif current is not None:
        assert re.fullmatch('[0-4]+5',line);rawrows[current].append(line[:-1])

def cliques(glyphs):
    points={(2*c+row%2,row):(row,c) for row,c in glyphs};graph={p:set() for p in glyphs}
    for (x,y),p in points.items():
        for dx,dy in [(2,0),(-2,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
            q=points.get((x+dx,y+dy))
            if q is not None:graph[p].add(q)
    triangles=set()
    for p,neighbors in graph.items():
        for q,s in itertools.combinations(sorted(neighbors),2):
            if q in graph[s]:triangles.add(tuple(sorted([p,q,s])))
    return triangles

totals=[]
for record in r['records']:
    name=record['panel'];lines=rawrows[name];expected={};canonical={};owners={};i=0
    assert len(lines)%2==0
    for row in range(0,len(lines),2):
        assert (len(lines[row])+len(lines[row+1]))%3==0
        for t in range((len(lines[row])+len(lines[row+1]))//3):
            q=t//2
            coords=[(row,3*q),(row,3*q+1),(row+1,3*q)] if t%2==0 else [(row+1,3*q+2),(row+1,3*q+1),(row,3*q+2)]
            v=full[name][i];digits=[v//25,v%25//5,v%5]
            for slot,(p,d) in enumerate(zip(coords,digits,strict=True)):
                assert p not in expected and int(lines[p[0]][p[1]])==d;expected[p]=d;owners[p]=[i,slot]
            canonical[tuple(sorted(coords))]=i;i+=1
    assert i==len(full[name]) and len(expected)==3*i
    assert record['glyphs']==[[row,c,d] for (row,c),d in sorted(expected.items())]
    all_triangles=cliques(expected);assert set(canonical)<=all_triangles
    assert len(all_triangles)==record['elementary_triangles']
    zero={t for t in all_triangles if all(expected[p]==0 for p in t)}
    cached={tuple(map(tuple,item['glyph_coordinates'])) for item in record['zero_triangles']}
    assert zero==cached and len(zero)==len(record['zero_triangles'])
    for item in record['zero_triangles']:
        t=tuple(map(tuple,item['glyph_coordinates']));assert item['canonical']==(t in canonical)
        assert item['owners']==[owners[p] for p in t]
    assert record['canonical_zero_positions']==[i for i,v in enumerate(full[name]) if v==0]
    assert sorted(canonical[t] for t in zero if t in canonical)==record['canonical_zero_positions']
    totals.append(dict(panel=name,all_zero_triangles=len(zero),canonical_zero_symbols=len(record['canonical_zero_positions'])))
two={(row,c):0 for row in range(2) for c in range(3)};three={(row,c):0 for row in range(3) for c in range(3)}
assert len(cliques(two))==4 and len(cliques(three))==8
assert sorted(cliques(two))==[tuple(map(tuple,t)) for t in r['calibration']['two_row_triangles']]
assert sorted(cliques(three))==[tuple(map(tuple,t)) for t in r['calibration']['three_row_triangles']]
changed={t for t in cliques(three) if (1,1) not in t}
assert changed=={tuple(map(tuple,t)) for t in r['calibration']['changed_zero_triangles']}
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],totals=totals,total_visual_zero_triangles=sum(t['all_zero_triangles'] for t in totals),total_canonical_zeros=sum(t['canonical_zero_symbols'] for t in totals),independence='graph 3-cliques versus horizontal-base enumeration; closed-form tiling versus streaming parser; same verified row-layout source')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['dependencies','totals']}))
