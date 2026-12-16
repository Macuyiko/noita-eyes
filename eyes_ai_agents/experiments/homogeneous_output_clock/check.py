"""Independent small-machine classification by fixed-point output relations."""
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def connected(delta):
    n=len(delta);reach=[[a==b or b in delta[a]for b in range(n)]for a in range(n)]
    for k in range(n):
        for a in range(n):
            for b in range(n):reach[a][b]=reach[a][b]or(reach[a][k]and reach[k][b])
    return all(all(row)for row in reach)
def observable(E,delta):
    n=len(E);different={(a,b)for a in range(n)for b in range(n)if E[a]!=E[b]}
    while True:
        new=different|{(a,b)for a in range(n)for b in range(n)if any((x,y)in different for x,y in zip(delta[a],delta[b]))}
        if new==different:return all((a,b)in new for a in range(n)for b in range(n)if a!=b)
        different=new
def uniform(E,delta,C):
    n=len(E);covered=set()
    for phi in itertools.permutations(range(C)):
        relation={(a,b)for a in range(n)for b in range(n)if all(phi[x]==y for x,y in zip(E[a],E[b]))}
        while True:
            keep={(a,b)for a,b in relation if all((x,y)in relation for x,y in zip(delta[a],delta[b]))}
            if keep==relation:break
            relation=keep
        if relation:assert all(phi[c]==c for c in range(C))or all(phi[c]!=c for c in range(C))
        covered|=relation
    return len(covered)==n*n
def census(S,C,M):
    out=dict(S=S,C=C,M=M,total=0,used_connected_minimal=0,uniform=0)
    for h in itertools.product(range(S),repeat=C):
        if len(set(h))!=S:continue
        for flat in itertools.product(range(C),repeat=S*M):
            out['total']+=1
            if len(set(flat))!=C:continue
            E=[tuple(flat[s*M:(s+1)*M])for s in range(S)];delta=[tuple(h[c]for c in row)for row in E]
            if not connected(delta)or not observable(E,delta):continue
            out['used_connected_minimal']+=1
            if uniform(E,delta,C):out['uniform']+=1;assert C%S==0
    return out
def word(f,start,w):
    state=start;out=[]
    for p in w:out.append(f['E'][state][p]);state=f['delta'][state][p]
    return out
def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    counts=[census(r['S'],r['C'],r['M'])for r in result['census']];assert counts==result['census']
    fixtures=json.loads((HERE/'fixtures.json').read_bytes());notes=[]
    for f in fixtures:
        E,D=f['E'],f['delta'];S=len(E);C=1+max(c for row in E for c in row)
        assert connected(D)and observable(E,D)and {c for row in E for c in row}==set(range(C))
        assert all(len(row)==len(set(row))for row in E) # local selector decoding.
        assert all(E[D[s][p]][q]!=E[s][p]for s in range(S)for p in range(len(E[0]))for q in range(len(E[0])))
        if 'h'in f:assert all(D[s][p]==f['h'][E[s][p]]for s in range(S)for p in range(len(E[0])))
        if 'automorphisms'in f:
            reached=set()
            for a in f['automorphisms']:
                ps,ph=a['states'],a['outputs'];assert sorted(ps)==list(range(S))and sorted(ph)==list(range(C))
                reached.add(ps[0])
                assert all(E[ps[s]][p]==ph[E[s][p]]and D[ps[s]][p]==ps[D[s][p]]for s in range(S)for p in range(len(E[0])))
                if 'h'in f:assert all(ph[c]==c for c in range(C))or all(ph[c]!=c for c in range(C))
            assert len(reached)==S
        else:
            a,b=f['failure_starts'];w=f['failure_word'];left,right=word(f,a,w),word(f,b,w)
            assert left==[2,4,0,2]and right==[1,4,0,2]
            assert (left[0]==left[-1])!=(right[0]==right[-1])
        if f['name']=='prime3_hidden_deck6':
            after={c:{D[s][p]for s in range(S)for p in range(len(E[0]))if E[s][p]==c}for c in range(C)}
            assert all(len(v)==2 for v in after.values())
            assert any(any(a['outputs'][c]==c for c in range(C))and any(a['outputs'][c]!=c for c in range(C))for a in f['automorphisms'])
        if f['name']=='prime_cyclic83':
            A=f['automorphisms'][3]['outputs'];B=f['automorphisms'][5]['outputs'];Bi=[B.index(c)for c in range(C)]
            assert all(A[Bi[c]]==Bi[A[c]]for c in range(C))
        if f['name']=='composite84_nonabelian12':
            A=f['automorphisms'][1]['outputs'];B=f['automorphisms'][2]['outputs'];assert any(A[B[c]]!=B[A[c]]for c in range(C))
        notes.append(dict(name=f['name'],states=S,outputs=C,inputs=len(E[0]),fixture_key_sha256=hashlib.sha256(json.dumps(f,sort_keys=True).encode()).hexdigest()))
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    for rec in result['raw_certificate']:
        x,y=rec['edge']
        for a,i,b,j in rec['occurrences']:assert rows[a][i]==x and rows[b][j]==y
    A={13:60,63:31,77:79};B={13:63,49:31,79:77};Bi={v:k for k,v in B.items()}
    assert A[Bi[63]]==result['left']==60 and Bi[A[63]]==result['right']==49
    assert B[A[77]]==result['fixed_return']==77
    assert [79,A[B[79]]]==result['composite_fixed']==[79,79]
    assert [13,A[B[13]]]==result['composite_moved']==[13,31]
    path=[]
    for n,s,e in result['path_occurrences']:
        pair=rows[n][s:e];assert e-s==2
        if not path:path.extend(pair)
        else:assert path[-1]==pair[0];path.append(pair[1])
    assert path==result['continuation_path']==[79,6,13]
    # Verify all certificate edges remain in trimmed coordinate conventions.
    for r in result['raw_certificate']:
        for a,i,b,j in r['occurrences']:
            assert (69<=i<102 and 72<=j<105)if r['map']=='A'else(30<=i<57 and 35<=j<62)
    out=dict(passed=True,complete_small_machines=sum(r['total']for r in counts),small_classification=counts,fixtures=notes,
             raw_noncommutation=[60,49],fixed_return=77,fixed_vs_moved={'fixed':79,'moved':[13,31],'reachable':[79,6,13]},
             hashes={p:sha(HERE/p)for p in ['PLAN.md','THEOREM.md','run.py','check.py','fixtures.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
