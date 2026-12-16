from pathlib import Path
import hashlib, itertools, json, random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def graph(rows, h, prefix, n=83):
    adj = [[] for _ in range(2*n)]
    for name, row in rows.items():
        stop = 2*len(row)//3 if prefix else len(row)
        for i in range(h, stop-1):
            a, b = 2*row[i]+1, 2*row[i+1]
            edge = [name, i, a, b]
            adj[a].append((b, edge))
            adj[b].append((a, edge))
    components, tree = [], []
    seen = set()
    for root in range(2*n):
        if root in seen:
            continue
        seen.add(root)
        stack, component = [root], []
        while stack:
            a = stack.pop()
            component.append(a)
            for b, edge in adj[a]:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
                    tree.append(edge)
        components.append(sorted(component))
    return {"components": components, "tree": tree}

def main():
    corpus = json.loads((ROOT/'data/corpus.json').read_text())
    rows = corpus['full']
    assert sum(map(len, rows.values())) == 1036
    # Known plaintext-pair assignment: 83 ciphertext homophones for nine pairs.
    rng = random.Random(308001)
    pairs = [(v//3 % 3, v % 3) for v in range(83)]
    pools = {p: [v for v,q in enumerate(pairs) if p == q] for p in pairs}
    plant = {}
    for name, row in rows.items():
        text = [rng.randrange(3) for _ in range(len(row)+1)]
        plant[name] = [rng.choice(pools[a,b]) for a,b in zip(text,text[1:])]
    recovery = []
    for h in [0,1]:
        for prefix in [True,False]:
            result = graph(plant,h,prefix)
            values = [c for p in pairs for c in p]
            assert all(len({values[v] for v in component}) == 1
                       for component in result['components'])
            recovery.append(len(result['components']))
    positive = graph({'P':[0,1,2,3,0]},0,False,n=4)
    # Mapping 0=00, 1=01, 2=11, 3=10 encodes 001100.
    truth = [0,0,0,1,1,1,1,0]
    assert all(len({truth[v] for v in c})==1 for c in positive['components'])
    negative = graph({'N':[0,0,1,1,0]},0,False,n=2)
    assert len(negative['components']) == 1
    tiny = 0
    for n in [1,2,3]:
        for row in itertools.product(range(n), repeat=4):
            result = graph({'T':row},0,False,n=n)
            for assignment in itertools.product(range(2),repeat=2*n):
                direct = all(assignment[2*a+1] == assignment[2*b]
                             for a,b in zip(row,row[1:]))
                collapsed = all(len({assignment[v] for v in c})==1
                                for c in result['components'])
                assert direct == collapsed
                tiny += 1
    actual = {}
    for h in [0,1]:
        for prefix in [True,False]:
            actual[f'h{h}_'+('prefix' if prefix else 'full')] = graph(rows,h,prefix)
    controls = []
    for k in range(16):
        rng = random.Random(308100+k)
        rename = list(range(83)); rng.shuffle(rename)
        transported = {name:[rename[v] for v in row] for name,row in rows.items()}
        counts = {}
        for h in [0,1]:
            for prefix in [True,False]:
                key = f'h{h}_'+('prefix' if prefix else 'full')
                got = graph(transported,h,prefix)
                expected = {frozenset(2*rename[v//2]+v%2 for v in c)
                            for c in actual[key]['components']}
                assert {frozenset(c) for c in got['components']} == expected
                counts[key] = len(got['components'])
        controls.append({'rename':rename,'counts':counts})
    result = {'hashes':{str(p.relative_to(ROOT)):sha(p) for p in
                       [ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]},
              'actual':actual,'recovery_component_counts':recovery,
              'plant':{'rows':plant,'pair_key':pairs,
                       'rows_sha256':hashlib.sha256(json.dumps(plant,separators=(',',':')).encode()).hexdigest(),
                       'key_sha256':hashlib.sha256(json.dumps(pairs,separators=(',',':')).encode()).hexdigest()},
              'tiny_assignments_checked':tiny,'controls':controls}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:[len(c) for c in v['components']] for k,v in actual.items()})
    print('Tiny exact assignments checked:',tiny)

if __name__ == '__main__': main()
