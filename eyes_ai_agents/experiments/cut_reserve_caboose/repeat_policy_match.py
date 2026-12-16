from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
parent = here/"repeat_policy_result.json"
raw = json.loads(source.read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
offsets = (0,1,2,4,5,7,8,10,12,17)


def matching(domains):
    owner = {}

    def assign(eye,seen):
        for slot in sorted(domains[eye]-seen):
            seen.add(slot)
            if slot not in owner or assign(owner[slot],seen):
                owner[slot] = eye
                return True
        return False

    return all(assign(eye,set()) for eye in sorted(domains,key=lambda e:len(domains[e])))


def classify(words):
    domains = {}
    visits = defaultdict(list)
    frames = {}
    for p,(row,word) in enumerate(zip(rows,words)):
        deck = list(range(83))
        for t,eye in enumerate(row):
            frame = {i:head for head,i in enumerate(deck[:39])}
            frames[p,t] = frame
            domains[eye] = domains.get(eye,set(frame))&frame.keys()
            bit = (word>>t)&1
            visits[eye].append((frame,bit))
            for _ in range(39):
                deck.insert(0,deck.pop())
            if bit:
                deck[39:] = deck[39:][::-1]
    if not matching(domains):
        return "raw_matching"
    for eye,slots in domains.items():
        for slot in slots.copy():
            needs = {}
            for frame,bit in visits[eye]:
                head = frame[slot]
                if needs.setdefault(head,bit)!=bit:
                    slots.remove(slot)
                    break
        if not slots:
            return "single_card_class"
    groups = []
    for d in offsets:
        j = d+2*(d>=11)
        cells = ((0,15+j),(0,45+j),(1,20+d),(1,55+d))
        groups.append([(rows[p][t],frames[p,t]) for p,t in cells])
    while True:
        reduced = False
        for group in groups:
            heads = set.intersection(*[{frame[slot] for slot in domains[eye]}
                                       for eye,frame in group])
            if not heads:
                return "tied_head"
            for eye,frame in group:
                allowed = {slot for slot in domains[eye] if frame[slot] in heads}
                if not allowed:
                    return "tied_head"
                if allowed!=domains[eye]:
                    reduced = True
                    domains[eye] = allowed
        if not reduced:
            break
    return "survives" if matching(domains) else "tied_matching"


result = json.loads(parent.read_bytes())
cases = next(iter(result["exact"].values()))["trials"]
assert len(cases)==256
counts = Counter(classify(item["words"]) for item in cases)
print(dict(counts))
paths = (source,parent,Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"repeat_policy_match_result.json").write_text(json.dumps(dict(counts=counts,hashes=hashes),
                                                                 indent=2)+"\n")
