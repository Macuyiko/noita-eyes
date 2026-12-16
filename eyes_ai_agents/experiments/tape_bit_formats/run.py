"""Exact Boolean screen for two direct ASCII readings of a rewrite tape."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import time

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1]/"data/corpus.json"
P = 83
LIMIT = 100_000
IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


class BitFormat:
    def __init__(self, rows, mode, lsb):
        self.cnf = CNF()
        self.pool = IDPool()
        self.bits = []
        self.alignments=[]
        self.update = [[self.pool.id(("u",x,y)) for y in range(P)] for x in range(P)]
        for row in self.update:
            self.exactly_one(row)
        for y in range(P):
            self.exactly_one([row[y] for row in self.update])
        self.polarity = self.pool.id(("polarity",)) if mode=="turn8" else None
        for i,row in enumerate(rows):
            self.add_row(i,row,mode,lsb)

    def exactly_one(self,values):
        self.cnf.extend(CardEnc.equals(values,bound=1,vpool=self.pool,encoding=EncType.seqcounter).clauses)

    def xor(self,x,y,z):
        self.cnf.extend([[-x,-y,-z],[x,y,-z],[-x,y,z],[x,-y,z]])

    def add_row(self,panel,row,mode,lsb):
        turns=[self.update[a][b] for a,b in zip(row,row[2:])]
        if mode=="move7":
            width=7
            bits=[self.pool.id(("bit",panel,t)) for t in range(len(row)-1)]
            for t,turn in enumerate(turns):
                self.xor(bits[t],bits[t+1],turn)
        else:
            width=8
            bits=[self.pool.id(("bit",panel,t)) for t in range(len(turns))]
            for b,turn in zip(bits,turns):
                self.xor(turn,self.polarity,b)
        phase=[self.pool.id(("offset",panel,t)) for t in range(width)]
        self.exactly_one(phase)
        for start,offset in enumerate(phase):
            for j in range(start,len(bits)-width+1,width):
                item=bits[j:j+width]
                if lsb:
                    item.reverse()
                if width==8:
                    self.cnf.append([-offset,-item[0]])
                low=item[-7:]
                self.cnf.append([-offset,*low[:2]])
                self.cnf.append([-offset,*(-v for v in low)])
        for t in range(4,len(row)):
            a,b,c,d,e=row[t-4:t+1]
            self.cnf.append([-self.update[b][d],self.update[a][c],self.update[c][e],self.update[a][e]])
        self.bits.append(bits)
        self.alignments.append(phase)

    def projection(self,model):
        truth={x for x in model if x>0}
        assert all(any(x in truth if x>0 else -x not in truth for x in clause)
                   for clause in self.cnf.clauses)
        u=[next(i for i,v in enumerate(row) if v in truth) for row in self.update]
        values=[[int(x in truth) for x in row] for row in self.bits]
        offsets=[next(i for i,v in enumerate(row) if v in truth) for row in self.alignments]
        polarity=int(self.polarity in truth) if self.polarity else None
        return dict(update=u,bits=values,offsets=offsets,polarity=polarity)


def physical(row,u):
    site,d=0,1
    locations=[0]
    initial={0:row[0]}
    last={0:row[0]}
    moves=[]
    for t in range(1,len(row)):
        if t>1 and u[row[t-2]]==row[t]:
            d=-d
        moves.append(d)
        site=(site+d)%P
        if site in last:
            if u[last[site]]!=row[t]:
                return dict(valid=False,at=t,reason="rewrite")
        else:
            initial[site]=row[t]
        last[site]=row[t]
        locations.append(site)
    forbidden={}
    for t,(source,destination) in enumerate(zip(locations,locations[1:]),1):
        other=(2*source-destination)%P
        if initial.get(other)==row[t]:
            return dict(valid=False,at=t,reason="ambiguous")
        if other not in initial:
            forbidden.setdefault(other,set()).add(row[t])
            if len(forbidden[other])==P:
                return dict(valid=False,at=t,reason="unassigned neighbor")
        initial[source]=u[row[t-1]]
    return dict(valid=True,moves=moves)


def verify_projection(rows,key,mode,lsb):
    u=key["update"]
    assert sorted(u)==list(range(P))
    words=[]
    tapes=[]
    width=7 if mode=="move7" else 8
    for row,bits,offset in zip(rows,key["bits"],key["offsets"],strict=True):
        turns=[u[a]==b for a,b in zip(row,row[2:])]
        if mode=="move7":
            assert len(bits)==len(row)-1
            assert [a!=b for a,b in zip(bits,bits[1:])]==turns
        else:
            assert len(bits)==len(row)-2
            assert bits==[int(t!=key["polarity"]) for t in turns]
        letters=[]
        for i in range(offset,len(bits)-width+1,width):
            c=bits[i:i+width]
            if lsb:
                c=c[::-1]
            value=int("".join(map(str,c)),2)
            assert 32<=value<=126
            letters.append(chr(value))
        words.append("".join(letters))
        tapes.append(physical(row,u))
    return words,tapes


def plant(lengths,seed,mode,lsb):
    rng=random.Random(seed)
    update=rng.sample(range(P),P)
    words,rows,roots,routes=[],[],[],[]
    text="a readable bit sequence must be checked one panel at a time"
    width=7 if mode=="move7" else 8
    for i,n in enumerate(lengths):
        words.append((text[i:]+text[:i])*4)
        bits=[f"{ord(c):0{width}b}" for c in words[-1]]
        stream="".join(b[::-1] if lsb else b for b in bits)
        if mode=="move7":
            route=[1 if b==stream[0] else -1 for b in stream[:n-1]]
        else:
            route=[1]
            for b in stream[:n-2]:
                route.append(-route[-1] if b=="1" else route[-1])
        for _ in range(2000):
            initial=rng.sample(range(P),P)
            tape=initial[:]
            site=0
            row=[tape[site]]
            for d in route:
                next_site,other=(site+d)%P,(site-d)%P
                if tape[next_site] in (tape[other],tape[site]):
                    break
                tape[site]=update[tape[site]]
                site=next_site
                row.append(tape[site])
            else:
                rows.append(row)
                roots.append(initial)
                routes.append(route)
                break
        else:
            raise ValueError("Unambiguous physical control generation failed")
    return dict(seed=seed,mode=mode,lsb=lsb,update=update,rows=rows,roots=roots,routes=routes,text=words)


def check_proof(tag,cnf,proof):
    source=HERE/f"{tag}.cnf"
    cert=HERE/f"{tag}.drat"
    cnf.to_file(str(source))
    cert.write_text("\n".join(proof)+"\n",encoding="ascii",newline="\n")
    check=subprocess.run(["docker","run","--rm","--cpus=1","--mount",
                          f"type=bind,source={HERE},target=/out","--entrypoint","/opt/drat-trim",
                          IMAGE,f"/out/{source.name}",f"/out/{cert.name}","-t","60"],
                         capture_output=True,text=True,timeout=80)
    log=HERE/f"{tag}.proof.log"
    log.write_text(check.stdout+check.stderr,encoding="utf-8")
    return dict(verified=check.returncode==0 and "s VERIFIED" in check.stdout,
                cnf_sha256=sha(source),drat_sha256=sha(cert),log_sha256=sha(log))


def trial(task):
    tag,rows,mode,lsb,known=task
    fmt=BitFormat(rows,mode,lsb)
    started=time.monotonic()
    with Glucose4(bootstrap_with=fmt.cnf.clauses,with_proof=True) as solver:
        if known is not None:
            # The generating permutation must satisfy the encoding. Clear
            # learnt state by checking it in a separate solver.
            with Glucose4(bootstrap_with=fmt.cnf.clauses) as pinned:
                assert pinned.solve(assumptions=[fmt.update[x][y] for x,y in enumerate(known)])
                exact=fmt.projection(pinned.get_model())
                _,tapes=verify_projection(rows,exact,mode,lsb)
                assert all(t["valid"] for t in tapes)
        solver.conf_budget(LIMIT)
        status=solver.solve_limited()
        event=dict(tag=tag,mode=mode,lsb=lsb,status="SAT" if status else "UNKNOWN" if status is None else "UNSAT",
                   solver_stats=solver.accum_stats(),seconds=time.monotonic()-started,
                   clauses=len(fmt.cnf.clauses),variables=fmt.cnf.nv)
        if status is True:
            projected=fmt.projection(solver.get_model())
            words,tapes=verify_projection(rows,projected,mode,lsb)
            event.update(projection=projected,decoded=words,physical=tapes)
        if status is False:
            event["proof"]=check_proof(tag,fmt.cnf,solver.get_proof())
    print(tag,event["status"],event["solver_stats"]["conflicts"],
          event.get("proof",{}).get("verified"),flush=True)
    return event


def main():
    data=json.loads(CORPUS.read_bytes())
    rows=list(data["full"].values())
    assert sum(map(len,rows))==1036
    lengths=list(map(len,rows))
    variants=("move7","turn8")
    controls=[plant(lengths,111601+idx,mode,bool(idx)) for idx,mode in enumerate(variants)]
    with ProcessPoolExecutor(max_workers=8) as workers:
        positives=list(workers.map(trial,[(f"plant{p['seed']}",p["rows"],p["mode"],p["lsb"],p["update"])
                                        for p in controls]))
        assert all(p["status"]=="SAT" for p in positives)
        targets=list(workers.map(trial,[(f"eyes_{mode}_{skip}_{int(lsb)}",[row[skip:] for row in rows],mode,lsb,None)
                                      for mode,skip,lsb in product(variants,(0,1),(False,True))]))
    report=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),conflict_limit=LIMIT,
                positives=positives,controls=controls,targets=targets,already_exposed=True,
                coordinates="zero-based header-inclusive; on turns the first move establishes heading")
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
