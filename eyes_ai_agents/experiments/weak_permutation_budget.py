"""Disjoint-cycle input budget for a common fixed permutation clock."""
import json
from hashlib import sha256
from pathlib import Path
from weak_permutation_orbits import CORPUS, ties, components

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    edges={(data[a][t],data[b][u],u-t) for es in ties(data).values() for (a,t),(b,u) in es}
    blocks=components(edges)
    pos1,lens1=next(b for b in blocks if 16 in b[0])
    pos2,lens2=next(b for b in blocks if 5 in b[0])
    assert lens1==[19] and 19 not in lens2
    times=[{i for row in data.values() for i,c in enumerate(row[1:]) if c==x} for x in range(83)]
    def used(pos,n):
        return len({(v-t)%n for x,v in pos.items() for t in times[x]})
    assert used(pos1,19)==19
    other=set(range(83))-set(pos1)-set(pos2)
    # A cycle of size n needs n distinct eligible labels. Each one needs
    # at least as many inputs as its number of observed time residues.
    costs=[0]
    best=[0]
    for n in range(1,len(other)+1):
        costs.append(sorted(len({t%n for t in times[x]}) for x in other)[n-1])
        best.append(min(costs[i]+best[n-i] for i in range(1,n+1)))
    cases={n:[19,used(pos2,n),best[64-n]] for n in lens2 if n<=64}
    lower=min(map(sum,cases.values()))
    print(lower,[(k,v) for k,v in cases.items() if sum(v)==lower])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(lower=lower,cases=cases,individual_cost=costs,partition_cost=best,coordinates='raw zero-based header-inclusive, common origin at raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('weak_permutation_orbits.py'),path.with_name('paperclip_hidden_predecessor.py'))}),indent=1))

if __name__=='__main__':main()
