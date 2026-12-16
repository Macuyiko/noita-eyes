import itertools
import json
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'data/corpus.json';record=HERE/'result.json'
    result=json.loads(record.read_bytes())
    assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    boundaries=result['calibration']['positive_boundaries']
    for fixture in boundaries:
        m=fixture['cards'];perm=fixture['stutter']
        assert sorted(perm)==list(range(2*m))
        fixed=[i for i in range(2*m) if perm[i]==i]
        assert fixed==fixture['fixed'] and len(fixed)==2*(m-2)
        assert fixture['chain']==[0,perm[0],perm[perm[0]]] and len(set(fixture['chain']))==3
        fixed_blocks=sum({perm[2*i],perm[2*i+1]}=={2*i,2*i+1} for i in range(m))
        assert fixed_blocks==m-2
        graph={i:set() for i in range(2*m)}
        for p in (perm,fixture['rotation']):
            for a,b in enumerate(p):
                graph[a].add(b);graph[b].add(a)
        todo=[0];seen={0}
        while todo:
            more=graph[todo.pop()]-seen;seen.update(more);todo.extend(more)
        assert len(seen)==2*m
    block_cases=0;signed_cases=0
    for m in range(2,42):
        for direction,shift in itertools.product((1,-1),range(m)):
            cardmap={i:(direction*i+shift)%m for i in range(m)}
            fixed={i for i in range(m) if cardmap[i]==i}
            identity=len(fixed)==m
            assert identity or len(fixed)<=2
            assert direction!=1 or identity or not fixed
            block_cases+=1
            if m<=8:
                for flipped in itertools.product((False,True),repeat=m):
                    # Direct ordered-pair states, independent integer labeling.
                    def image(x):
                        i,face=x
                        return cardmap[i],face^flipped[i]
                    states=list(itertools.product(range(m),(False,True)))
                    eye_fixed=sum(image(x)==x for x in states)
                    assert eye_fixed==2*sum(not flipped[i] for i in fixed)
                    distinct_three=any(len({x,image(x),image(image(x))})==3 for x in states)
                    assert not (eye_fixed>=5 and distinct_three)
                    signed_cases+=1
    assert block_cases==result['calibration']['block_cases']
    assert signed_cases==result['calibration']['signed_cases']
    matching=json.loads((ROOT/'experiments/block_system/matching.json').read_bytes())
    alternative=json.loads((ROOT/'experiments/block_system/alternatives.json').read_bytes())
    checked=0
    for r in result['results']:
        maps=[]
        for stored,(left,right) in zip(r['maps'],r['coordinates'],strict=True):
            computed=dict((rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True))
            assert dict(stored)==computed
            maps.append(computed)
        component={51}
        while True:
            expanded=component|{x for m in maps for a,b in m.items() if a in component or b in component for x in (a,b)}
            if expanded==component:
                break
            component=expanded
        assert sorted(component)==r['component']
        fixed=sorted(x for x in component if maps[3].get(x)==x)
        assert fixed==r['fixed'] and len(fixed)==(9 if r['full'] else 8)
        assert maps[3][51]==26 and maps[3][26]==20 and len({51,26,20})==3
        assert r['minimum_fixed_blocks']==(len(fixed)+1)//2
        for label,path in r['paths'].items():
            current=51
            for a,b,j,sign in path:
                assert current==a
                assert maps[j].get(a)==b if sign==1 else maps[j].get(b)==a
                current=b
            assert current==int(label)
        raw_expected=[list((a,i,b,j,rows[a][i])) for (a,i),(b,j) in zip(*r['coordinates'][3],strict=True)
                      if rows[a][i]==rows[b][j] and rows[a][i] in fixed]
        assert r['fixed_raw']==raw_expected
        source_model=next(m for m in matching['results'] if m['full']==r['full'])
        witness_index=0
        for alt in alternative['results']:
            if alt['full']!=r['full']:
                continue
            first=next(m for m in source_model['models'] if m['n']==alt['n'])['fits'][0]['pairs']
            for pairs,completion in zip((first,alt['alternative']['pairs']),alt['completions'],strict=True):
                perm=completion['permutations'][3]
                blocks={frozenset(p) for p in pairs}
                images={p:frozenset(perm[x] for x in p) for p in blocks}
                assert set(images.values())==blocks
                fixed_blocks=sum(p==q for p,q in images.items())
                assert any(p!=q for p,q in images.items())
                assert fixed_blocks>=r['minimum_fixed_blocks']
                assert fixed_blocks==r['existing_completions'][witness_index]['fixed_blocks']
                witness_index+=1;checked+=1
    paths=[source,record,HERE/'PLAN.md',HERE/'run.py',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                signed_cases=signed_cases,block_cases=block_cases,compatible_completions_checked=checked,
                raw_paths_and_stutter=True,conditional_quotient_exclusions=True)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
