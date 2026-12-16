"""Independent certificate replay; imports neither producer nor helper."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS = [(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def components(vertices, edges):
    adjacency = {v:set() for v in vertices}
    for a,b in edges:
        adjacency[a].add(b); adjacency[b].add(a)
    todo = set(vertices); result = []
    while todo:
        stack = [min(todo)]; found = set()
        while stack:
            v = stack.pop()
            if v in found:
                continue
            found.add(v); stack.extend(adjacency[v]-found)
        todo -= found; result.append(found)
    return result


def choices(rows):
    edges = []
    for a,s,b,t,n in WINDOWS:
        pairs = [(rows[a][s+i], rows[b][t+i]) for i in range(1,n)]
        assert len(set(x for x,y in pairs)) == len(set(y for x,y in pairs))
        assert all(len({v for u,v in pairs if u==x})==1 for x,y in pairs)
        edges.extend(pairs)
    blocks = components(range(83),edges)
    eligible = sorted(set().union(*(b for b in blocks if len(b)<=5)))
    # Enumerate five vertices directly, independently of the producer's block recursion.
    answer = []
    for c in itertools.combinations(eligible,5):
        selected = set(c)
        if all((x in selected)==(y in selected) for x,y in edges):
            answer.append(list(c))
    return answer


def degree(rows,aux,h):
    masks = [0]*83; aux = set(aux)
    for row in rows:
        stream = [c for c in row[h:] if c not in aux]
        for k in range(2,len(stream)):
            a,b = stream[k-2],stream[k]
            if a!=b:
                masks[a] |= 1<<b; masks[b] |= 1<<a
    return [m.bit_count() for m in masks]


def regenerate(seed,lengths):
    rng = random.Random(seed)
    labels = rng.sample(range(83),83)
    starts = [rng.sample(range(13),13) for _ in lengths]
    aux_starts = [rng.randrange(5) for _ in lengths]
    cells = [(p,t) for p,n in enumerate(lengths) for t in range(n)]
    edges = [((a,s+i),(b,t+i)) for a,s,b,t,n in WINDOWS for i in range(1,n)]
    groups = components(cells,edges)
    owner = {v:k for k,g in enumerate(groups) for v in g}
    codes = {}
    for cell in cells:
        codes[owner[cell]] = rng.randrange(16)
    inputs = [[codes[owner[p,t]] for t in range(n)] for p,n in enumerate(lengths)]
    rows = []
    for p,ops in enumerate(inputs):
        pos = [starts[p].index(card) for card in range(13)]
        z = aux_starts[p] if seed%2 else 0
        row = []
        for code in ops:
            if code>=11:
                row.append(labels[78+(code-11+z)%5])
                z = (z+1)%5 if seed%2 else 0
            else:
                j = code+2
                pivot = pos.index(0); common = pos.index(1); selected = pos.index(j)
                a,b = sorted((common,selected))
                row.append(labels[a*(25-a)//2+b-a-1])
                pos[pivot]=1; pos[common]=j; pos[selected]=0
        rows.append(row)
    key = dict(labels=labels,starts=starts,aux_starts=aux_starts,cyclic=bool(seed%2))
    return rows,inputs,key


def main():
    receipt = json.loads((HERE/'result.json').read_bytes())
    for name,expected in receipt['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    full = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows = [full[n] for n in NAMES]
    assert sum(map(len,rows))==1036
    aux_choices = choices(rows)
    assert len(aux_choices)==1573
    witnesses = 0
    for r in receipt['results']:
        h = r['payload_raw_offset']
        assert r['status']=='ALL_REJECTED' and not r['survivors']
        assert r['tested']==1573 and r['choices']==aux_choices
        assert sorted(x['auxiliary'] for x in r['rejections'])==aux_choices
        for rejection in r['rejections']:
            aux = set(rejection['auxiliary']); eye = rejection['eye']
            assert eye not in aux and rejection['degree']>22
            neighbors = rejection['neighbors']
            assert len(neighbors)==23 and len({x['eye'] for x in neighbors})==23
            for neighbor in neighbors:
                other = neighbor['eye']; p,i,j,k = neighbor['raw_events']
                assert other not in aux and other!=eye
                assert 0<=p<9 and h<=i<j<k<len(rows[p])
                assert [t for t in range(i,k+1) if rows[p][t] not in aux]==[i,j,k]
                assert {rows[p][i],rows[p][k]}=={eye,other}
                witnesses += 1
            degrees = degree(rows,aux,h)
            assert degrees[eye]==rejection['degree']
    print('target certificates',witnesses,flush=True)
    source_choices = 0; source_moves = 0
    for control in receipt['controls']:
        src = control['source']
        generated,inputs,key = regenerate(src['seed'],list(map(len,rows)))
        assert generated==src['rows']
        assert digest(generated)==src['source_sha256']
        assert digest(inputs)==src['input_sha256']
        assert digest(key)==src['key_sha256']
        candidates = choices(generated)
        for r in control['results']:
            assert candidates==r['choices'] and r['tested']==len(candidates)
            h = r['payload_raw_offset']; survivors = []
            for c in candidates:
                d = degree(generated,c,h)
                if max(d)<=22:
                    survivors.append(dict(auxiliary=c,status='DEGREE_RELAXATION_SURVIVES',max_degree=max(d)))
            assert survivors==r['survivors'] and len(survivors)==1
            assert survivors[0]['auxiliary']==src['auxiliary']
            source_choices += len(candidates)
        source_moves += sum(map(len,generated))
        print('source',src['seed'],'all candidates checked',len(candidates),flush=True)
    words = equal = 0
    for n in range(3,14):
        for ops in itertools.product(range(2,n),repeat=3):
            pos = list(range(n)); out = []
            for j in ops:
                out.append({pos.index(1),pos.index(j)})
                p,c,s = pos.index(0),pos.index(1),pos.index(j)
                pos[p]=1;pos[c]=j;pos[s]=0
            assert out[0]&out[2]
            equal += out[0]==out[2]; words += 1
    assert receipt['tiny']==dict(words=words,identical_lag2=equal)
    report = dict(status='PASS',target_auxiliary_sets=1573,target_framings=3,
                  raw_neighbor_witnesses=witnesses,source_candidate_framings=source_choices,
                  independent_source_moves=source_moves,tiny_words=words,identical_lag2=equal,
                  receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                  audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
