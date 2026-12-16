import json
import time

from run import CORPUS,HERE,POLICIES,read,sha,stabilizer,window_maps


def longer(rows,ops):
    cases = {size:{} for size in range(9,33)}
    for panel,row in rows.items():
        for end in range(12,len(row)+1):
            for size in range(9,min(32,end-3)+1):
                start = end-size
                suffix = tuple(row[start:end])
                anchors = tuple(sorted(set(suffix)))
                cases[size].setdefault(anchors,(panel,start,end,suffix))
    cache = {}
    checked = []
    deadline = time.monotonic()+30
    for size, sites in cases.items():
        best = dict(length=size,bound=1,first=None)
        count = capped = 0
        for anchors,(p,s,e,suffix) in sites.items():
            if time.monotonic()>=deadline:
                break
            if anchors not in cache:
                cache[anchors] = stabilizer(anchors,ops,83)
            witness = cache[anchors]
            count += 1
            capped += witness["capped"]
            if witness["size"]>best["bound"]:
                best.update(first=witness,bound=witness["size"],anchors=anchors,
                            site=(p,s,e),suffix=suffix)
        if best["first"]:
            pins = tuple(sorted((*best["anchors"],best["first"]["probe"])))
            extra = stabilizer(pins,ops,83)
            best.update(second=extra,bound=best["bound"]*extra["size"])
        best.update(checked=count,total=len(sites),capped=capped)
        checked.append(best)
    return checked


def direct(rows,windows,trim):
    all_results = []
    for p,s,q,t,n in windows:
        for off in range(trim+1,n):
            if rows[p][s+off]!=rows[q][t+off] or rows[p][s+off-1]==rows[q][t+off-1]:
                continue
            end = off+1
            while end<n and rows[p][s+end]==rows[q][t+end]:
                end += 1
            all_results.append(dict(left=(p,s+off,s+end),right=(q,t+off,t+end),
                divergence=(rows[p][s+off-1],rows[q][t+off-1]),
                tied_ranges=((p,s+off-1,s+end),(q,t+off-1,t+end)),
                suffix=rows[p][s+off:s+end],length=end-off))
    return sorted(all_results,key=lambda record:-record["length"])


def controls():
    left,right = (0,2,1,3),(3,2,1,0)
    heads = (0,1,3)
    shuffles = ((0,2,1,3),(1,0,2,3),(1,2,3,0))
    deck_rows = []
    for d in (left,right):
        observed = []
        for selector in (2,*([0]*13)):
            observed.append(d[heads[selector]])
            d = tuple(d[i] for i in shuffles[selector])
        deck_rows.append((observed,d))
    assert deck_rows[0][0][0]!=deck_rows[1][0][0]
    assert deck_rows[0][0][1:]==deck_rows[1][0][1:] and deck_rows[0][1]!=deck_rows[1][1]
    n = 83
    candidates = (1,2,4)
    assert all(len({(s+u)%n for u in candidates})==len(candidates) for s in range(n))
    reverse = [(0,2),(1,1)]
    out = []
    for s,u in reverse:
        observed = [(s+2*u)%n]
        state = (s+u)%n
        for _ in range(13):
            observed.append((state+2)%n)
            state = (state+1)%n
        out.append((observed,state))
    assert out[0][0][0]!=out[1][0][0] and out[0][0][1:]==out[1][0][1:] and out[0][1]==out[1][1]
    return dict(positive=deck_rows,untied_reverse=out)


def main():
    rows = read(CORPUS)["full"]
    checks = controls()
    records = []
    for policy,windows in POLICIES.items():
        for trim in (0,1):
            ops = window_maps(rows,windows,trim)
            result = longer(rows,ops)
            literal = direct(rows,windows,trim)
            print(policy,trim,[c["length"] for c in result if c["bound"]>1],
                  literal[0] if literal else None,flush=True)
            records.append(dict(policy=policy,trim=trim,lengths=result,literal=literal))
    files = (CORPUS,HERE/"result.json",HERE/"DIRECT_PLAN.md",HERE/"long.py")
    with (HERE/"long.json").open("x",encoding="utf-8") as out:
        json.dump(dict(cases=records,controls=checks,hashes={p.name:sha(p) for p in files}),
                  out,separators=(",",":"))


if __name__=="__main__":
    main()
