"""Find trigger positions common to all paths in each opening graph."""

import json
from pathlib import Path

from run import CORPUS, HERE, OPENINGS, census, sha, bits


def examine(graph,d,n):
    mandatory = [None]*(n+2)
    mandatory[0] = 0
    terminal = n+1
    for a,b,kind,slots in graph["segments"]:
        if not slots>>d&1 or mandatory[a] is None:
            continue
        used = mandatory[a]
        end = terminal if kind == "ordinary" else b
        if kind == "trigger":
            used |= 1<<b
        mandatory[end] = used if mandatory[end] is None else mandatory[end]&used
    finalists = [r for r in mandatory[n:] if r is not None]
    assert finalists
    common = finalists[0]
    for x in finalists:
        common &= x
    return list(bits(common))


def proves(graph,d,n,t):
    reachable = {0}
    active = (1<<d)
    for a,b,kind,slots in graph["segments"]:
        if a not in reachable or not slots&active:
            continue
        if kind == "ordinary" or b == n and b != t:
            return True
        if b != t:
            reachable.add(b)
    return False


def main():
    prior = (HERE/"result.json").read_bytes()
    earlier = json.loads(prior)["target"]
    corpus = json.loads(CORPUS.read_bytes())
    rows = corpus["full"]
    output = {}
    checked = 0
    for k,settings in earlier.items():
        out = {}
        for s,family in settings.items():
            slots = family["landings"]
            if not slots:
                continue
            all_pair = {}
            for a,b,n in OPENINGS:
                cols = [sorted(set(x)) for x in zip(rows[a][1:n+1],rows[b][1:n+1],strict=True)]
                graph = census(cols,int(k),int(s),witnesses=True)
                forced = {}
                for d in slots:
                    asserted = examine(graph,d,n)
                    independent = [t for t in range(1,n+1) if not proves(graph,d,n,t)]
                    assert asserted == independent
                    forced[d] = asserted
                    checked += n
                all_pair[f"{a}-{b}"] = dict(slots=forced,common=sorted(set.intersection(*(set(v) for v in forced.values()))))
            out[s] = all_pair
        output[k] = out
        for pair in ("E1-W1","E4-E5"):
            print(k,pair,[(s,d[pair]["common"]) for s,d in out.items() if d[pair]["common"]],flush=True)
    receipt = dict(status="PASS",prior_sha256=sha(prior),plan_sha256=sha((HERE/"FORCED_PLAN.md").read_bytes()),
                   code_sha256=sha(Path(__file__).read_bytes()),checks=checked,forced=output)
    (HERE/"forced.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
