"""Direct certificate audit using previous-occurrence patterns and potentials."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def previous(row):
    seen={}; out=[]
    for i,c in enumerate(row):out.append(seen.get(c,-1));seen[c]=i
    return out

def check(a,b,result):
    n,m=len(a),len(b);pa,pb=previous(a),previous(b)
    lengths=result['lengths'];dist=result['distance'];conflicts=result['conflicts'];edges=0
    assert len(lengths)==len(dist)==len(conflicts)==n
    for i in range(n):
        assert len(lengths[i])==len(dist[i])==len(conflicts[i])==m
        for j in range(m):
            limit=min(n-i,m-j); length=limit
            for k in range(limit):
                da=i+k-pa[i+k] if pa[i+k]>=i else 0
                db=j+k-pb[j+k] if pb[j+k]>=j else 0
                if da!=db:length=k;break
            assert length==lengths[i][j] and length>=1
            assert conflicts[i][j]==([i+length,j+length] if length<limit else None)
            assert isinstance(dist[i][j],int) and dist[i][j]>=0
            terminal=n-i==m-j and n-i<=length
            if terminal:assert dist[i][j]==0
            # Every legal edge gives a potential inequality. Telescoping these
            # along ANY edit path proves dist[0][0] is a lower bound.
            for k in range(length):
                x,y=i+k,j+k
                for di,dj in ((1,1),(1,0),(0,1)):
                    ni,nj=x+di,y+dj
                    if ni<n and nj<m:
                        assert dist[i][j]<=1+dist[ni][nj];edges+=1
    # A directly valid path attains the potential, proving exact relaxation optimum.
    i=j=cost=0
    for index,step in enumerate(result['path']):
        assert step['entry']==[i,j]
        k=step['matched_operations'];assert 0<=k<lengths[i][j]
        left=a[i:i+k+1];right=b[j:j+k+1]
        assert all((left[x]==left[y])==(right[x]==right[y]) for x in range(k+1) for y in range(x))
        kind=step['edit'];i+=k;j+=k
        if kind=='finish':assert i==n-1 and j==m-1 and index==len(result['path'])-1
        else:
            di,dj={'substitute':(1,1),'delete_E1':(1,0),'insert_W1':(0,1)}[kind]
            i+=di;j+=dj;cost+=1;assert i<n and j<m
    assert i==n-1 and j==m-1 and cost==dist[0][0]==result['minimum']
    return edges

def physical(word,deck,key):
    position=[deck.index(c) for c in range(83)];out=[deck[0]]
    inverses=[]
    for perm in key:
        inverse=[None]*83
        for new,old in enumerate(perm):inverse[old]=new
        inverses.append(inverse)
    for letter in word:
        position=[inverses[letter][p] for p in position];out.append(position.index(0))
    return out

def main():
    result=json.loads((P/'result.json').read_bytes());corpuspath=R/'data/corpus.json';ctrlpath=R/'experiments/omission_actual/inputs.json'
    assert sha(corpuspath.read_bytes())==result['corpus_sha256']
    assert sha(ctrlpath.read_bytes())==result['control_sha256']
    assert sha((P/'run.py').read_bytes())==result['code_sha256']
    assert sha((P/'PLAN.md').read_bytes())==result['plan_sha256']
    corpus=json.loads(corpuspath.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads(ctrlpath.read_bytes());ctrl=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    assert result['tiny_cases']==900 and len(result['fixtures'])==6 and len(result['cases'])==4
    edges=0;cells=0
    for fixture in result['fixtures']:
        key=fixture['key'];assert len(key)==37 and all(sorted(p)==list(range(83)) for p in key)
        assert len({p[0] for p in key})==37 and all(p[0]!=0 for p in key)
        assert fixture['key_sha256']==sha(canonical(key))
        assert fixture['input_sha256']==sha(canonical(dict(words=fixture['words'],decks=fixture['decks'])))
        assert set(fixture['raw'])==set(rows)
        for name,row in fixture['raw'].items():
            assert len(row)==len(rows[name]) and row==physical(fixture['words'][name],fixture['decks'][name],key)
            cells+=len(row)
        base=fixture['words']['E1'];inserted=fixture['words']['W1'];cuts=fixture['insertion_before_base_operation']
        assert len(cuts)==4 and len(set(cuts))==4 and min(cuts)>=2
        removed={cut+offset for offset,cut in enumerate(cuts)}
        assert [c for i,c in enumerate(inserted) if i not in removed]==base
        for h in (0,1):
            item=fixture['analyses'][str(h)]
            edges+=check(fixture['raw']['E1'][h:],fixture['raw']['W1'][h:],item)
            assert item['minimum']==4
    expected={(label,h) for label in ('actual','control') for h in (0,1)}
    assert {(c['input'],c['raw_entry']) for c in result['cases']}==expected
    values={}
    for case in result['cases']:
        data=rows if case['input']=='actual' else ctrl;h=case['raw_entry']
        edges+=check(data['E1'][h:],data['W1'][h:],case['analysis'])
        values[f"{case['input']}_entry{h}"]=case['analysis']['minimum']
    receipt=dict(status='PASS',minimums=values,certified_grids=16,checked_potential_edges=edges,physical_fixture_cells=cells,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
