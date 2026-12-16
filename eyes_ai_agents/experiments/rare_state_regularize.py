"""Complete a fitted table to a reversible permutation for each plaintext input."""
from pathlib import Path
import hashlib,json,itertools
import networkx as nx
from rare_state_exceptions import ROOT,HERE


def complete(witness):
    tables=[{int(c):v for c,v in row.items()} for row in witness['table']]
    states=len(tables);exits={c:{row[c] for row in tables if c in row} for c in range(83)}
    incoming=[sum(v==s for row in tables for v in row.values()) for s in range(states)]
    lower=max(max(map(len,tables)),max(incoming))
    upper=min(sum(s not in exits[c] for c in exits) for s in range(states))
    for k in range(lower,upper+1):
        g=nx.DiGraph();g.add_nodes_from(['src','sink'])
        for s,row in enumerate(tables):
            g.add_edge('src',('s',s),capacity=k-len(row))
            g.add_edge(('d',s),'sink',capacity=k-incoming[s])
            for c in range(83):
                if c in row or s in exits[c]:continue
                g.add_edge(('s',s),(s,c),capacity=1)
                for dest in exits[c]:g.add_edge((s,c),('d',dest),capacity=1)
        flow,values=nx.maximum_flow(g,'src','sink')
        if flow!=sum(k-len(row) for row in tables):continue
        filled=[row.copy() for row in tables]
        for s,row in enumerate(tables):
            for c in range(83):
                if (s,c) in values:
                    for (_,d),v in values[s,c].items():
                        if v:filled[s][c]=d
        # A regular bipartite multigraph decomposes into k perfect matchings.
        used=[row.copy() for row in filled]
        alphabet=[]
        for _ in range(k):
            for perm in itertools.permutations(range(states)):
                if all(d in used[s].values() for s,d in enumerate(perm)):break
            else:raise ValueError('missing perfect matching')
            letters=[]
            for s,d in enumerate(perm):
                c=next(c for c,v in used[s].items() if v==d)
                letters.append(c);del used[s][c]
            alphabet.append(dict(output=letters,advance=perm))
        assert all(c not in filled[d] for row in filled for c,d in row.items())
        return dict(k=k,root=witness['root'],alphabet=alphabet)
    return None


def audit(key,rows):
    words=[]
    for row in rows:
        s=key['root'];w=[]
        for c in row:
            choices=[i for i,g in enumerate(key['alphabet']) if g['output'][s]==c]
            assert len(choices)==1
            i=choices[0];w.append(i);s=key['alphabet'][i]['advance'][s]
        for c,i in zip(reversed(row),reversed(w)):
            g=key['alphabet'][i];s=g['advance'].index(s);assert g['output'][s]==c
        assert s==key['root'];words.append(w)
    return words


def main():
    p=HERE/'rare_state_root_fit.json';src=ROOT/'data/corpus.json'
    rows=list(json.loads(src.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    res=[]
    for i,r in enumerate(json.loads(p.read_bytes())['results']['target6']):
        if r['replay']:
            c=complete(r['replay'])
            if c:res.append(dict(i=i,key=c,inputs=audit(c,rows)))
    print('regular',[(r['i'],r['key']['k']) for r in res])
    paths=[p,src,HERE/'rare_state_regularize.py']
    (HERE/'rare_state_regularize.json').write_text(json.dumps(dict(results=res,coords='full raw0 shared root, local plaintext indices only',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
