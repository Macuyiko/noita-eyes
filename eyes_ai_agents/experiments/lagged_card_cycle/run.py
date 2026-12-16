import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/emitted_toggle/transport.json", "experiments/lagged_card_cycle/PLAN.md",
         "experiments/lagged_card_cycle/run.py"]


def rotate(position, cards):
    cards = list(dict.fromkeys(cards))
    for i, card in enumerate(cards):
        position[card], position[cards[0]] = position[cards[0]], position[card]


def read_slots(row, lags, size=83):
    position = list(range(size))
    slots = []
    for t, card in enumerate(row):
        slots.append(position[card])
        if t >= max(lags):
            rotate(position, [card] + [row[t - lag] for lag in lags])
    return slots


def encode(slots, lags, size):
    deck = list(range(size))
    outputs = []
    for t, slot in enumerate(slots):
        outputs.append(deck[slot])
        if t >= max(lags):
            values = list(dict.fromkeys([outputs[t]] + [outputs[t - lag] for lag in lags]))
            places = [deck.index(v) for v in values]
            for i, value in enumerate(values):
                deck[places[i-1]] = value
    return outputs


def disagreement(slots, groups, excluded=()):
    for i, group in enumerate(groups):
        if i in excluded:
            continue
        n, t = group[0]
        for m, u in group[1:]:
            if slots[n][t] != slots[m][u]:
                return [[n,t+1,slots[n][t]],[m,u+1,slots[m][u]]]
    return None


def switch_check(slots, groups, selected, phase):
    witness = disagreement(slots, groups, selected)
    if witness:
        return ["fixed", witness]
    heads = [None, None]
    for i, bit in selected.items():
        for n, t in groups[i]:
            index = phase[n][t] ^ bit
            s = slots[n][t]
            if heads[index] is not None and heads[index] != s:
                return ["switch", n, t+1, s, heads[index]]
            heads[index] = s
    assert None not in heads
    if heads[0] == heads[1]:
        return ["collapsed"]
    for i, g in enumerate(groups):
        if i not in selected and any(slots[n][t] in heads for n,t in g):
            return ["ambiguous", i]
    for n, row in slots.items():
        for t, s in enumerate(row):
            if s in heads and (heads.index(s) ^ phase[n][t]) not in selected.values():
                return ["unreadable", n, t+1]
    return None


def main():
    target = [2,0,2,3,0,3,1,2,1,0]
    for lags in ((1,), (2,1), (1,2)):
        assert read_slots(encode(target, lags, 4), lags, 4) == target
    assert disagreement({"A":[0,1]}, [[("A",0),("A",1)]])
    corpus, policy, switched = [json.loads((ROOT / p).read_bytes()) for p in FILES[:3]]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1027
    all_groups = {p["name"]: p["groups"] for p in policy["policies"]}
    groups = all_groups["full139"]
    group_of = {tuple(c): i for i,g in enumerate(groups) for c in g}
    cases = [{group_of["E4", t-1]: bit for t,bit in zip(c["cover"],c["partition"],strict=True)}
             for c in switched["cases"]]
    phase = {n: [row[:t].count(27)%2 for t in range(len(row))] for n,row in rows.items()}
    budget = [(i,) for i in range(1,max(map(len,rows.values())))]
    budget += [p for a,b in combinations(range(1,17),2) for p in ((a,b),(b,a))]
    results = []
    for lags in budget:
        slots = {n:read_slots(row,lags) for n,row in rows.items()}
        assert all(encode(slots[n],lags,83)==row for n,row in rows.items())
        fixed = {p:disagreement(slots,all_groups[p]) for p in ("full139","P4","P4_data")}
        switches = [switch_check(slots,groups,s,phase) for s in cases]
        results.append(dict(lags=lags,fixed=fixed,switches=switches))
    print(len(results), sum(v is None for r in results for v in r["fixed"].values()),
          sum(v is None for r in results for v in r["switches"]))
    hashes = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__ == "__main__":
    main()
