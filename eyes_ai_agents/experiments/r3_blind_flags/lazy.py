"""Recover a shared trigger map with ciphertext-selected flags."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

import pycryptosat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIXED = HERE.parent/"r3_fixed_flag_cnf"
ONLINE = HERE.parent/"r3_online_transport"
sys.path.insert(0,str(FIXED))
from encode import CNF,CORPUS,TRANSPORT,bits,digest,distinct,variable
sys.path.insert(0,str(ONLINE))
from orbit import rules_for
from returns import unlikely


SOURCE = TRANSPORT/"result.json"


def tape(rows,root,gamma,k,s):
    n = len(root)
    found = []
    for row in rows:
        at = [root.index(c) for c in range(n)]
        trace = []
        for card in row[1:]:
            h = at[card]
            if h>=k:
                break
            trace.append(h)
            at = [(x-s)%n for x in at] if h else [gamma[x] for x in at]
        found.append(trace)
    return found


class Lazy:
    def __init__(self,rows,root,k,s,d,with_static=True):
        self.rows = rows
        self.root = [root.index(c) for c in range(len(root))]
        self.n,self.k,self.s = len(root),k,s
        self.full = (1<<self.n)-1
        self.width = (self.n-1).bit_length()
        self.cnf = CNF()
        self.gamma = {i:variable(self.cnf,(self.full^(1<<d)) if i else (1<<d),self.width)
                      for i in range(self.n)}
        distinct(self.cnf,self.gamma)
        self.flags = []
        self.first = []
        self.positions = {}
        self.learned = set()
        for row in rows:
            active = [0]+[self.cnf.variable() for _ in row[1:]]
            first = None
            for t,c in enumerate(row[1:],1):
                head = (self.root[c]-(t-1)*s)%self.n
                if head>=k:
                    self.cnf.push()
                    break
                self.cnf.push(-active[t] if head else active[t])
                if not head:
                    first = t
                    break
            self.flags.append(active)
            self.first.append(first)
        if with_static:
            for p,a,b,delta in rules_for(rows):
                wanted = set(range(a,b+1,delta))
                self.cnf.push(*( -self.flags[p][t] if t in wanted else self.flags[p][t] for t in range(a,b+1)))
            for p,a,b,c,_,y in unlikely(self.n,k,s,rows):
                self.cnf.push(*( -self.flags[p][t] if t in (a,b,c) else self.flags[p][t] for t in range(a,y+1)))

    def position(self,history,card):
        key = history,card
        if key in self.positions:
            return self.positions[key]
        t = history[-1]
        if len(history)==1:
            index = (self.root[card]-(t-1)*self.s)%self.n
            value = self.gamma[index]
        else:
            old = self.position(history[:-1],card)
            shift = (t-history[-2]-1)*self.s
            domain = 0
            for place in old.selector:
                domain |= self.gamma[(place-shift)%self.n].mask
            value = variable(self.cnf,domain,self.width)
            for place,q in old.selector.items():
                step = self.gamma[(place-shift)%self.n]
                for a,b in zip(step.word,value.word,strict=True):
                    self.cnf.equal(a,b,q)
        self.positions[key] = value
        return value

    def learn(self,p,t,history):
        term = p,t,history
        if term in self.learned:
            return False
        self.learned.add(term)
        first = self.first[p]
        assert first and first<t and history and history[0]==first
        flags = self.flags[p]
        card = self.rows[p][t]
        loc = self.position(history,card)
        # Trigger times within the prefix fix every intervening ordinary step.
        wrong = [-flags[i] if i in history else flags[i] for i in range(first+1,t)]
        at = ((t-history[-1]-1)*self.s)%self.n
        ordinary = {(h+at)%self.n for h in range(1,self.k)}
        self.cnf.push(*wrong,flags[t],*(v for p,v in loc.selector.items() if p in ordinary))
        self.cnf.push(*wrong,-flags[t],loc.selector.get(at,-1))
        return True

    def solution(self,sat):
        gamma = []
        for opts in self.gamma.values():
            [pos] = [q for q,lit in opts.selector.items() if sat[lit]]
            gamma.append(pos)
        return gamma,[[bool(sat[h]) for h in row[1:]] for row in self.flags]


def worker(i):
    f = json.loads(SOURCE.read_bytes())["controls"][i]
    assert sum(map(len,f["rows"]))==1036
    keep,reserve = f["rows"][:7],f["rows"][7:]
    root,k,s = (f[x] for x in ("root","k","s"))
    d = f["g"].index(0)
    assert sum(len(r)-1 for r in keep)==795 and sum(len(r)-1 for r in reserve)==232
    clock = monotonic()
    master = Lazy(keep,root,k,s,d)
    initial = master.cnf.clauses
    engine = pycryptosat.Solver(threads=16,verbose=1)
    added = 0
    traces = []
    outcome = "ROUND_CAP"
    result = None
    for turn in range(48):
        budget = min(15,120-(monotonic()-clock))
        if budget<1:
            outcome = "TIME_CAP"
            break
        blocks = master.cnf.data
        for a in range(added,len(blocks),10000):
            engine.add_clauses([list(c) for c in blocks[a:a+10000]])
        added = len(blocks)
        begin = monotonic()
        status,sat = engine.solve(time_limit=budget)
        native = monotonic()-begin
        stamp = dict(round=turn,clauses=added,native=native,
                     native_status="SAT" if status is True else "UNSAT" if status is False else "UNKNOWN")
        traces.append(stamp)
        if status is not True:
            outcome = stamp["native_status"]
            break
        gamma,guessed = master.solution(sat)
        assert sorted(gamma)==list(range(83)) and gamma[0]==d
        decoded = tape(keep,root,gamma,k,s)
        stamp.update(prefixes=list(map(len,decoded)),gamma=gamma,flags=guessed)
        if all(len(r)==len(y)-1 for r,y in zip(decoded,keep,strict=True)):
            key = HERE/f"plant{i}_key.json"
            key.write_text(json.dumps(dict(root=root,gamma=gamma),separators=(",",":")),encoding="utf-8")
            predicted = tape(reserve,root,gamma,k,s)
            result = dict(gamma=gamma,key_sha256=digest(key),prediction=predicted,
                          exact=gamma==[f["g"].index(c) for c in range(83)],reserve_correct=sum(
                              a==b for src,want in zip(predicted,f["tapes"][7:],strict=True) for a,b in zip(src,want)))
            outcome = "PHYSICAL_TRAIN_SAT"
            break
        staged = []
        for p,(a,b) in enumerate(zip(decoded,guessed,strict=True)):
            pivot = next((j for j,(h,z) in enumerate(zip(a,b),1) if (h==0)!=z),len(a)+1)
            if pivot>=len(keep[p]):
                continue
            history = tuple(t for t,z in enumerate(b,1) if z and t<pivot)
            for t in range(pivot,min(pivot+8,len(keep[p]))):
                if master.learn(p,t,history):
                    staged.append([p,t,list(history)])
                if b[t-1]:
                    history = (*history,t)
        assert staged
        stamp["learned"] = staged
        print("round",turn,"sum prefix",sum(stamp["prefixes"]),"added",len(staged),flush=True)
    formula = HERE/f"plant{i}.cnf"
    master.cnf.save(formula)
    report = dict(status=outcome,result=result,rounds=traces,frame_positions=len(master.positions),
                  initial_clauses=initial,clauses=master.cnf.clauses,variables=master.cnf.vars,
                  cnf_sha256=digest(formula),decoded_first_flags=master.first,elapsed=monotonic()-clock)
    (HERE/f"plant{i}.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


def main():
    data = json.loads(CORPUS.read_bytes())
    assert sum(map(len,data["full"].values()))==1036
    found = []
    for i in range(2):
        log = HERE/f"plant{i}.log"
        try:
            with log.open("wb") as stream:
                process = subprocess.run([sys.executable,"-B","-u",str(Path(__file__).resolve()),str(i)],
                                         stdout=stream,stderr=subprocess.STDOUT,timeout=155)
            assert process.returncode==0,log.read_text(encoding="utf-8",errors="replace")[-2400:]
            p = HERE/f"plant{i}.json"
            row = json.loads(p.read_bytes())
            found.append(dict(status=row["status"],log_sha256=digest(log),artifact_sha256=digest(p)))
            print(i,row["status"],len(row["rounds"]),row["clauses"],flush=True)
        except subprocess.TimeoutExpired:
            found.append(dict(status="PARENT_CAP",log_sha256=digest(log)))
            print(i,"PARENT_CAP",flush=True)
    code = (SOURCE,CORPUS,Path(__file__),HERE/"PLAN.md",FIXED/"encode.py",ONLINE/"orbit.py",ONLINE/"returns.py")
    receipt = dict(cases=found,solver=pycryptosat.__version__,
                   hashes={str(p.relative_to(ROOT)):digest(p) for p in code})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    if len(sys.argv)==2:
        worker(int(sys.argv[1]))
    else:
        main()
