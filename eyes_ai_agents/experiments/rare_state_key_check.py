import hashlib, itertools, json
from pathlib import Path
here = Path(__file__).resolve().parent
src = here.parent / 'data/corpus.json'
artifact = here / 'rare_state_balance.json'
rows = json.loads(src.read_bytes())['full']
checks = {}
streams = {}
for run in json.loads(artifact.read_bytes())['results']:
    key = run['regular']
    if not key:
        continue
    abc = key['alphabet']
    root = key['root']
    states = range(6)
    assert all(sorted(g['advance']) == list(states) for g in abc)
    inv = [{g['output'][s]: i for i,g in enumerate(abc)} for s in states]
    assert all(len(row) == len(abc) for row in inv)
    for s in states:
        for g in abc:
            assert g['output'][s] not in inv[g['advance'][s]]
    def encode(word, s):
        out = []
        for i in word:
            out.append(abc[i]['output'][s])
            s = abc[i]['advance'][s]
        return out
    decoded = {}
    for name, row in rows.items():
        s = root
        word = []
        for c in row:
            i = inv[s][c]
            word.append(i)
            s = abc[i]['advance'][s]
        assert encode(word,root) == row
        decoded[name] = word
    assert list(decoded.values()) == run['inputs']
    used = set(itertools.chain.from_iterable(decoded.values()))
    example = None
    for word in itertools.product(sorted(used),repeat=3):
        outputs = [encode(word,s) for s in states]
        repeats = [o[0] == o[2] for o in outputs]
        if any(repeats) and not all(repeats):
            a,b = repeats.index(True), repeats.index(False)
            example = dict(word=word,starts=[a,b],outputs=[outputs[a],outputs[b]])
            break
    checks[run['index']] = dict(width=len(abc), used=len(used),counterexample=example,
        key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
    streams[run['index']] = decoded
a,b = streams[8]['E1'], streams[28]['E1']
pair = next((j,i) for i in range(len(a)) for j in range(i) if (a[i]==a[j]) != (b[i]==b[j]))
receipt = dict(hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,artifact,Path(__file__))},
    coords='raw0 header inclusive, all panels fitted', cells=sum(map(len,rows.values())),checks=checks,
    E1_pair=pair,inputs_by_key=[[w[j] for j in pair] for w in (a,b)])
(here/'rare_state_key_check.json').write_text(json.dumps(receipt,indent=2))
print(receipt)
