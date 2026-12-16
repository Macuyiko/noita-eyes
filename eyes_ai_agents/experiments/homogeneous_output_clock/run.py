import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def strong(delta):
    n=len(delta)
    for start in range(n):
        seen={start};todo=[start]
        for s in todo:
            for t in delta[s]:
                if t not in seen:seen.add(t);todo.append(t)
        if len(seen)!=n:return False
    return True
def minimal(E,delta):
    signatures=[tuple(row)for row in E]
    def partition(sig):
        ids={};out=[]
        for x in sig:
            if x not in ids:ids[x]=len(ids)
            out.append(ids[x])
        return out
    blocks=partition(signatures)
    while True:
        new=partition([(tuple(E[s]),tuple(blocks[t]for t in delta[s]))for s in range(len(E))])
        if new==blocks:return len(set(new))==len(E)
        blocks=new
def uniform(E,delta,C):
    n=len(E);maps=[]
    for start in range(n):
        for other in range(n):
            seen={(start,other)};todo=[(start,other)];mapping={};reverse={}
            for a,b in todo:
                for p in range(len(E[0])):
                    c,d=E[a][p],E[b][p]
                    if mapping.get(c,d)!=d or reverse.get(d,c)!=c:return None
                    mapping[c]=d;reverse[d]=c
                    nxt=(delta[a][p],delta[b][p])
                    if nxt not in seen:seen.add(nxt);todo.append(nxt)
            assert len(mapping)==C
            assert all(mapping[c]==c for c in range(C))or all(mapping[c]!=c for c in range(C))
            maps.append((start,other,[mapping[c]for c in range(C)]))
    return maps
def group(transitions):
    n=len(transitions[0]);identity=tuple(range(n));seen={identity};todo=[identity]
    for p in todo:
        for g in transitions:
            q=tuple(g[p[s]]for s in range(n))
            if q not in seen:seen.add(q);todo.append(q)
    return seen
def census(S,C,M):
    stats=dict(S=S,C=C,M=M,total=0,used_connected_minimal=0,uniform=0)
    for h in itertools.product(range(S),repeat=C):
        if set(h)!=set(range(S)):continue
        for flat in itertools.product(range(C),repeat=S*M):
            stats['total']+=1
            if set(flat)!=set(range(C)):continue
            E=[flat[s*M:(s+1)*M]for s in range(S)];delta=[[h[c]for c in row]for row in E]
            if not strong(delta)or not minimal(E,delta):continue
            stats['used_connected_minimal']+=1;maps=uniform(E,delta,C)
            if maps is None:continue
            stats['uniform']+=1;assert C%S==0
            for start,other,phi in maps:
                psi=[]
                for s in range(S):
                    images={h[phi[c]]for c in range(C)if h[c]==s};assert len(images)==1;psi.append(images.pop())
                assert sorted(psi)==list(range(S))and psi[start]==other
                assert all(E[psi[s]][p]==phi[E[s][p]]and delta[psi[s]][p]==psi[delta[s][p]]for s in range(S)for p in range(M))
            if S==C and C==3:
                gens=[tuple(delta[s][p]for s in range(S))for p in range(M)]
                assert all(sorted(g)==list(range(S))for g in gens)and len(group(gens))==C
    return stats
def fixtures():
    rng=random.Random(801000);chart=rng.sample(range(83),83);h=[None]*83
    for s,c in enumerate(chart):h[c]=s
    steps=[1,2,5];delta=[[(s+p)%83 for p in steps]for s in range(83)];E=[[chart[t]for t in row]for row in delta]
    prime=dict(name='prime_cyclic83',h=h,E=E,delta=delta,automorphisms=[])
    for t in range(83):
        phi=[None]*83
        for s,c in enumerate(chart):phi[c]=chart[(s+t)%83]
        prime['automorphisms'].append(dict(states=[(s+t)%83 for s in range(83)],outputs=phi))
    # Nonabelian dihedral group of order12, seven output copies =>84 labels.
    elements=list(itertools.product(range(6),range(2)));index={g:i for i,g in enumerate(elements)}
    def mul(a,b):return ((a[0]+(-1 if a[1]else 1)*b[0])%6,a[1]^b[1])
    commands=[(g,b)for g in elements if g!=(0,0)for b in range(7)][:37]
    delta=[[index[mul(s,g)]for g,b in commands]for s in elements];E=[[7*index[mul(s,g)]+b for g,b in commands]for s in elements]
    composite=dict(name='composite84_nonabelian12',h=[c//7 for c in range(84)],E=E,delta=delta,automorphisms=[])
    for g in elements:
        psi=[index[mul(g,s)]for s in elements];phi=[7*psi[c//7]+c%7 for c in range(84)]
        composite['automorphisms'].append(dict(states=psi,outputs=phi))
    h=[0,0,1,1,2];E=[[2,4],[1,4],[0,3]];delta=[[h[c]for c in row]for row in E]
    nonuniform=dict(name='prime5_nonuniform_clock3',h=h,E=E,delta=delta,failure_word=[0,1,0,0],failure_starts=[0,1])
    decks=list(itertools.permutations(range(3)));idx={d:i for i,d in enumerate(decks)};moves=[(1,0,2),(2,0,1)]
    delta=[[idx[tuple(d[i]for i in p)]for p in moves]for d in decks];E=[[decks[t][0]for t in row]for row in delta]
    hidden=dict(name='prime3_hidden_deck6',E=E,delta=delta,automorphisms=[])
    for phi in itertools.permutations(range(3)):
        hidden['automorphisms'].append(dict(states=[idx[tuple(phi[c]for c in d)]for d in decks],outputs=list(phi)))
    return [prime,composite,nonuniform,hidden]
def main():
    start=time.monotonic();stats=[census(*args)for args in [(2,3,2),(3,3,2),(2,4,2)]]
    assert stats[0]['uniform']==0 and stats[1]['uniform']>0 and stats[2]['uniform']>0
    plants=fixtures()
    for f in plants:
        assert strong(f['delta'])and minimal(f['E'],f['delta'])
        C=max(max(row)for row in f['E'])+1;assert set(c for row in f['E']for c in row)==set(range(C))
        if 'h'in f:assert all(f['delta'][s][p]==f['h'][f['E'][s][p]]for s in range(len(f['E']))for p in range(len(f['E'][0])))
        if 'automorphisms'in f:
            images=set()
            for auto in f['automorphisms']:
                psi,phi=auto['states'],auto['outputs'];images.add(psi[0])
                assert sorted(psi)==list(range(len(f['E'])))and sorted(phi)==list(range(C))
                assert all(f['E'][psi[s]][p]==phi[f['E'][s][p]]and f['delta'][psi[s]][p]==psi[f['delta'][s][p]]for s in range(len(f['E']))for p in range(len(f['E'][0])))
                if 'h'in f:assert all(phi[c]==c for c in range(C))or all(phi[c]!=c for c in range(C))
            assert len(images)==len(f['E'])
        else:assert uniform(f['E'],f['delta'],C)is None
    (HERE/'fixtures.json').write_text(json.dumps(plants,indent=2)+'\n')
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    windows=[('A','E4',68,102,'W4',71),('B','W1',29,57,'E2',34)];maps={};occ={}
    for name,a,s,e,b,t in windows:
        m={}
        for k in range(e-s):
            x,y=rows[a][s+k],rows[b][t+k];assert m.get(x,y)==y;m[x]=y;occ.setdefault((name,x,y),[]).append([a,s+k,b,t+k])
        assert len(m)==len(set(m.values()));maps[name]=m
    A,B=maps['A'],maps['B'];Bi={v:k for k,v in B.items()};assert A[Bi[63]]==60 and Bi[A[63]]==49
    assert B[A[77]]==77
    cert=[dict(map=n,edge=[x,y],occurrences=occ[(n,x,y)])for n,x,y in [('A',13,60),('A',63,31),('B',13,63),('B',49,31),('A',77,79),('B',79,77)]]
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'fixtures.json']
    assert A[B[79]]==79 and A[B[13]]==31
    assert rows['W4'][90:92]==[79,6]and rows['E2'][45:47]==[6,13]
    result=dict(census=stats,raw_certificate=cert,left=60,right=49,fixed_return=77,
                composite_fixed=[79,79],composite_moved=[13,31],continuation_path=[79,6,13],
                path_occurrences=[['W4',90,92],['E2',45,47]],seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(census=stats,seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
