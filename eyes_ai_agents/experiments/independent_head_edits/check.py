import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def previous(row):
    seen={};result=[]
    for index,value in enumerate(row):result.append(seen.get(value,-1));seen[value]=index
    return result

def check(a,b,answer):
    n,m=len(a),len(b);pa,pb=previous(a),previous(b);L=answer['lengths'];D=answer['distance'];edges=0
    assert len(L)==len(D)==n+1
    for i in range(n+1):
        assert len(L[i])==len(D[i])==m+1
        for j in range(m+1):
            length=min(n-i,m-j)
            for k in range(length):
                da=i+k-pa[i+k] if pa[i+k]>=i else 0
                db=j+k-pb[j+k] if pb[j+k]>=j else 0
                if da!=db:length=k;break
            assert L[i][j]==length and isinstance(D[i][j],int) and D[i][j]>=0
            if n-i==m-j and n-i<=length:assert D[i][j]==0
            for k in range(length+1):
                x,y=i+k,j+k
                for di,dj in ((1,1),(1,0),(0,1)):
                    if x+di<=n and y+dj<=m:assert D[i][j]<=1+D[x+di][y+dj];edges+=1
    i=j=cost=0
    for index,step in enumerate(answer['path']):
        assert step['consumed']==[i,j]
        k=step['matched_outputs'];assert 0<=k<=L[i][j]
        left=a[i:i+k];right=b[j:j+k]
        assert all((left[x]==left[y])==(right[x]==right[y]) for x in range(k) for y in range(x))
        i+=k;j+=k;kind=step['edit']
        if kind=='finish':assert (i,j)==(n,m) and index==len(answer['path'])-1
        else:
            di,dj={'substitute':(1,1),'delete_E1':(1,0),'insert_W1':(0,1)}[kind]
            i+=di;j+=dj;cost+=1;assert i<=n and j<=m
    assert (i,j)==(n,m) and cost==D[0][0]==answer['minimum']
    return edges

def physical(word,deck,key):
    pos=[deck.index(c) for c in range(83)];inverses=[]
    for perm in key['perms']:
        inverse=[None]*83
        for new,old in enumerate(perm):inverse[old]=new
        inverses.append(inverse)
    out=[]
    for code in word:
        out.append(pos.index(key['heads'][code]));inverse=inverses[key['categories'][code]];pos=[inverse[p] for p in pos]
    return out

def main():
    result=json.loads((P/'result.json').read_bytes());cp=R/'data/corpus.json';ctrlpath=R/'experiments/omission_actual/inputs.json'
    assert result['corpus_sha256']==sha(cp.read_bytes()) and result['control_sha256']==sha(ctrlpath.read_bytes())
    assert result['code_sha256']==sha((P/'run.py').read_bytes()) and result['plan_sha256']==sha((P/'PLAN.md').read_bytes())
    corpus=json.loads(cp.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads(ctrlpath.read_bytes());ctrl=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    assert result['tiny_cases']==961 and len(result['fixtures'])==6 and len(result['cases'])==4
    edges=cells=0
    for index,fixture in enumerate(result['fixtures']):
        assert fixture['seed']==357001+index;key=fixture['key']
        assert fixture['key_sha256']==sha(canonical(key)) and len(key['heads'])==37 and len(set(key['heads']))==37 and all(0<=h<83 for h in key['heads'])
        assert len(key['categories'])==37 and set(key['categories'])=={0,1}
        assert key['perms']==[list(range(1,83))+[0],[1,0]+list(range(2,83))]
        assert set(fixture['raw'])==set(rows)
        for n,row in fixture['raw'].items():
            assert len(row)==len(rows[n]) and row==physical(fixture['words'][n],fixture['decks'][n],key);cells+=len(row)
        cuts=fixture['insertion_before_base_input'];assert len(cuts)==len(set(cuts))==4 and min(cuts)>=2
        inserted={cut+index for index,cut in enumerate(cuts)}
        assert [c for i,c in enumerate(fixture['words']['W1']) if i not in inserted]==fixture['words']['E1']
        for h in (0,1):
            answer=fixture['analyses'][str(h)];edges+=check(fixture['raw']['E1'][h:],fixture['raw']['W1'][h:],answer);assert answer['minimum']==4
    minimums={}
    assert {(c['input'],c['raw_start']) for c in result['cases']}=={(label,h) for label in ('actual','control') for h in (0,1)}
    for case in result['cases']:
        data=rows if case['input']=='actual' else ctrl;h=case['raw_start'];answer=case['analysis'];edges+=check(data['E1'][h:],data['W1'][h:],answer)
        minimums[f"{case['input']}_start{h}"]=answer['minimum']
    receipt=dict(status='PASS',minimums=minimums,certified_grids=16,potential_edges=edges,physical_fixture_cells=cells,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
