import hashlib
import itertools
import random
import codec

WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def normalized_chart(chart,initial):
    return [chart[3*c+(o+f)%3] for c,o in initial for f in range(3)]+chart[-2:]


def canonical_names(chart,inputs):
    n = (len(chart)-2)//3
    order = [0]+sorted(range(1,n),key=lambda c:min(chart[3*c:3*c+3]))
    rename = {old:new for new,old in enumerate(order)}
    normal = [x for c in order for x in chart[3*c:3*c+3]]
    swap_aux = chart[-2] > chart[-1]
    new_chart = normal+sorted(chart[-2:])
    words = {}
    for name,word in inputs.items():
        words[name] = [3*(rename[1+s//3]-1)+s%3 if s < 3*(n-1)
                       else 3*(n-1)+((s-3*(n-1))^int(swap_aux)) for s in word]
    return new_chart,words


def gauge_calibration():
    digest = hashlib.sha256(); states = paths = steps = 0
    rng = random.Random(715)
    for n in (2,3,4):
        chart = rng.sample(range(3*n+2),3*n+2)
        words = [list(range(3*(n-1)+2)),list(reversed(range(3*(n-1)+2))),
                 [rng.randrange(3*(n-1)+2) for _ in range(8)]]
        for cards in itertools.permutations(range(n)):
            for phases in itertools.product(range(3),repeat=n):
                initial = list(zip(cards,phases)); normalized = normalized_chart(chart,initial)
                inverse_card = {c:p for p,c in enumerate(cards)}
                initial_phase = {c:o for c,o in initial}
                for word in words:
                    old,old_state = codec.encrypt(word,initial)
                    new,new_state = codec.encrypt(word,[(c,0) for c in range(n)])
                    assert [chart[x] for x in old] == [normalized[x] for x in new]
                    transformed = [(inverse_card[c],(o-initial_phase[c])%3) for c,o in old_state]
                    assert transformed == new_state
                    record = [n,*cards,*phases,*word]+[chart[x] for x in old]+[v for pair in transformed for v in pair]
                    digest.update(bytes(record)); paths += 1; steps += len(word)
                states += 1
    return {'states':states,'paths':paths,'steps':steps,'receipt_sha256':digest.hexdigest()}


def plant(seed,corpus):
    rng = random.Random(seed)
    parent = {(name,p):(name,p) for name,row in corpus.items() for p in range(len(row))}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            x,y = root((a,s+k)),root((b,t+k))
            if x != y:
                parent[max(x,y)] = min(x,y)
    values = {r:rng.randrange(80) for r in sorted({root(x) for x in parent})}
    inputs = {name:[values[root((name,p))] for p in range(len(row))] for name,row in corpus.items()}
    headers = rng.sample(range(1,27),9)
    opening = rng.sample(sorted(set(range(1,27))-set(headers)),2)
    common = [3*(p-1)+rng.randrange(3) for p in opening]
    for (name,word),position in zip(inputs.items(),headers,strict=True):
        word[0] = 3*(position-1)+rng.randrange(3)
        word[1:3] = common
    initial = [(c,0) for c in range(27)]
    normalized = {name:codec.encrypt(word,initial)[0] for name,word in inputs.items()}
    assert len({tuple(row[1:3]) for row in normalized.values()}) == 1
    special = [(normalized[name][0],corpus[name][0]) for name in corpus]
    special += list(zip(next(iter(normalized.values()))[1:3],[66,5]))
    assert len({x for x,y in special}) == len({y for x,y in special}) == 11
    chart = [-1]*83
    for x,y in special:
        chart[x] = y
    remaining = rng.sample(sorted(set(range(83))-{y for x,y in special}),72)
    for x,y in zip([x for x in range(83) if chart[x] < 0],remaining,strict=True):
        chart[x] = y
    panels = {name:[chart[x] for x in row] for name,row in normalized.items()}
    chart,inputs = canonical_names(chart,inputs)
    assert all([chart[x] for x in codec.encrypt(inputs[name],initial)[0]] == row for name,row in panels.items())
    assert all(row[0] == corpus[name][0] and row[1:3] == [66,5] for name,row in panels.items())
    assert all(inputs[a][s:e] == inputs[b][t:t+e-s] for a,s,e,b,t in WINDOWS)
    return {'seed':seed,'chart':chart,'inputs':inputs,'panels':panels,
            'initial':initial,'profile_conditioning':'nine_firstsymbols_and_common66/5_by_global_chart_relabel'}
