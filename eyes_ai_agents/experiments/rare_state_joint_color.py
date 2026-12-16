"""Complete prescribed repeated reads as disjoint matchings and independently replay the key."""
import collections, hashlib,itertools,json,random
from pathlib import Path
from rare_state_e2_refit import here,source,rows
import networkx as nx

def color(record,seed,merge=None):
    rng=random.Random(seed)
    tab=[{int(c):t for c,t in row.items()} for row in record['table']]
    p=record['paths']['E2']
    edges=list(zip(p,rows['E2']))
    g=nx.Graph(zip(edges[39:71],edges[74:106]))
    groups=[sorted(group) for group in nx.connected_components(g)]
    if merge is not None:
        groups=[sorted(set().union(*(set(group) for group,h in zip(groups,merge) if h==j))) for j in range(max(merge)+1)]
    reserved=set().union(*map(set,groups))
    rng.shuffle(groups)
    groups.sort(key=len,reverse=True)
    width=len(tab[0])
    alphabet=[]
    for i in range(width):
        group=groups[i] if i<len(groups) else []
        reserved.difference_update(group)
        force=dict(group)
        if len(force)!=len(group):return
        choices=[collections.defaultdict(list) for _ in tab]
        for s,row in enumerate(tab):
            for c,t in row.items():
                if (s,c) not in reserved and (s not in force or c==force[s]):
                    choices[s][t].append(c)
        perm=next((perm for perm in rng.sample(PERMS,len(PERMS)) if all(t in choices[s] for s,t in enumerate(perm))),None)
        if perm is None:return
        output=[rng.choice(choices[s][t]) for s,t in enumerate(perm)]
        for s,c in enumerate(output):del tab[s][c]
        alphabet.append(dict(output=output,advance=perm))
    root=record['paths']['E2'][0]
    decoded={}
    for n,row in rows.items():
        s=root
        word=[]
        for c in row:
            i,=[i for i,g in enumerate(alphabet) if g['output'][s]==c]
            word.append(i)
            s=alphabet[i]['advance'][s]
        for i,c in zip(reversed(word),reversed(row)):
            s=alphabet[i]['advance'].index(s)
            assert alphabet[i]['output'][s]==c
        assert s==root
        decoded[n]=word
    assert decoded['E2'][39:71]==decoded['E2'][74:106]
    for s in range(6):
        assert len({a['output'][s] for a in alphabet})==width
        for a in alphabet:
            assert sorted(a['advance'])==list(range(6))
            assert all(a['output'][s]!=b['output'][a['advance'][s]] for b in alphabet)
    return dict(root=root,alphabet=alphabet,decoded=decoded)

PERMS=list(itertools.permutations(range(6)))
if __name__=='__main__':
    src=here/'rare_state_joint.json'
    record=json.loads(src.read_bytes())['results']['59']
    for seed in range(1000):
        key=color(record,seed)
        if key:break
    print(seed,bool(key))
    (here/'rare_state_joint_key.json').write_text(json.dumps(dict(key=key,seed=seed,coords='full raw0, all fitted',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))

