"""Reconstruct every proof formula's physical and binary constraints."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from pysat.formula import CNF
from pysat.solvers import Glucose4

from run import BitFormat, CORPUS, HERE, P, sha


def normalized(clauses):
    return sorted(tuple(sorted(c)) for c in clauses)


def check_group(clauses, names, cache):
    others = sorted({abs(a) for c in clauses for a in c}-set(names))
    assert len(others)==len(names)-1
    order={v:i for i,v in enumerate([*names,*others],1)}
    renumbered=[[order[abs(v)]*(1 if v>0 else -1) for v in row] for row in clauses]
    signature=tuple(normalized(renumbered))
    if signature in cache:
        return
    cache.add(signature)
    ids=list(range(1,len(names)+1))
    with Glucose4(bootstrap_with=renumbered) as sat:
        assert not sat.solve(assumptions=[-x for x in ids])
        assert all(sat.solve(assumptions=[x if x==a else -x for x in ids]) for a in ids)
        assert all(not sat.solve(assumptions=[a,b]) for a,b in combinations(ids,2))


def forbidden_xor(x,y,z):
    return [[name if bit==0 else -name for name,bit in zip((x,y,z),b)]
            for b in product(range(2),repeat=3) if (b[0]+b[1])%2!=b[2]]


def check_formula(rows,case,cache):
    mode,lsb=case["mode"],case["lsb"]
    graph=BitFormat(rows,mode,lsb)
    source=HERE/f"{case['tag']}.cnf"
    cert=HERE/f"{case['tag']}.drat"
    log=HERE/f"{case['tag']}.proof.log"
    stored=case["proof"]
    assert stored["verified"]
    assert stored["cnf_sha256"]==sha(source) and stored["drat_sha256"]==sha(cert)
    assert stored["log_sha256"]==sha(log)
    assert "s VERIFIED" in log.read_text(encoding="utf-8")
    clauses=CNF(from_file=str(source)).clauses
    assert clauses==graph.cnf.clauses
    assert len(clauses)==case["clauses"] and graph.cnf.nv==case["variables"]
    cursor=0
    groups=0

    def read_group(literals):
        nonlocal cursor,groups
        count=3*len(literals)-3
        check_group(clauses[cursor:cursor+count],literals,cache)
        cursor+=count
        groups+=1

    def expect(listed):
        nonlocal cursor
        n=len(listed)
        assert normalized(clauses[cursor:cursor+n])==normalized(listed)
        cursor+=n

    # The clauses are consumed in their construction order. Each population
    # restriction and Boolean relation must be present exactly once.
    for row in graph.update:
        read_group(row)
    for column in zip(*graph.update):
        read_group(list(column))
    width=7 if mode=="move7" else 8
    for row,bits,offsets in zip(rows,graph.bits,graph.alignments,strict=True):
        expected_length=len(row)-(1 if width==7 else 2)
        assert len(bits)==expected_length and len(offsets)==width
        for t in range(2,len(row)):
            change=graph.update[row[t-2]][row[t]]
            if width==7:
                expect(forbidden_xor(bits[t-2],bits[t-1],change))
            else:
                expect(forbidden_xor(change,graph.polarity,bits[t-2]))
        read_group(offsets)
        for start,enabled in enumerate(offsets):
            for end in range(start+width,len(bits)+1,width):
                term=bits[end-width:end]
                from_high=term[::-1] if lsb else term
                if width==8:
                    expect([[-enabled,-from_high[0]]])
                payload=from_high[-7:]
                expect([[-enabled,payload[0],payload[1]],[-enabled,*(-x for x in payload)]])
        for a,b,c,d,e in zip(row,row[1:],row[2:],row[3:],row[4:]):
            expect([[-graph.update[b][d],graph.update[a][c],graph.update[c][e],graph.update[a][e]]])
    assert cursor==len(clauses)
    return groups


def verify_packed_control(plant):
    key=plant["update"]
    assert sorted(key)==list(range(P))
    width=7 if plant["mode"]=="move7" else 8
    checked=0
    for row,root,route,text in zip(plant["rows"],plant["roots"],plant["routes"],plant["text"],strict=True):
        tape=root[:]
        pos=0
        assert tape[pos]==row[0] and len(route)==len(row)-1 and route[0]==1
        for d,eye in zip(route,row[1:],strict=True):
            assert eye==tape[(pos+d)%P]!=tape[(pos-d)%P]
            tape[pos]=key[tape[pos]]
            pos=(pos+d)%P
        expected="".join(f"{ord(c):0{width}b}"[::(-1 if plant["lsb"] else 1)] for c in text)
        if width==7:
            got=[0 if d==1 else 1 for d in route]
            if expected[0]=="1":
                got=[1-x for x in got]
        else:
            got=[int(a!=b) for a,b in zip(route,route[1:])]
        assert "".join(map(str,got))==expected[:len(got)]
        checked+=len(got)//width
    return checked


def main():
    data=json.loads((HERE/"result.json").read_bytes())
    assert data["corpus_sha256"]==sha(CORPUS) and data["source_sha256"]==sha(HERE/"run.py")
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    for width in (7,8):
        for n in range(2**width):
            digits=f"{n:0{width}b}"
            admits=(width==7 or digits[0]=="0") and "1" in digits[-7:-5] and "0" in digits[-7:]
            assert admits==(32<=n<=126)
    cache=set()
    scopes=set()
    count=0
    for case in data["targets"]:
        _,mode,start,lsb=case["tag"].split("_")
        assert mode==case["mode"] and bool(int(lsb))==case["lsb"]
        assert case["status"]=="UNSAT"
        scopes.add((mode,int(start),bool(int(lsb))))
        count+=check_formula([row[int(start):] for row in rows],case,cache)
    assert scopes==set(product(("move7","turn8"),(0,1),(False,True))) and len(data["targets"])==8
    controls={}
    for control,fit in zip(data["controls"],data["positives"],strict=True):
        assert fit["status"]=="SAT" and fit["mode"]==control["mode"]
        assert list(map(len,control["rows"]))==list(map(len,rows))
        controls[control["seed"]]=dict(symbols=verify_packed_control(control),
                                        key_sha256=sha256(bytes(control["update"])).hexdigest())
    summary=dict(status="PASS",verified_formulas=len(scopes),checked_cardinality_groups=count,
                 canonical_group_shapes=len(cache),controls=controls,result_sha256=sha(HERE/"result.json"),
                 source_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
