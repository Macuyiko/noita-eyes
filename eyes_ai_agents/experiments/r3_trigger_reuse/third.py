"""Continue the ordinary clocks up to the third global trigger."""

import json
from pathlib import Path

from run import CORPUS, EARLIER, HERE, ROOT, digest, matching, moved, slot_support


def build_frames(rows, n, k, s, first, second):
    t,c = first
    u,a,b = second
    full = (1 << n)-1
    outside = full ^ ((1 << k)-1)
    domains = {(): {}}
    entrants = {}
    cohorts = {}
    for row in rows:
        history = ()
        for i in range(1,min(u+1,len(row))):
            card = row[i]
            flag = i == t and card == c or i == u and card == (b if history else a)
            shift = s*(i-(history[-1]+1 if history else 1))
            legal = moved(1 if flag else (1 << k)-2,shift,n)
            local = domains[history]
            local[card] = local.get(card,full) & legal
            if flag:
                history = (*history,i)
                entrants[history] = card
                domains.setdefault(history,{card:outside})
        cohorts.setdefault(history,[]).append(row)
    return domains, cohorts, entrants


def horizon(rows,n,k,s,first,second):
    domains, cohorts, entrants = build_frames(rows,n,k,s,first,second)
    full = (1 << n)-1
    outside = full ^ ((1 << k)-1)
    options = []
    landing = outside
    for hist,card in entrants.items():
        landing &= slot_support(domains[hist],card,n)
    end = max(map(len,rows))
    for t in range(second[0]+1,end):
        regular, chosen = {}, {}
        next_domains = {}
        for hist, roster in cohorts.items():
            cards = {row[t] for row in roster if t < len(row)}
            shifted = moved((1 << k)-2,s*(t-(hist[-1]+1 if hist else 1)),n)
            zero = moved(1,s*(t-(hist[-1]+1 if hist else 1)),n)
            base = domains[hist]
            kinds = {}
            for h in (None,*sorted(cards)):
                candidate = base | {c: base.get(c,full) & (zero if c == h else shifted) for c in cards}
                if h is None:
                    next_domains[hist] = candidate
                if any(not x for x in candidate.values()):
                    continue
                if hist:
                    region = candidate[entrants[hist]] & landing
                    if not region:
                        continue
                    support = slot_support(candidate | {entrants[hist]:region},entrants[hist],n)
                else:
                    support = landing if matching(candidate,n) is not None else 0
                kinds[h] = support
            regular[hist] = kinds.pop(None,0)
            chosen[hist] = 0
            for mask in kinds.values():
                chosen[hist] |= mask
        new_landing, at_least_one, every = landing,0,landing
        for hist in cohorts:
            new_landing &= regular[hist]
            at_least_one |= chosen[hist]
            every &= chosen[hist] | regular[hist]
        third = every & at_least_one
        if third:
            options.append([t,third])
        if not new_landing:
            break
        domains, landing = next_domains, new_landing
    else:
        t = end
    return t, options


def project(rows,n,k,s,branches):
    values = []
    for r in branches:
        first = r["t"], r["label"]
        for second in r["second_events"]:
            stop, options = horizon(rows,n,k,s,first,second)
            values.append([*first,*second,stop,options])
    return values


def main():
    raw = json.loads(CORPUS.read_bytes())
    old = json.loads(EARLIER.read_bytes())
    source = HERE / "result.json"
    previous = json.loads(source.read_bytes())
    rows = [raw["full"][p] for p in raw["names"]]
    assert sum(map(len,rows)) == 1036
    result = {}
    for k,settings in old["target"].items():
        result[k] = {}
        for s,branches in settings.items():
            found = project(rows,83,int(k),int(s),branches)
            for r, before in zip(found,previous["target"][k][s],strict=True):
                assert r[:5] == before[:5]
                next_column = r[2]+1
                feasible = r[-2] > next_column or bool(r[-1] and r[-1][0][0] == next_column)
                assert feasible == (before[-2] != "landing_or_frame")
            result[k][s] = found
        flat = [v for values in result[k].values() for v in values]
        print(k,len(flat),sum(bool(r[-1]) for r in flat),max(r[-2] for r in flat),
              max(t for r in flat for t,d in r[-1]),flush=True)
    controls = {name:[project(f["rows"],f["n"],f["k"],f["s"],f["records"]) for f in old[name]]
                for name in ("tiny","plants")}
    paths = (CORPUS, EARLIER, source, Path(__file__), HERE/"THIRD_PLAN.md", HERE/"run.py")
    payload = dict(target=result,controls=controls,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"third.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
