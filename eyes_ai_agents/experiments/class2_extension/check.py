"""N77 standalone symmetric-coordinate/DFS audit. Imports no producer/engine."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
Z=(0,0,0,0,0,0)
UNITS=[tuple(int(k==j) for k in range(6)) for j in range(3)]


def hbytes(b): return hashlib.sha256(b).hexdigest()
def digest(x): return hbytes(json.dumps(x,sort_keys=True,separators=(',',':')).encode())


def chart(a):
    return tuple(a[:3])+tuple((a[k+3]-3*a[i]*a[j])%5 for k,(i,j) in enumerate([(0,1),(0,2),(1,2)]))


def times(a,b):
    x,y,z,p,q,r=a
    X,Y,V,P,Q,R=b
    return ((x+X)%5,(y+Y)%5,(z+V)%5,(p+P+3*(x*Y-y*X))%5,
            (q+Q+3*(x*V-z*X))%5,(r+R+3*(y*V-z*Y))%5)


def inverse(a): return tuple(-v%5 for v in a)


def evaluate(w):
    a=Z
    for t in w:
        assert isinstance(t,int) and 1<=abs(t)<=3
        g=UNITS[abs(t)-1]
        a=times(a,g if t>0 else inverse(g))
    return a


def solve(nodes,edges):
    neighbors={v:[] for v in nodes}
    for e in edges:
        u,v,j=e['u'],e['v'],e['generator']
        neighbors[u].append((v,UNITS[j]))
        neighbors[v].append((u,inverse(UNITS[j])))
    visited=set()
    pairs=[]
    components=[]
    for root in sorted(nodes):
        if root in visited: continue
        paths={root:Z}
        stack=[root]
        while stack:
            u=stack.pop()
            for v,g in reversed(neighbors[u]):
                if v not in paths:
                    paths[v]=times(paths[u],g)
                    stack.append(v)
        visited.update(paths)
        loops=set()
        for e in edges:
            if e['u'] in paths:
                loops.add(times(times(paths[e['u']],UNITS[e['generator']]),inverse(paths[e['v']])))
        loops.discard(Z)
        steps=sorted(loops | {inverse(v) for v in loops})
        group={Z}
        stack=[Z]
        while stack:
            a=stack.pop()
            for b in steps:
                c=times(b,a)  # Left expansion, unlike producer right BFS.
                if c not in group:
                    group.add(c)
                    stack.append(c)
        local=[]
        for u,v in itertools.combinations(sorted(paths),2):
            if times(paths[u],inverse(paths[v])) in group:
                pairs.append([u,v]); local.append([u,v])
        components.append({'vertices':sorted(paths),'subgroup_order':len(group),
                           'coset_action_size':15625//len(group),'collision_pairs':local})
    return {'status':'EXCLUDED' if pairs else 'COMPATIBLE','collision_pairs':sorted(pairs),'components':components}


def certificate(cert,nodes,edges):
    assert cert and cert['pair'][0] < cert['pair'][1]
    paths={int(k):w for k,w in cert['paths'].items()}
    roots=[u for u,w in paths.items() if not w]
    assert len(roots)==1
    root=roots[0]
    # A signed path must be supported by source edges at every step.
    adjacent={}
    for e in edges:
        u,v,j=e['u'],e['v'],e['generator']+1
        adjacent.setdefault((u,j),set()).add(v)
        adjacent.setdefault((v,-j),set()).add(u)
    assert set(paths).issubset(nodes)
    for u,w in paths.items():
        at={root}
        for t in w:
            at=set().union(*(adjacent.get((v,t),set()) for v in at))
        assert at=={u}
    loops=[]
    for loop in cert['loops']:
        e=edges[loop['edge']]
        expected=paths[e['u']]+[e['generator']+1]+[-t for t in paths[e['v']][::-1]]
        assert loop['word']==expected
        v=evaluate(expected)
        assert chart(loop['value'])==v
        loops.append(v)
    a=Z
    for t in cert['product']:
        assert 1<=abs(t)<=len(loops)
        v=loops[abs(t)-1]
        a=times(a,v if t>0 else inverse(v))
    u,v=cert['pair']
    assert a==times(evaluate(paths[u]),inverse(evaluate(paths[v])))==chart(cert['target'])
    return True


def compare(saved,nodes,edges):
    exact=solve(nodes,edges)
    assert exact['status']==saved['status']
    assert exact['collision_pairs']==saved['collision_pairs']
    assert exact['components']==[{k:c[k] for k in exact['components'][0]} for c in saved['components']]
    if saved['status']=='EXCLUDED': certificate(saved['certificate'],nodes,edges)
    else: assert saved['certificate'] is None


def source(raw,full):
    edges=[]
    for j,(a,s,b,t,n) in enumerate([('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]):
        for k in range(n if full else n*2//3):
            edges.append({'u':raw[a][s+k],'v':raw[b][t+k],'generator':j,'source':[a,s+k,b,t+k]})
    return edges


def valid_corpus(raw):
    assert list(raw)==['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    assert list(map(len,raw.values()))==[99,103,118,102,137,124,119,120,114]
    assert sum(map(len,raw.values()))==1036
    assert set(itertools.chain.from_iterable(raw.values()))==set(range(83))


def verify_plant(c):
    assert c['input_sha256']==digest([c['nodes'],c['edges']])
    assert c['key_sha256']==digest(c.get('key'))
    if c['kind']=='regular':
        key=c['key']
        q={u:chart(v) for u,v in zip(key['coordinate_labels'],key['coordinates'])}
        assert set(q)==set(c['nodes']) and len(set(q.values()))==100
        for e in c['edges']:
            assert times(q[e['u']],UNITS[e['generator']])==q[e['v']]
    elif c['kind']=='nonregular':
        labels=c['key']['coordinate_labels']
        r,s,t=c['key']['third_parameters']
        q={u:divmod(k,5) for k,u in enumerate(labels)}
        maps=[{} for _ in range(3)]
        for e in c['edges']:
            a,b=q[e['u']]
            expect=[((a+1)%5,b),(a,(b+a)%5),((a+r)%5,(b+s*(a+r)+t)%5)][e['generator']]
            assert q[e['v']]==expect
            maps[e['generator']][e['u']]=e['v']
        assert all(len(m)==25 and len(set(m.values()))==25 for m in maps)
        assert any(maps[0][maps[1][u]]!=maps[1][maps[0][u]] for u in q)
    compare(c['full'],c['nodes'],c['edges'])
    if 'prefix' in c:
        prefix=[]
        for j in range(3):
            part=[e for e in c['edges'] if e['generator']==j]
            prefix+=part[:len(part)*2//3]
        compare(c['prefix'],c['nodes'],prefix)


def reject(fn):
    try: fn()
    except (AssertionError,KeyError,IndexError,ValueError): return
    raise AssertionError('damaged artifact accepted')


def main():
    out=HERE/'results'
    index=json.loads((out/'index.json').read_text())
    assert hbytes((out/'details.json.gz').read_bytes())==index['details_sha256']
    for p,h in index['source_hashes'].items(): assert hbytes((HERE/p).read_bytes())==h
    for p,h in index['input_hashes'].items(): assert hbytes((ROOT/p).read_bytes())==h
    d=json.loads(gzip.decompress((out/'details.json.gz').read_bytes()))
    assert index['cells']==1036 and index['solution_claim'] is False and index['statistical_controls']==0
    cases=d['preflight']['cases']
    assert [(c['kind'],c['index']) for c in cases]==[(k,i) for k in ['nonregular','regular','cycle_negative'] for i in range(16)]+[('class3_negative',0)]
    for c in cases: verify_plant(c)
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
    valid_corpus(raw)
    assert [len(source(raw,f)) for f in [False,True]]==[65,99]
    for s in ['prefix','full']: compare(d['target'][s],list(range(83)),source(raw,s=='full'))
    assert [c['index'] for c in d['invariance_controls']]==list(range(16))
    for c in d['invariance_controls']:
        labels=c['labels']
        assert sorted(labels)==list(range(83)) and digest(labels)==c['key_sha256']
        changed={n:[labels[x] for x in row] for n,row in raw.items()}
        assert digest(changed)==c['raw_sha256']
        for s in ['prefix','full']:
            compare(c['result'][s],list(range(83)),source(changed,s=='full'))
            expected=sorted(sorted([labels[u],labels[v]]) for u,v in d['target'][s]['collision_pairs'])
            assert expected==c['result'][s]['collision_pairs']
    damaged=json.loads(json.dumps(raw)); damaged['W1'].pop()
    reject(lambda:valid_corpus(damaged))
    cert=d['target']['prefix']['certificate'] or cases[-1]['full']['certificate']
    nodes=list(range(83)) if d['target']['prefix']['certificate'] else cases[-1]['nodes']
    edges=source(raw,False) if d['target']['prefix']['certificate'] else cases[-1]['edges']
    bad=json.loads(json.dumps(cert)); bad['pair']=[bad['pair'][0]]*2
    reject(lambda:certificate(bad,nodes,edges))
    bad=json.loads(json.dumps(cert)); bad['target'][0]=(bad['target'][0]+1)%5
    reject(lambda:certificate(bad,nodes,edges))
    bad=json.loads(json.dumps(cert)); bad['loops'][0]['edge']=len(edges)
    reject(lambda:certificate(bad,nodes,edges))
    report={'experiment':'N77','status':'PASS','checker_sha256':hbytes(Path(__file__).read_bytes()),
            'index_sha256':hbytes((out/'index.json').read_bytes()),'details_sha256':index['details_sha256'],
            'known_action_fixtures':32,'negative_action_fixtures':17,'fixture_prefix_analyses':32,
            'actual_analyses':2,'global_renaming_analyses':32,'artifact_negatives':4,
            'method':'independent symmetric-coordinate left subgroup closure and DFS',
            'limitations':'same-agent code audit; no independent human review or historical solution'}
    with (out/'audit.json').open('x',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__': main()
