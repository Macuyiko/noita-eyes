from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from string import ascii_lowercase, digits
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WIDTH = 40
K = 39
SHIFT = 39


def decode(rows,key):
    reset,classes = key
    plain = {}
    for name,row in rows.items():
        deck = reset.copy()
        pos = {eye:slot for slot,eye in enumerate(reset)}
        heads = []
        for eye in row:
            head = deck.index(eye)
            assert head==pos[eye]<K
            heads.append(head)
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if classes[head]:
                deck[K:] = reversed(deck[K:])
            for label,slot in pos.items():
                cut = (slot+SHIFT)%83
                pos[label] = 82+K-cut if classes[head] and cut>=K else cut
            assert all(deck[slot]==label for label,slot in pos.items())
        plain[name] = heads
    return plain


def prefix_tree(rows):
    prefixes = {tuple(row[:i]) for row in rows.values() for i in range(1,len(row)+1)}
    children = defaultdict(list)
    for prefix in sorted(prefixes,key=lambda x:(len(x),x)):
        children[prefix[:-1]].append(prefix)
    return prefixes,children


def measure(labels,ordinary):
    frequencies = Counter(labels.values())
    return dict(distinct=len(frequencies),
        outside=sum(sorted(frequencies.values(),reverse=True)[ordinary:]),
        doubles=sum(len(p)>1 and c==labels[p[:-1]] for p,c in labels.items()))


def reference(path,language):
    text = path.read_text(encoding="utf-8-sig")
    start = re.search(r"^\*\*\* START OF .*\*\*\*\s*$",text,re.M)
    end = re.search(r"^\*\*\* END OF .*\*\*\*\s*$",text,re.M)
    alphabet = ascii_lowercase+("äöå" if language=="fi" else "")+digits+" .,:;!?'-"
    text = unicodedata.normalize("NFC",text[start.end():end.start()]).lower()
    text = re.sub(" +"," ","".join(c if c in alphabet else " " for c in text)).strip()
    reserve = text[7*len(text)//10:]
    index = defaultdict(list)
    for i in range(len(reserve)-WIDTH):
        for n in range(min(i,3)+1):
            index[reserve[i-n:i]].append(i)
    return reserve,index,sha256(text.encode()).hexdigest()


def control(prefixes,children,text,index,rng):
    points = {():None}
    contexts = {():""}
    labels = {}
    fallbacks = Counter()
    for parent,branches in children.items():
        used = set()
        for child in branches:
            if len(branches)==1 and points[parent] is not None:
                i = points[parent]+1
            else:
                context = contexts[parent]
                for n in range(len(context),-1,-1):
                    positions = index[context[-n:] if n else ""]
                    available = [i for i in positions if text[i] not in used]
                    if available:
                        i = rng.choice(available)
                        fallbacks[len(context)-n] += 1
                        break
                else:
                    raise AssertionError("insufficient sibling labels")
            points[child] = i
            labels[child] = text[i]
            used.add(text[i])
            contexts[child] = (contexts[parent]+text[i])[-3:]
        assert len(used)==len(branches)
    assert labels.keys()==prefixes
    return labels,fallbacks


source = ROOT/"data/corpus.json"
fitted = ROOT/"experiments/cut_reserve_boolean/deep_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = {n:r[1:41] for n,r in raw.items()}
case = json.loads(fitted.read_bytes())["result"]
key = case["key"]
assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
decoded = decode(rows,key)
prefixes,children = prefix_tree(rows)
labels = {}
for name,row in rows.items():
    for i,head in enumerate(decoded[name],1):
        assert labels.setdefault(tuple(row[:i]),head)==head
assert labels.keys()==prefixes
paths = [source,fitted,HERE/"PLAN.md",Path(__file__)]
results = {}
for language,ordinary in (("en",27),("fi",30)):
    ref = ROOT/f"experiments/homophonic_language/resources/{language}.txt"
    paths.append(ref)
    text,index,normalized = reference(ref,language)
    rng = Random(562+(language=="fi"))
    observed = measure(labels,ordinary)
    remap = rng.sample(range(K),K)
    assert observed==measure({p:remap[h] for p,h in labels.items()},ordinary)
    samples = []
    total_fallback = Counter()
    for _ in range(256):
        sample,fallback = control(prefixes,children,text,index,rng)
        samples.append(measure(sample,ordinary))
        total_fallback.update(fallback)
    extremes = {name:sum(s[name]>=n for s in samples) for name,n in observed.items()}
    results[language] = dict(observed=observed,controls=samples,at_least=extremes,
        context_shortening=total_fallback,normalized_sha256=normalized)
    print(language,len(prefixes),observed,extremes,flush=True)
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"result.json").write_text(json.dumps(dict(results=results,decoded=decoded,
    edges=len(prefixes),key_hash=case["key_hash"],hashes=hashes),indent=2)+"\n")
