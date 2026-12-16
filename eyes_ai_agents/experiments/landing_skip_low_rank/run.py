import hashlib
import itertools
import json
import runpy
import time
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHORD = HERE.parent/"landing_skip_chord_logs"
COMBINED = runpy.run_path(str(CHORD/"combined.py"))
OLD = COMBINED["rank_driver"]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reduce(a):
    m,n = a.shape
    t = np.eye(m,dtype=np.int64)
    pivots = []
    for j in range(n):
        at = len(pivots)
        upper = np.flatnonzero(a[at:,j])
        if not len(upper):
            continue
        k = at+int(upper[0])
        if at!=k:
            a[[at,k]] = a[[k,at]]
            t[[at,k]] = t[[k,at]]
        inv = pow(int(a[at,j]),-1,P)
        r = a[at]*inv%P
        v = t[at]*inv%P
        uses = a[:,j,None].copy()
        a = (a-uses*r)%P
        t = (t-uses*v)%P
        a[at],t[at] = r,v
        pivots.append(j)
    return a,t,pivots


class Quotient:
    def __init__(self,pairs,labels,available,modes):
        self.labels = labels
        self.pairs = pairs
        self.available = available
        self.modes = modes
        m,n = len(pairs),len(labels)
        ids = {label:j for j,label in enumerate(labels)}
        self.arcs = np.zeros((m,2,n),dtype=np.int64)
        subscriptions = {i:[] for i in range(len(available))}
        for j,pair in enumerate(pairs):
            for k,w in enumerate(pair):
                a,_,c = w
                self.arcs[j,k,ids[c]] += 1
                self.arcs[j,k,ids[a]] -= 1
                if w in modes:
                    subscriptions[modes[w]].append((j,k))
        self.subscriptions = subscriptions
        self.midpoint = np.zeros((len(available),n),dtype=np.int64)
        for j,(a,b,c) in enumerate(available):
            self.midpoint[j,ids[a]] += 1
            self.midpoint[j,ids[b]] -= 2
            self.midpoint[j,ids[c]] += 1
        self.base = (self.arcs[:,0]-self.arcs[:,1])%P
        form,transform,pivots = reduce(self.base.copy())
        self.rank = len(pivots)
        self.kernel = transform[self.rank:]
        free = sorted(set(range(n))-set(pivots))
        self.free = np.eye(n,dtype=np.int64)[:,free]
        self.z = np.zeros((n,m),dtype=np.int64)
        self.free[pivots] = -form[:self.rank,free]%P
        self.z[pivots] = transform[:self.rank]
        identity = np.eye(n,dtype=np.int64)
        assert not np.any((self.free@identity[free]+self.z@self.base-identity)%P)
        assert not np.any((self.kernel@self.base)%P)
        self.child_options = [set(modes[w] for w in pair if w in modes) for pair in pairs]

    def project(self,selected):
        m = len(self.pairs)
        changes = {}
        for i in selected:
            for j,k in self.subscriptions[i]:
                changes.setdefault(j,[1,1])[k] = 42
        changed = sorted(changes)
        outside = sorted(set(range(m))-changes.keys())
        # Write q = P*y + Z_U*A_U*q, with y = (free q, changed A*q).
        embedding = np.column_stack((self.free,self.z[:,changed]))
        before = self.arcs[changed]
        scales = np.array([changes[j] for j in changed],dtype=np.int64).reshape(-1,2)
        active = before[:,0]*scales[:,0,None]-before[:,1]*scales[:,1,None]
        current = np.concatenate((active,self.midpoint[list(selected)]),axis=0)
        constraint = np.concatenate((np.column_stack((np.zeros((len(self.kernel), self.free.shape[1]),dtype=np.int64),
                                                       self.kernel[:,changed])),
                                     current@embedding),axis=0)%P
        form,t,pivots = reduce(constraint)
        dimension = len(pivots)
        free = sorted(set(range(embedding.shape[1]))-set(pivots))
        profile = (embedding[:,free]-embedding[:,pivots]@form[:dimension,free])%P
        return changed,outside,embedding,current,profile,t[:dimension],pivots

    def find(self,selected):
        changed,outside,embedding,current,profile,provenance,pivots = self.project(selected)
        groups = {}
        for j,row in enumerate(profile):
            key = row.tobytes()
            groups.setdefault(key,[]).append(j)
        collisions = [pair for g in groups.values() for pair in itertools.combinations(g,2)]
        if not collisions:
            return None
        m = len(self.pairs)
        lift = np.zeros((len(self.kernel)+len(current),m+len(selected)),dtype=np.int64)
        lift[:len(self.kernel),outside] = -self.kernel[:,outside]
        lift[len(self.kernel):,outside] = -current@self.z[:,outside]
        ids = changed+list(range(m,m+len(selected)))
        lift[len(self.kernel)+np.arange(len(ids)),ids] = 1
        expr = embedding[:,pivots]@provenance@lift
        expr[:,outside] += self.z[:,outside]
        xs,ys = np.array(collisions).T
        diffs = (expr[xs]-expr[ys])%P
        counts = (diffs!=0).sum(axis=1)
        already = set(selected)
        winner = None
        for k in np.argsort(counts,kind="stable")[:64]:
            row = diffs[k]
            support = np.flatnonzero(row).tolist()
            children = sorted(set().union(*(self.child_options[i] for i in support if i<m))-already)
            if winner is None or len(children)<len(winner["children"]):
                winner = dict(pair=[self.labels[int(xs[k])],self.labels[int(ys[k])]],
                              weights=[[j,int(row[j])] for j in support],children=children)
            if not children:
                break
        return winner


def check_certificate(q,chosen,c):
    if c is None:
        return
    a = OLD["coefficients"](q.pairs,q.labels,q.available,q.modes,chosen)
    weights = np.zeros(len(a),dtype=np.int64)
    for i,w in c["weights"]:
        weights[i] = w
    actual = [0]*len(q.labels)
    x,y = c["pair"]
    actual[q.labels.index(x)],actual[q.labels.index(y)] = 1,P-1
    assert list(weights@a%P)==actual


def search(rows, ties, old, combined, logs, audit):
    _,pairs,labels,avail,modes = OLD["prepare"](rows,ties)
    q = Quotient(pairs,labels,avail,modes)
    tables = COMBINED["local_domains"](logs,audit,avail)
    assert [list(w) for w in avail]==old["available"]
    cached = {tuple(p["selected"]):p["rule"] for p in combined["proofs"]}
    take = sorted((s for s,v in cached.items() if "rank" in v),key=lambda s:(len(s),s))[:96]
    before = time.monotonic()
    full = [OLD["certify"](pairs,labels,avail,modes,s) for s in take]
    full_time = time.monotonic()-before
    before = time.monotonic()
    updated = [q.find(s) for s in take]
    update_time = time.monotonic()-before
    for s,ref,observed in zip(take,full,updated,strict=True):
        assert (ref is None)==(observed is None)==(cached[s]["rank"] is None)
        check_certificate(q,s,observed)
    checks,proofs = [],{}
    reused = evaluations = 0
    max_width = 0
    start = time.monotonic()

    def extend(selected,cap,visited):
        nonlocal reused,evaluations,max_width
        if time.monotonic()-start>=180:
            raise TimeoutError
        if selected in visited:
            return None
        visited.add(selected)
        if selected in proofs:
            rule = proofs[selected]
        else:
            rule = cached.get(selected)
            if rule is not None:
                reused += 1
            else:
                rule = COMBINED["table_step"](selected,tables)
                if rule is None:
                    evaluations += 1
                    max_width = max(max_width,q.free.shape[1]+len({j for i in selected for j,_ in q.subscriptions[i]}))
                    rule = dict(rank=q.find(selected))
            proofs[selected] = rule
        if "table" in rule:
            branches = rule["additions"]
        elif rule["rank"] is None:
            return selected
        else:
            branches = [[x] for x in rule["rank"]["children"]]
        for branch in branches:
            if len(selected)+len(branch)<=cap:
                found = extend(tuple(sorted((*selected,*branch))),cap,visited)
                if found is not None:
                    return found
        return None

    for cap in range(6):
        visited = set()
        try:
            survivor = extend((),cap,visited)
        except TimeoutError:
            checks.append(dict(cap=cap,status="UNKNOWN",visited=len(visited)))
            break
        checks.append(dict(cap=cap,status="SURVIVES" if survivor is not None else "EXCLUDED",
                           visited=len(visited),survivor=survivor))
        if survivor is not None:
            break
    return dict(checks=checks,reused=reused,evaluations=evaluations,max_reduced_width=max_width,
                base_rank=q.rank,free=q.free.shape[1],seconds=time.monotonic()-start,
                benchmark=dict(cases=len(take),full=full_time,updated=update_time),
                proofs=[dict(selected=s,rule=r) for s,r in sorted(proofs.items())])


def main():
    out = HERE/"result.json"
    assert not out.exists()
    corpus,sources,policy = (OLD[k] for k in ("CORPUS","SOURCES","POLICY"))
    src = read(sources)
    rows = [s["rows"] for s in src]+[read(corpus)["full"]]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    ties = read(policy)["retained"]
    prior = HERE.parent/"landing_skip_sparse_modes/result.json"
    a,b,c = (CHORD/file for file in ("combined.json","result.json","audit.json"))
    result = []
    for x in zip(rows,read(prior)["cases"],read(a)["cases"],read(b)["cases"],read(c)["cases"],strict=True):
        r = search(x[0],ties,*x[1:])
        print(len(result),r["checks"],r["evaluations"],r["benchmark"],round(r["seconds"],2),flush=True)
        result.append(r)
    files = [corpus,sources,policy,prior,a,b,c,HERE/"PLAN.md",Path(__file__).resolve(),
             CHORD/"combined.py",HERE.parent/"landing_skip_sparse_modes/run.py"]
    data = dict(cases=result,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files},
                key_hashes=[hashlib.sha256(bytes(p["ring"])).hexdigest() for p in src],numpy=np.__version__)
    out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
