from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

from denser import HERE, ROOT, N, K, SHIFT, placements, groups, forward
from denser_propagated import trimmed_choices, base_exact

FIT = (58,61)


@lru_cache(maxsize=256)
def panel_options(row,bits,width):
    choices = []
    for added in range(1<<(len(row)-width)):
        word = bits|(added<<width)
        possible = placements(row,word&((1<<(len(row)-1))-1))
        if possible is not None:
            choices.append((word,possible))
    return choices


def test(rows,bits,gap):
    possible = [panel_options(r,b,n) for r,b,n in zip(rows,bits,FIT)]
    ties = groups(gap)
    counts = Counter()
    counts["schedules"] = 1<<sum(len(r)-n for r,n in zip(rows,FIT))
    key = None
    for (wb,w),(eb,e) in product(*possible):
        counts["card_domains"] += 1
        if any(not (w[d+2*(d>=gap)]&w[30+d+2*(d>=gap)]&e[d]&e[35+d]) for d in range(24)):
            continue
        counts["shared_head_domains"] += 1
        moves = (wb,eb)
        choices = trimmed_choices(rows,moves,ties)
        if choices is None:
            continue
        counts["propagated"] += 1
        recovered = base_exact(rows,moves,ties,choices)
        if recovered:
            counts["physical"] += 1
            if key is None:
                key = dict(bits=moves,key=recovered,
                           key_hash=sha256(bytes(sum(recovered[0],[])+recovered[1])).hexdigest())
    return dict(counts=counts,key=key)


def plant(gap):
    rng = Random(568+gap)
    classes = rng.choices((0,1),k=K)
    word = rng.choices(range(K),k=24)
    a,b = [word[:gap]+rng.choices(range(K),k=2)+word[gap:] for _ in range(2)]
    inputs = [a+rng.choices(range(K),k=4)+b+rng.choices(range(K),k=7),
              word+rng.choices(range(K),k=11)+word+rng.choices(range(K),k=14)]
    resets = [rng.sample(range(N),N) for _ in range(2)]
    rows,moves = [],[]
    for seq,deck in zip(inputs,resets):
        layout = deck.copy()
        row = []
        bits = 0
        for i,head in enumerate(seq):
            row.append(layout[head])
            layout = layout[-SHIFT:]+layout[:-SHIFT]
            if classes[head]:
                bits |= 1<<i
                layout[K:] = reversed(layout[K:])
        rows.append(tuple(row))
        moves.append(bits)
    assert [len(r) for r in rows]==[63,73]
    fit = [bits&((1<<n)-1) for bits,n in zip(moves,FIT)]
    choices = [panel_options(row,word,n) for row,word,n in zip(rows,fit,FIT)]
    assert all(bit in {schedule for schedule,_ in panel} for bit,panel in zip(moves,choices))
    ties = groups(gap)
    filtered = trimmed_choices(rows,moves,ties)
    assert filtered is not None
    key = base_exact(rows,moves,ties,filtered)
    assert key is not None
    print("Plant",gap,[len(c) for c in choices],"known schedule recovered",flush=True)
    return dict(panel_counts=[len(c) for c in choices],plant_key_hash=sha256(
        bytes(sum(resets,[])+classes)).hexdigest())


def survey(rows,seeds,gap):
    counts = Counter()
    key = None
    active = []
    for seed in seeds:
        case = test(rows,seed,gap)
        counts.update(case["counts"])
        if case["key"] is not None:
            active.append(seed)
            if key is None:
                key = case["key"]
    return dict(lengths=list(map(len,rows)),counts=counts,active_seeds=active,key=key)


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    prior = HERE/"dense_propagated_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [tuple(raw["W1"][40:]),tuple(raw["E2"][45:])]
    paths = (source,prior,HERE/"FULL_TAIL_PLAN.md",HERE/"denser_propagated.py",
             HERE/"denser.py",HERE/"sparse.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    results = {}
    for name,case in json.loads(prior.read_bytes())["results"].items():
        gap = int(name)
        control = plant(gap)
        seeds = sorted({tuple(win["bits"]) for win in case["case"]["wins"]})
        complete = survey(tails,seeds,gap)
        print("Complete",gap,complete["counts"],flush=True)
        levels = []
        if complete["key"] is None:
            # A survivor of a longer trace must also survive every prefix.
            for depth in range(1,1+max(len(r)-n for r,n in zip(tails,FIT))):
                rows = [row[:n+depth] for row,n in zip(tails,FIT)]
                level = survey(rows,seeds,gap)
                levels.append(level)
                print("Depth",gap,depth,level["counts"],flush=True)
                if level["key"] is None:
                    break
                seeds = level["active_seeds"]
        best = complete if complete["key"] else next(
            (level for level in reversed(levels) if level["key"]),None)
        if best:
            resets,classes = best["key"]["key"]
            best["key"]["frozen_lengths"] = [forward(row,r,classes)
                                               for row,r in zip(tails,resets)]
        results[gap] = dict(control=control,complete=complete,levels=levels)
        (HERE/"full_tail_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                              indent=2)+"\n")
