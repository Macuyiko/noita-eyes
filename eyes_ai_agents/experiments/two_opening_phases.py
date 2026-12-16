"""Two arbitrary start phases, held constant within each raw[3] opening group."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random

from anchor_prediction_symmetry import ROOT, WINDOWS

N = 83
MASK = (1 << N) - 1


def anchor_edges(data):
    rows = []
    for tag in ('H3','H5'):
        left,i,right,j,n = WINDOWS[tag]
        pairs = Counter(zip(data[left][i:i+n],data[right][j:j+n]))
        for (x,y), count in pairs.items():
            if count > 1:
                rows.append((x,y,j-i,left,right))
    return rows


def component_positions(rows,phases):
    graph = defaultdict(list)
    for x,y,d,left,right in rows:
        step = d+phases[right]-phases[left]
        graph[x].append((y,step))
        graph[y].append((x,-step))
    components = []
    seen = set()
    for root in range(N):
        if root in seen:
            continue
        q = {root:0}
        queue = [root]
        for x in queue:
            for y,d in graph[x]:
                slot = (q[x]+d)%N
                if y not in q:
                    q[y] = slot
                    queue.append(y)
                if q[y]!=slot:
                    return None
        if len(set(q.values()))!=len(q):
            return None
        components.append(q)
        seen.update(q)
    return components


def supports(data,components,groups):
    result = []
    for q in components:
        masks = []
        for g in (0,1):
            slots = {(q[c]-t)%N for name,row in data.items() if groups[name]==g
                     for t,c in enumerate(row) if t and c in q}
            masks.append(sum(1<<p for p in slots))
        result.append(masks)
    return result


def rotate(bits,s):
    s %= N
    return ((bits<<s)|(bits>>(N-s))) & MASK


def fits(masks, k, budget=200000):
    ordered = sorted(masks,key=int.bit_count,reverse=True)
    if ordered[0].bit_count()>k:
        return False
    if all((ordered[0]|rotate(ordered[1],s)).bit_count()>k for s in range(N)):
        return False
    shifts = [[rotate(m,s) for s in range(N)] for m in ordered[1:]]
    visits = 0
    def search(i,u):
        nonlocal visits
        if u.bit_count()>k:
            return False
        visits += 1
        if visits>budget:
            raise TimeoutError
        return i==len(shifts) or any(search(i+1,u|v) for v in shifts[i])
    try:
        return search(0,ordered[0])
    except TimeoutError:
        return 'UNKNOWN'


def all_binary(data,k,rows,assignments=None,budget=200000,distances=None):
    names = list(data)
    panel_masks = {}
    for p,row in data.items():
        masks = [0]*N
        for t,c in enumerate(row):
            if t:
                masks[c] |= 1<<((-t)%N)
        panel_masks[p] = masks
    counts = Counter()
    possible = []
    for bits in (range(1<<(len(names)-1)) if assignments is None else assignments):
        groups = {p:(bits<<1>>i)&1 for i,p in enumerate(names)}
        bundle = [[0]*N for _ in range(2)]
        for p,masks in panel_masks.items():
            for x,m in enumerate(masks):
                bundle[groups[p]][x] |= m
        for d in (distances if distances is not None else (range(1,N) if bits else [0])):
            phases = {p:g*d for p,g in groups.items()}
            pieces = component_positions(rows,phases)
            if pieces is None:
                counts['contradictory anchors'] += 1
                continue
            masks = []
            for q in pieces:
                part = 0
                for x,pos in q.items():
                    part |= rotate(bundle[0][x],pos) | rotate(bundle[1][x],pos-d)
                masks.append(part)
            result = fits(masks,k,budget)
            counts[str(result)] += 1
            if result is not False:
                possible.append((bits,d,result))
    return dict(counts=counts,possible=possible)


def binary_batch(args):
    data,start = args
    return all_binary(data,60,anchor_edges(data),range(start,start+8),10000)


def run():
    raw = (ROOT/'data/corpus.json').read_bytes()
    data = json.loads(raw)['full']
    groups = {name:int(row[3]==49) for name,row in data.items()}
    assert {row[3] for row in data.values()}=={48,49}
    for tag in ('H3','H5'):
        a,_,b,_,_ = WINDOWS[tag]
        assert groups[a]==groups[b]
    zero = dict.fromkeys(data,0)
    comps = component_positions(anchor_edges(data),zero)
    supports_by_group = supports(data,comps,groups)
    # Plant on the same nine lengths with the same phase split. Equal inputs
    # in the two registered windows give true partial maps even on every repeat.
    rng = random.Random(1832)
    deck = rng.sample(range(N),N)
    plain = {p:[rng.randrange(7) for _ in row] for p,row in data.items()}
    for tag in ('H3','H5'):
        a,i,b,j,n = WINDOWS[tag]
        plain[b][j:j+n] = plain[a][i:i+n]
    plant = {p:[deck[(h+t+17*groups[p])%N] for t,h in enumerate(row)]
             for p,row in plain.items()}
    pieces = component_positions(anchor_edges(plant),zero)
    # Directly translate each component by the planted root position.
    union = 0
    for q,(m0,m1) in zip(pieces,supports(plant,pieces,groups)):
        root = next(iter(q))
        union |= rotate(m0|rotate(m1,-17),deck.index(root))
    assert union.bit_count()==7
    assert fits([m0|rotate(m1,-17) for m0,m1 in supports(plant,pieces,groups)],7) is True
    # A crossing-phase plant tests the sign of the correction on BOTH anchors.
    split = 5  # W1 and W2 on phase 17; also separate E4 / W4 below
    split |= 1<<6
    arbitrary = {p:(split<<1>>i)&1 for i,p in enumerate(data)}
    cross = {p:[deck[(h+t+17*arbitrary[p])%N] for t,h in enumerate(row)]
             for p,row in plain.items()}
    assert (split,17,True) in all_binary(cross,7,anchor_edges(cross),[split])['possible']
    verdicts = {d:fits([a|rotate(b,-d) for a,b in supports_by_group],60) for d in range(N)}
    combined = Counter()
    possible = []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for batch in pool.map(binary_batch,[(data,i) for i in range(0,256,8)]):
            combined.update(batch['counts'])
            possible.extend(batch['possible'])
    first_pass = list(possible)
    possible = []
    for bits,delta,status in first_pass:
        if status=='UNKNOWN':
            retry = all_binary(data,60,anchor_edges(data),[bits],2000000,[delta])
            combined['UNKNOWN'] -= 1
            combined.update(retry['counts'])
            possible.extend(retry['possible'])
        else:
            possible.append((bits,delta,status))
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, header-inclusive, half-open', groups=groups,
                planted_deck_sha256=sha256(bytes(deck)).hexdigest(), relaxed_verdicts=verdicts,
                any_binary_37=all_binary(data,37,anchor_edges(data)),
                any_binary_60=dict(counts=combined,possible=possible,first_pass=first_pass))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
