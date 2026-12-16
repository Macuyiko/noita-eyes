"""Track possible labels in each slot across every completion of a partial starting deck."""
import hashlib
import itertools
import json
from pathlib import Path

def inferred(deck, free, words):
    mask = sum(1 << c for c in free)
    start = [mask if c in free else 1 << c for c in deck]
    size = len(deck)
    for word in words:
        slots = start.copy()
        for t, c in enumerate(word):
            bit = 1 << c
            heads = [i for i, labels in enumerate(slots) if labels & bit]
            assert heads
            yield t, heads
            states = [0] * size
            for i in heads:
                j = (i + 1) % size
                partner = slots[j] & ~bit
                if not partner:
                    continue
                for k, labels in enumerate(slots):
                    states[k] |= partner if k == i else bit if k == j else labels & ~bit
            slots = states

def replay(deck, word):
    d = list(deck)
    for c in word:
        i = d.index(c)
        yield i
        j = (i+1) % len(d)
        d[i], d[j] = d[j], d[i]

def oracle():
    deck = list(range(5))
    free = [0,2,4]
    for word in itertools.product(deck, repeat=4):
        possibilities = list(inferred(deck, free, [word]))
        for perm in itertools.permutations(free):
            d = deck.copy()
            d[::2] = perm
            assert all(i in heads for i, (_, heads) in zip(replay(d,word), possibilities))

if __name__ == "__main__":
    oracle()
    folder = Path(__file__).parent
    files = [folder.parent/"data/corpus.json",folder/"naugam_joint_stutter_root.json",folder/"naugam_joint_stutter_freedom.json"]
    corpus, root, freedom = [json.loads(p.read_bytes()) for p in files]
    rows = [word[1:] for word in corpus["full"].values()]
    pairs = list(inferred(root["results"]["deck"],freedom["free"],rows))
    fixed = [(t,heads[0]) for t,heads in pairs if len(heads)==1]
    widths = [len({(i+s*t)%83 for t,i in fixed}) for s in range(83)]
    result = dict(coordinates="Common reset at raw1; time t=raw index minus one. Nine complete bodies. Previously inspected corpus.", cells=len(pairs), forced=len(fixed), widths=widths, bound=min(widths), key_hash=root["results"]["key_hash"], hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files+[Path(__file__)]})
    Path(__file__).with_suffix(".json").write_text(json.dumps(result,indent=2))
    print(result["cells"],result["forced"],min(widths),max(widths))
