"""Sparse selectors and guarded binary card transfers for a fixed schedule."""

import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRANSPORT = HERE.parent/"r3_schedule_transport"
sys.path.insert(0,str(TRANSPORT))
from main import CORPUS, bits, propagate, read_frames, tape_tree, turn


def digest(path):
    return hashlib.file_digest(path.open("rb"),"sha256").hexdigest()


class CNF:
    def __init__(self):
        self.vars = 1
        self.clauses = 1
        self.data = [(1,)]

    def variable(self):
        self.vars += 1
        return self.vars

    def push(self,*lits):
        if 1 in lits:
            return
        self.data.append(tuple(x for x in lits if x!=-1))
        self.clauses += 1

    def equal(self,a,b,guard):
        if a!=b:
            self.push(-guard,-a,b)
            self.push(-guard,a,-b)

    def amo(self,commands):
        if len(commands)<8:
            for i,x in enumerate(commands):
                for y in commands[:i]:
                    self.push(-x,-y)
            return
        flag = self.variable()
        self.push(-commands[0],flag)
        for x in commands[1:-1]:
            nxt = self.variable()
            self.push(-x,nxt)
            self.push(-flag,nxt)
            self.push(-x,-flag)
            flag = nxt
        self.push(-commands[-1],-flag)

    def save(self,path):
        with path.open("wb") as out:
            out.write(f"p cnf {self.vars} {self.clauses}\n".encode())
            for a in range(0,len(self.data),10_000):
                out.write("".join(" ".join(map(str,row))+" 0\n" for row in self.data[a:a+10_000]).encode())


@dataclass
class Position:
    selector: dict
    word: tuple
    mask: int


def variable(cnf,domain,width):
    values = list(bits(domain))
    p = {}
    word = []
    for b in range(width):
        span = {1 if v>>b&1 else -1 for v in values}
        word.append(next(iter(span)) if len(span)==1 else cnf.variable())
    for v in values:
        choose = 1 if len(values)==1 else cnf.variable()
        p[v] = choose
        for b,lit in enumerate(word):
            expected = lit if v>>b&1 else -lit
            cnf.push(-choose,expected)
    cnf.push(*p.values())
    return Position(p,tuple(word),domain)


def distinct(cnf,frame):
    slots = defaultdict(list)
    for q in frame.values():
        for p,lit in q.selector.items():
            slots[p].append(lit)
    for held in slots.values():
        cnf.amo(held)


def model(rows,route,n,k,s,landing,root_domains=None,map_domains=None):
    full = (1<<n)-1
    sites,frames,incoming = read_frames(rows,route,n,k,s,landing)
    for child,(p,_) in reversed(list(enumerate(incoming,1))):
        for c in frames[child]:
            frames[p].setdefault(c,full)
    if root_domains is not None:
        for c,mask in root_domains.items():
            frames[0][c] = frames[0].get(c,full) & mask
    edges = [full]*n
    edges[0] = landing
    if map_domains is not None:
        for a,mask in map_domains.items():
            edges[a] &= mask
    cnf = CNF()
    width = (n-1).bit_length()
    positions = [{c:variable(cnf,d,width) for c,d in f.items()} for f in frames]
    gamma = {a:variable(cnf,mask,width) for a,mask in enumerate(edges)}
    for f in (*positions,gamma):
        distinct(cnf,f)
    transfers = 0
    for child,(parent,offset) in enumerate(incoming,1):
        for card,destination in positions[child].items():
            for pre,at in positions[parent][card].selector.items():
                row = gamma[(pre-offset)%n]
                common = row.mask & destination.mask
                if not common:
                    cnf.push(-at)
                    continue
                for a,b in zip(row.word,destination.word,strict=True):
                    cnf.equal(a,b,at)
                if common!=destination.mask:
                    cnf.push(-at,*(destination.selector[p] for p in bits(common)))
                if common!=row.mask:
                    cnf.push(-at,*(row.selector[p] for p in bits(common)))
                transfers += 1
    meta = dict(root={c:p.selector for c,p in positions[0].items()},
                gamma={a:p.selector for a,p in gamma.items()},frames=len(positions),
                live_positions=sum(map(len,positions)),case_transfers=transfers)
    return cnf,meta


def pinned(meta,root,inverse):
    return [choices[root.index(int(c))] for c,choices in meta["root"].items()]+[
        choices[inverse[int(c)]] for c,choices in meta["gamma"].items()]


def prepare(case,fixture):
    names = list(range(7))
    rows,tapes,k,s = (fixture[x] for x in ("rows","tapes","k","s"))
    reduced = [rows[i] for i in names]
    train_tapes = [tapes[i] for i in names]
    assert sum(map(len,rows))==1036 and sum(len(r)-1 for r in reduced)==795
    inv = [fixture["g"].index(j) for j in range(83)]
    route = tape_tree(train_tapes)
    d = inv[0]
    learned = propagate(reduced,route,83,k,s,1<<d)
    assert learned["status"] in {"retained","cap"}
    cnf,meta = model(reduced,route,83,k,s,1<<d,learned["root"],learned["gamma"])
    output = HERE/f"plant{case}.cnf"
    cnf.save(output)
    meta.update(k=k,s=s,d=d,training=names,reserve=[7,8],cnf_sha256=digest(output),
                variables=cnf.vars,clauses=cnf.clauses,bytes=output.stat().st_size)
    assumptions = pinned(meta,fixture["root"],inv)
    assert all(x>0 for x in assumptions)
    (HERE/f"plant{case}_meta.json").write_text(json.dumps(meta,separators=(",",":")),encoding="utf-8")
    return meta
