"""Independent assignment scores and literal forward deck replay."""

import json
import random
from itertools import permutations
from pathlib import Path

import numpy as np

from launch import HERE, ROOT, TRANSPORT, digest
from native import evaluate
from repair import scan_cycles, scan_swaps


def matrix(rows,tapes,gamma,k,s):
    n = len(gamma)
    inverse = [gamma.index(i) for i in range(n)]
    cost = [[0]*n for _ in range(n)]
    for row,tape in zip(rows,tapes,strict=True):
        clock = list(range(n))
        for c,head in zip(row[1:],tape,strict=True):
            read = {clock[0]} if head==0 else set(clock[1:k])
            weight = 1 if head else 4
            for p in set(range(n))-read:
                cost[c][p] += weight
            clock = clock[s:]+clock[:s] if head else [clock[j] for j in inverse]
    return cost


def lower(cost,allowed):
    choices = []
    total = 0
    for i,row in enumerate(cost):
        domain = [p for p,v in enumerate(row) if allowed[i][p]]
        floor = min(row[p] for p in domain)
        choices.append([p for p in domain if row[p]==floor])
        total += floor
    used = {}
    for c in range(len(cost)):
        seen = set()

        def assign(label):
            for p in choices[label]:
                if p in seen:
                    continue
                seen.add(p)
                if p not in used or assign(used[p]):
                    used[p] = label
                    return True
            return False

        assign(c)
    return total+len(cost)-len(used)


def optimum(cost,allowed):
    """Hungarian primal-dual algorithm, with a cost for each forbidden edge."""
    n = len(cost)
    ceiling = 1+sum(max(r) for r in cost)
    c = [[v if admitted else ceiling for v,admitted in zip(row,domain,strict=True)]
         for row,domain in zip(cost,allowed,strict=True)]
    left,right,matches = ([0]*(n+1) for _ in range(3))
    for i in range(1,n+1):
        matches[0] = i
        way = [0]*(n+1)
        distance = [4*ceiling]*(n+1)
        used = [False]*(n+1)
        pos = 0
        while True:
            used[pos] = True
            r = matches[pos]
            best = 4*ceiling
            choice = 0
            for j in range(1,n+1):
                if not used[j]:
                    value = c[r-1][j-1]-left[r]-right[j]
                    if value<distance[j]:
                        distance[j] = value
                        way[j] = pos
                    if distance[j]<best:
                        best,choice = distance[j],j
            for j in range(n+1):
                if used[j]:
                    left[matches[j]] += best
                    right[j] -= best
                else:
                    distance[j] -= best
            pos = choice
            if not matches[pos]:
                break
        while pos:
            prev = way[pos]
            matches[pos] = matches[prev]
            pos = prev
    val = sum(c[r-1][j-1] for j,r in enumerate(matches[1:],1))
    assert val == -right[0]
    assert all(left[i]+right[j]<=c[i-1][j-1] for i in range(1,n+1) for j in range(1,n+1))
    assert val<ceiling
    return val


def literal(rows,root,gamma,k,s):
    out = []
    before = [gamma.index(i) for i in range(len(root))]
    for row in rows:
        labels = root.copy()
        heads = []
        for c in row[1:]:
            h = labels.index(c)
            if not 0<=h<k:
                break
            heads.append(h)
            labels = labels[s:]+labels[:s] if h else [labels[j] for j in before]
        out.append(heads)
    return out


def score(rows,tapes,gamma,k,s,allowed,value):
    c = matrix(rows,tapes,gamma,k,s)
    measured = lower(c,allowed)
    assert measured==value,(measured,value)
    exact = optimum(c,allowed)
    assert measured<=exact and (measured==0)==(exact==0)
    return exact


def check_endpoint(f,saved,attempt,admitted,expected):
    n,k,s = 83,f["k"],f["s"]
    gamma = attempt["gamma"]
    assert sorted(gamma)==list(range(n))
    assert all(saved["map_domains"][str(i)]>>p&1 for i,p in enumerate(gamma))
    train,reserve = saved["training"],saved["reserve"]
    rows,tapes = f["rows"],f["tapes"]
    train_rows,train_tapes = ([source[p] for p in train] for source in (rows,tapes))
    exact = score(train_rows,train_tapes,gamma,k,s,admitted,expected)
    assert attempt["map_correct"] == sum(v==f["g"].index(i) for i,v in enumerate(gamma))
    if expected==0:
        root = attempt["root"]
        assert sorted(root)==list(range(n))
        full = literal(rows,root,gamma,k,s)
        assert all(len(full[p])==len(tapes[p]) for p in train)
        assert all(all((a==0)==(b==0) for a,b in zip(full[p],tapes[p],strict=True)) for p in train)
        assert [full[p] for p in reserve]==attempt["reserve_decoded"]
        assert sum(a==b for p in reserve for a,b in zip(full[p],tapes[p]))==attempt["reserve_correct"]
        assert [len(full[p]) for p in reserve]==attempt["reserve_prefix"]
    else:
        assert attempt["root"] is None
    return exact


def tiny():
    n,k = 5,2
    maps = list(permutations(range(n)))
    rng = random.Random(117699)
    total = evaluators = moves = 0
    for i in range(6):
        s = 2+i%2
        d = 2+i%3
        viable = [g for g in maps if g[0]==d]
        gamma = list(rng.choice(viable))
        q = list(rng.choice(maps))
        tapes = ((1,0,1,1,0),(1,1,0,1,0))
        rows = []
        for tape in tapes:
            chart = q.copy()
            row = [0]
            for h in tape:
                row.append(chart[h])
                chart = chart[s:]+chart[:s] if h else [chart[gamma.index(j)] for j in range(n)]
            rows.append(row)
        if i%2:
            rows[1][-1] = (rows[1][-1]+1)%n
        cards = np.array([c for row in rows for c in row[1:]],np.int16)
        flags = np.array([h==0 for row in tapes for h in row],np.bool_)
        ends = np.array([5,10],np.int32)
        amounts = np.bincount(cards,weights=np.where(flags,4,1),minlength=n).astype(np.int32)
        admitted = np.ones((n,n),dtype=np.bool_)
        allowed = admitted.copy()
        allowed[0] = False
        allowed[0,d] = True
        scores = {}
        args = cards,flags,ends,k,s
        for g in viable:
            c = matrix(rows,tapes,list(g),k,s)
            costs = [sum(c[x][p] for p,x in enumerate(deck)) for deck in maps]
            native = evaluate(*args,np.array(g,np.int32),amounts,admitted)[0]
            assert native == lower(c,admitted) and native <= min(costs) == optimum(c,admitted)
            assert (native==0)==(min(costs)==0)
            scores[g] = native
            total += len(maps)
            evaluators += 1
        for g in viable:
            originals = np.array(g,np.int32)
            for count,scan in ((2,scan_swaps),(3,scan_cycles)):
                vals = [score for h,score in scores.items() if sum(x!=y for x,y in zip(g,h,strict=True))==count]
                out = scan(*args,amounts,admitted,allowed,originals,scores[g])
                assert out[0]==min([scores[g],*vals]) and out[-1]==len(vals)
                moves += len(vals)
    return dict(weighted_assignments=total,map_scores=evaluators,legal_neighbors=moves)


def main():
    files = {tag:HERE/f"{tag}.json" for tag in ("result","repair","radius")}
    docs = {tag:json.loads(path.read_bytes()) for tag,path in files.items()}
    for d in docs.values():
        assert all(digest(ROOT/p)==h for p,h in d["hashes"].items())
    f = json.loads((TRANSPORT/"result.json").read_bytes())["controls"][:2]
    records = []
    for i,(fixture,saved) in enumerate(zip(f,docs["result"]["cases"],strict=True)):
        assert sum(map(len,fixture["rows"]))==1036
        n = 83
        root = saved["root_domains"]
        admitted = [[bool(root.get(str(i),(1<<n)-1)>>j&1) for j in range(n)] for i in range(n)]
        assert literal(fixture["rows"],fixture["root"],[fixture["g"].index(z) for z in range(n)],fixture["k"],fixture["s"])==fixture["tapes"]
        train = saved["training"]
        train_rows = [fixture["rows"][p] for p in train]
        train_tapes = [fixture["tapes"][p] for p in train]
        k,s = (fixture[z] for z in ("k","s"))
        results = []
        for r in saved["starts"]:
            initial = score(train_rows,train_tapes,r["gamma_start"],k,s,admitted,r["initial"])
            final = check_endpoint(fixture,saved,r,admitted,r["minimum"])
            results.append([initial,final])
        repair = []
        for r in docs["repair"]["cases"][i]["outcomes"]:
            state = r["gamma_start"].copy()
            expected = r["steps"][0][0]
            base = score(train_rows,train_tapes,state,k,s,admitted,expected)
            for loss,kind,a,b,c,d in r["steps"][1:]:
                if kind==2:
                    state[a],state[b] = state[b],state[a]
                elif d==0:
                    state[a],state[b],state[c] = state[b],state[c],state[a]
                else:
                    state[a],state[b],state[c] = state[c],state[a],state[b]
                assert loss<expected
                assert lower(matrix(train_rows,train_tapes,state,k,s),admitted)==loss
                expected = loss
            assert state==r["gamma"]
            repair.append([base,check_endpoint(fixture,saved,r,admitted,expected)])
        radius = []
        for r in docs["radius"]["cases"][i]["outcomes"]:
            gamma = [fixture["g"].index(j) for j in range(n)]
            assert sum(a!=b for a,b in zip(gamma,r["gamma_start"],strict=True))==2*r["swaps"]
            assert all(a>b for a,b in zip(r["curve"],r["curve"][1:]))
            start = score(train_rows,train_tapes,r["gamma_start"],k,s,admitted,r["curve"][0])
            final = check_endpoint(fixture,saved,r,admitted,r["curve"][-1])
            radius.append([r["swaps"],start,final])
        records.append(dict(annealing=results,local=repair,radius=radius))
    audit = dict(status="PASS",code_sha256=digest(Path(__file__)),inputs={tag:digest(f) for tag,f in files.items()},
                 exact_costs=records,tiny=tiny())
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()
