import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def visible_valid(p,operations,colors):
    for x in range(p):
        seen={}
        for (a,b),meaning in zip(operations,colors):
            if not meaning:continue
            y=(a*x+b)%p
            if y in seen and seen[y]!=meaning:return False
            seen[y]=meaning
    return True

def main():
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    result=dict(corpus_sha256=sha(corpuspath.read_bytes()),small=[],intersections=[],fixtures=[])
    for p in (2,3):
        operations=list(itertools.product(range(p),repeat=2));flags=bytearray();valid_count=0
        for colors in itertools.product(range(3),repeat=len(operations)):
            valid=visible_valid(p,operations,colors)
            active={meaning for meaning in colors if meaning};slopes={a for (a,b),meaning in zip(operations,colors) if meaning}
            assert valid==(len(active)<=1 or len(slopes)<=1)
            flags.append(valid);valid_count+=valid
        path=P/f'field{p}.flags.bin';path.write_bytes(flags)
        result['small'].append(dict(field=p,cases=len(flags),valid=valid_count,flags_file=path.name,flags_sha256=sha(flags)))
    for da in range(1,83):
        for db in range(83):
            x=(-db*pow(da,-1,83))%83;assert (da*x+db)%83==0
            result['intersections'].append([da,db,x])
    for index in range(8):
        rng=random.Random(356001+index);I=list(range(83));rng.shuffle(I);O=I[:] if index<4 else rng.sample(range(83),83)
        invI=[I.index(x) for x in range(83)];invO=[O.index(y) for y in range(83)];a=[0,1,82,rng.randrange(83)][index%4]
        meanings=[rng.randrange(37) for _ in range(83)];transitions=[]
        for previous in range(83):
            for b in range(83):
                current=invO[(a*I[previous]+b)%83]
                decoded=meanings[(O[current]-a*I[previous])%83]
                assert decoded==meanings[b];transitions.append([previous,b,current,decoded])
        # A mixed-slope pair with different meanings collides at a reached input.
        a0,a1=1,2;b0,b1=rng.randrange(83),rng.randrange(83)
        x=(-(b0-b1)*pow((a0-a1)%83,-1,83))%83;previous=invI[x]
        y0=invO[(a0*x+b0)%83];y1=invO[(a1*x+b1)%83];assert y0==y1
        key=dict(I=I,O=O,a=a,meanings=meanings)
        result['fixtures'].append(dict(seed=356001+index,key=key,key_sha256=sha(canonical(key)),transitions=transitions,
            mixed_slope_collision=dict(codes=[[a0,b0,0],[a1,b1,1]],previous=previous,current=y0)))
    witnesses={};edge_count=0
    for name in corpus['names']:
        row=rows[name]
        for raw in range(2,2*len(row)//3):
            edge_count+=1;x=row[raw-1]
            witnesses.setdefault(x,dict(panel=name,current_raw=raw,interval=[raw-1,raw+1],previous=x,current=row[raw]))
    assert edge_count==670 and set(witnesses)==set(range(83));result['coverage']=dict(edge_count=edge_count,witnesses=witnesses)
    pi=list(range(83));random.Random(356201).shuffle(pi);transported={}
    for x,w in witnesses.items():transported[pi[x]]={**w,'previous':pi[w['previous']],'current':pi[w['current']]}
    result['global_invariance']=dict(permutation=pi,witnesses=transported)
    # Outside model: restrict B at exactly the affine intersection.
    availability=[]
    for x in range(5):
        options=[['A',x]]+([['B',2*x%5]] if x!=0 else [])
        assert len({y for meaning,y in options})==len(options);availability.append(dict(state=x,allowed=options))
    # Outside model: reversible hidden-bit updates can later reveal a collision.
    def A(state):x,h=state;return (x,h)
    def B(state):x,h=state;return (2*x%5,1-h)
    def flush(state):x,h=state;return ((x+h+1)%5,h)
    states=list(itertools.product(range(5),range(2)))
    assert all(len({f(s) for s in states})==10 for f in (A,B,flush))
    left=A((0,0));right=B((0,0));assert left[0]==right[0] and left!=right and flush(left)[0]!=flush(right)[0]
    result['boundaries']=dict(availability=availability,hidden=dict(start=[0,0],after_A=left,after_B=right,flush_A=flush(left),flush_B=flush(right),all_maps_bijective=True))
    result['code_sha256']=sha(Path(__file__).read_bytes());result['plan_sha256']=sha((P/'PLAN.md').read_bytes())
    (P/'result.json').write_bytes(canonical(result)+b'\n')
    print(json.dumps(dict(small=result['small'],intersections=len(result['intersections']),known_transitions=sum(len(v['transitions']) for v in result['fixtures']),reached_states=len(witnesses),prefix_edges=edge_count)))

if __name__=='__main__':main()
