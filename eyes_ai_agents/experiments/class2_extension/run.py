"""Frozen N77 producer; full corpus, no plaintext or key search."""
import gzip
import hashlib
import json
import random
import time
from pathlib import Path
import engine as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',39,'E2',74,32), ('E4',57,'E5',58,33), ('E4',68,'W4',71,34)]
EXPECTED = [99,103,118,102,137,124,119,120,114]


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def filehash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N77|20261030|{role}|{i}'.encode()).digest()[:8], 'big')


def source_edges(raw, full):
    return [{'u': raw[a][s+t], 'v': raw[b][r+t], 'generator': j,
             'source': [a,s+t,b,r+t]}
            for j, (a,s,b,r,n) in enumerate(WINDOWS)
            for t in range(n if full else 2*n//3)]


def split_edges(edges):
    out = []
    for j in range(3):
        part = [e for e in edges if e['generator'] == j]
        out += part[:2*len(part)//3]
    return out


def nonregular(i):
    rng = random.Random(seed('nonregular', i))
    labels = rng.sample(range(25), 25)
    third = [rng.randrange(5) for _ in range(3)]
    def action(a,b,j):
        if j == 0:
            return ((a+1)%5,b)
        if j == 1:
            return (a,(b+a)%5)
        r,s,t = third
        return ((a+r)%5,(b+s*(a+r)+t)%5)
    edges = [{'u':labels[5*a+b], 'v':labels[5*c+d], 'generator':j}
             for j in range(3) for a in range(5) for b in range(5)
             for c,d in [action(a,b,j)]]
    return {'kind':'nonregular', 'index':i, 'nodes':list(range(25)), 'edges':edges,
            'key':{'coordinate_labels':labels, 'third_parameters':third}}


def regular(i):
    rng = random.Random(seed('regular',i))
    values, at = {E.ZERO}, E.ZERO
    while len(values) < 100:
        at = E.mul(at, rng.choice(E.GEN))
        values.add(at)
    values = sorted(values)
    labels = rng.sample(range(100),100)
    inverse = {v:labels[k] for k,v in enumerate(values)}
    edges = [{'u':inverse[u], 'v':inverse[v], 'generator':j}
             for j,g in enumerate(E.GEN) for u in values for v in [E.mul(u,g)] if v in inverse]
    return {'kind':'regular', 'index':i, 'nodes':list(range(100)), 'edges':edges,
            'key':{'coordinates':values, 'coordinate_labels':labels}}


def negative(i):
    n = [2,3,4,6][i%4]
    return {'kind':'cycle_negative', 'index':i, 'nodes':list(range(n)),
            'edges':[{'u':u,'v':(u+1)%n,'generator':i%3} for u in range(n)]}


def class3():
    def code(x,y,z):
        return 25*x+5*y+z
    edges=[]
    for j in range(3):
        for x in range(5):
            for y in range(5):
                for z in range(5):
                    q = [((x+y)%5,y,z), (x,(y+z)%5,z), (x,y,(z+1)%5)][j]
                    edges.append({'u':code(x,y,z),'v':code(*q),'generator':j})
    return {'kind':'class3_negative','index':0,'nodes':list(range(125)),'edges':edges}


def preflight():
    rng = random.Random(seed('arithmetic',0))
    for _ in range(512):
        a,b,c = [tuple(rng.randrange(5) for _ in range(6)) for _ in range(3)]
        assert E.mul(E.mul(a,b),c) == E.mul(a,E.mul(b,c))
        assert E.mul(a,E.inv(a)) == E.mul(E.inv(a),a) == E.ZERO
    for _ in range(128):
        a,b,c = [tuple(rng.randrange(5) for _ in range(6)) for _ in range(3)]
        v=E.ZERO
        for _ in range(5): v=E.mul(v,a)
        assert v == E.ZERO
        comm=E.mul(E.mul(E.mul(a,b),E.inv(a)),E.inv(b))
        assert E.mul(comm,c) == E.mul(c,comm)
    cases = [nonregular(i) for i in range(16)] + [regular(i) for i in range(16)]
    cases += [negative(i) for i in range(16)] + [class3()]
    for c in cases:
        c['key_sha256'] = digest(c.get('key'))
        c['input_sha256'] = digest([c['nodes'],c['edges']])
        c['full'] = E.analyze(c['nodes'],c['edges'])
        expected = 'EXCLUDED' if 'negative' in c['kind'] else 'COMPATIBLE'
        assert c['full']['status'] == expected, (c['kind'],c['index'],c['full']['status'])
        if expected == 'COMPATIBLE':
            c['prefix'] = E.analyze(c['nodes'],split_edges(c['edges']))
            assert c['prefix']['status'] == 'COMPATIBLE'
    assert cases[0]['full']['components'][0]['subgroup_order'] > 1
    # Noncommuting 25-state action: taking normal stabilizer closure would be wrong.
    maps = [[None]*25 for _ in range(3)]
    for e in cases[0]['edges']: maps[e['generator']][e['u']] = e['v']
    assert any(maps[0][maps[1][u]] != maps[1][maps[0][u]] for u in range(25))
    return {'arithmetic_associativity_inverse':512, 'exponent_centrality':128,
            'regular':16,'nonregular':16,'cycle_negative':16,'class3_negative':1,'cases':cases}


def main():
    out = HERE/'results'
    out.mkdir(exist_ok=True)
    assert not (out/'index.json').exists() and not (out/'details.json.gz').exists()
    started=time.monotonic()
    inputs={p:filehash(ROOT/p) for p in ['data/corpus.json','data/relations.json']}
    assert inputs['data/corpus.json']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert inputs['data/relations.json']=='909219b9a5f17edf28a90893c2661e98bb680c43492b3b4dccebf5e33a86ae1f'
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    raw=corpus['full']
    assert [len(raw[n]) for n in corpus['names']]==EXPECTED and sum(map(len,raw.values()))==1036
    assert [list(w) for w in WINDOWS]==[json.loads((ROOT/'data/relations.json').read_text())['windows'][i] for i in [0,3,8]]
    gates=preflight()
    print('PREFLIGHT PASS: 32 positives, 17 negatives, 640 arithmetic checks',flush=True)
    target={scope:E.analyze(list(range(83)),source_edges(raw,scope=='full')) for scope in ['prefix','full']}
    controls=[]
    for i in range(16):
        labels=random.Random(seed('invariance',i)).sample(range(83),83)
        changed={n:[labels[x] for x in row] for n,row in raw.items()}
        result={s:E.analyze(list(range(83)),source_edges(changed,s=='full')) for s in ['prefix','full']}
        for s in result:
            assert result[s]['status']==target[s]['status']
            expected=sorted(sorted([labels[u],labels[v]]) for u,v in target[s]['collision_pairs'])
            assert result[s]['collision_pairs']==expected
        controls.append({'index':i,'labels':labels,'key_sha256':digest(labels),
                         'raw_sha256':digest(changed),'result':result})
    details={'preflight':gates,'target':target,'invariance_controls':controls}
    payload=gzip.compress(json.dumps(details,sort_keys=True,separators=(',',':')).encode(),mtime=0)
    with (out/'details.json.gz').open('xb') as f: f.write(payload)
    index={'experiment':'N77','coordinates':'zero-based, header-inclusive, half-open',
           'model':'class<=2, exponent5, arbitrary finite action of three generators',
           'input_hashes':inputs,'windows':WINDOWS,'cells':1036,'source_edges':{'prefix':65,'full':99},
           'source_hashes':{p:filehash(HERE/p) for p in ['PROTOCOL.md','THEOREM.md','engine.py','run.py','check.py']},
           'details_sha256':filehash(out/'details.json.gz'),'runtime_seconds':time.monotonic()-started,
           'summary':{s:{'status':r['status'],'collision_pairs':len(r.get('collision_pairs',[])),
                         'components':len(r.get('components',[])),
                         'certificate_pair':r.get('certificate',{}).get('pair') if r.get('certificate') else None}
                      for s,r in target.items()},'audit':'pending separate checker',
           'solution_claim':False,'plaintext_generated':False,'statistical_controls':0}
    with (out/'index.json').open('x',encoding='utf-8') as f: json.dump(index,f,indent=2)
    print(json.dumps(index['summary'],sort_keys=True),flush=True)


if __name__=='__main__': main()
