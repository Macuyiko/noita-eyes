import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'three_slot_common_opening'
LAYER = HERE.parent / 'three_slot_layer_domains'
CORPUS = HERE.parents[1] / 'data/corpus.json'
NAMES = ('E1','W1','E2')
sys.path.insert(0,str(PRIOR))
from audit import encode, read, transports


def sha(body):
    return hashlib.sha256(body).hexdigest()


def extend(rows, chart, given, preferred_root, limit=160_000, seconds=12):
    n = 1 + 2 * len(chart)
    head_slots = tuple(range(1,n,2))
    cycles = [(h,h+1,z) for h,z in zip(head_slots,chart)]
    origin = [list(range(n)) for _ in rows]
    position = [list(range(n)) for _ in rows]
    root_cards = [-1]*n
    card_origins = [-1]*n
    words = [[] for _ in rows]
    nodes = 0
    begin = time.perf_counter()
    answer = None

    def move(panel, actor, reverse=False):
        h,t,z = cycles[actor]
        if reverse:
            t,z = z,t
        slots,inv = origin[panel],position[panel]
        slots[h],slots[t],slots[z] = slots[z],slots[h],slots[t]
        inv[slots[h]],inv[slots[t]],inv[slots[z]] = h,t,z

    def bind(card, token):
        if card_origins[card] == token:
            return True
        if card_origins[card] >= 0 or root_cards[token] >= 0:
            return False
        root_cards[token],card_origins[card] = card,token
        return True

    def finish():
        deck = root_cards.copy()
        leftover = [c for c in preferred_root if card_origins[c] < 0]
        for token,c in enumerate(preferred_root):
            if deck[token] < 0 and card_origins[c] < 0:
                deck[token] = c
                leftover.remove(c)
        extras = iter(leftover)
        return [next(extras) if c < 0 else c for c in deck]

    def search():
        nonlocal nodes,answer
        if nodes == limit or (nodes % 512 == 0 and time.perf_counter()-begin > seconds):
            return 'UNKNOWN'
        nodes += 1
        choices = None
        for panel,(row,word) in enumerate(zip(rows,words)):
            t = len(word)
            if t == len(row):
                continue
            card = row[t]
            token = card_origins[card]
            if token >= 0:
                h = position[panel][token]
                if h % 2 == 0:
                    return 'EXHAUSTED'
                options = [(h,token)]
            else:
                slots = origin[panel]
                options = [(h,slots[h]) for h in head_slots if root_cards[slots[h]] < 0]
                if not options:
                    return 'EXHAUSTED'
            key = (len(options),t,panel)
            if choices is None or key < choices[0]:
                choices = (key,card,options)
        if choices is None:
            answer = dict(deck=finish(),words=[word.copy() for word in words])
            return 'FIT'
        (size,t,panel),card,options = choices
        new = card_origins[card] < 0
        if new and size > 1:
            options.sort(key=lambda entry: preferred_root[entry[1]] != card)
        for h,token in options:
            if new:
                assert bind(card,token)
            actor = (h-1)//2
            words[panel].append(actor)
            move(panel,actor)
            status = search()
            move(panel,actor,reverse=True)
            words[panel].pop()
            if new:
                root_cards[token] = card_origins[card] = -1
            if status != 'EXHAUSTED':
                return status
        return 'EXHAUSTED'

    for panel,(row,word) in enumerate(zip(rows,given)):
        assert len(word) <= len(row)
        for card,actor in zip(row,word):
            h = 2*actor+1
            if not bind(card,origin[panel][h]):
                return dict(status='PREFIX_CONFLICT',nodes=0)
            move(panel,actor)
        words[panel].extend(word)
    anchored = sum(c >= 0 for c in root_cards)
    status = search()
    result = dict(status=status,nodes=nodes,seconds=time.perf_counter()-begin,anchored=anchored)
    if answer:
        result.update(answer)
    return result


def tiny():
    rng = random.Random(1203001)
    checks = []
    for chart in ([0,1],[0,0]):
        moves = transports(chart)
        n = len(moves[0])
        roots = list(itertools.permutations(range(n)))
        for i in range(18):
            true = rng.choice(roots)
            common = rng.choices(range(2),k=1)
            words = [common+[actor]+rng.choices(range(2),k=4) for actor in range(2)]
            rows = [encode(word,true,moves) for word in words]
            given = [word[:(i%3)] for word in words]
            if i%2:
                rows[1][2+i%4] = rng.randrange(n)
            compatible = []
            for root in roots:
                decoded = [read(row,root,moves)[0] for row in rows]
                if all(len(got)==len(row) and got[:len(want)]==want for got,row,want in zip(decoded,rows,given)):
                    compatible.append(root)
            got = extend(rows,chart,given,true,limit=10000,seconds=2)
            assert (got['status']=='FIT') == bool(compatible)
            assert got['status']!='UNKNOWN'
            if compatible:
                assert tuple(got['deck']) in compatible
            checks.append(len(compatible))
    assert min(checks)==0 and max(checks)>0
    return checks


def run():
    raw = CORPUS.read_bytes()
    full = json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    original = (PRIOR/'result.json').read_bytes()
    prior = json.loads(original)
    fit_receipt = (LAYER/'result.json').read_bytes()
    fits = json.loads(fit_receipt)
    assert prior['corpus_sha256']==fits['corpus_sha256']==sha(raw)
    assert fits['inputs']['result.json']==sha(original)
    chart = prior['chart']
    moves = transports(chart)
    target = [full[name][1:] for name in NAMES]
    known = prior['plant']
    control = [encode(word,known['deck'],moves) for word in known['heads']]
    result = dict(corpus_sha256=sha(raw),prior_sha256=sha(original),fits_sha256=sha(fit_receipt),
                  chart_sha256=sha(bytes(chart)),code_sha256=sha(Path(__file__).read_bytes()),
                  tiny_valid_decks=tiny(),cases=[])
    dest = HERE/'result.json'

    def save():
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)

    planted = extend(control,chart,known['heads'],known['deck'])
    assert planted['status']=='FIT'
    assert [encode(word,planted['deck'],moves) for word in planted['words']]==control
    result['known_full_control'] = planted
    for name,data in (('plant',control),('eyes',target)):
        seed = next(c for c in fits['exact'] if c['kind']==name and c['depth']==48)
        best = min(len(read(row,seed['deck'],moves)[0]) for row in data)
        for cut in (48,44,40,36,32,28,24):
            for depth in (49,52,56,64,80,None):
                if depth is not None and depth <= best:
                    continue
                if depth is None and best == min(map(len,data)):
                    break
                sample = [row[:depth] for row in data]
                case = extend(sample,chart,[w[:cut] for w in seed['heads']],seed['deck'])
                case.update(kind=name,cut=cut,depth=depth,sample_sha256=sha(json.dumps(sample).encode()))
                if case['status']=='FIT':
                    assert [encode(word,case['deck'],moves) for word in case['words']]==sample
                    lengths = [len(read(row,case['deck'],moves)[0]) for row in data]
                    case['deck_sha256']=sha(bytes(case['deck']))
                    case['first_unreadable_raw']=[n+1 if n<len(row) else None for n,row in zip(lengths,data)]
                    best = max(best,min(lengths))
                result['cases'].append(case)
                save()
                print(name,cut,depth,case['status'],case['nodes'],case.get('first_unreadable_raw'),flush=True)
                if case['status']!='FIT':
                    break
            if best==min(map(len,data)):
                break


if __name__=='__main__':
    run()
