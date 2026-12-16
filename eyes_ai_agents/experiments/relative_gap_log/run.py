"""Fit a physical step-ratio rank chart through shared gap logarithms."""
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.relative_rank_feedback.audit import BOOKS,read_book

CORPUS=ROOT/"data/corpus.json"
PRIOR=ROOT/"experiments/chart_free_relative_source/result.json"
P=83
EXP=[pow(2,j,P) for j in range(82)]
assert len(set(EXP))==82 and EXP[41]==82
LOG={x:i for i,x in enumerate(EXP)}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def samples(rows,plain):
    result={}
    for raw,text in zip(rows,plain,strict=True):
        assert len(raw)-4==len(text)
        for t,letter in enumerate(text,4):
            triple=tuple(raw[t-2:t+1])
            assert result.setdefault(triple,letter)==letter
    return result


def model_for(rows,plain,pins):
    samples_index=samples(rows,plain)
    observed=sorted(set(samples_index.values()))
    model=cp_model.CpModel()
    rank=[model.new_int_var(0,82,f"rank_{j}") for j in range(P)]
    model.add_all_different(rank)
    model.add(rank[0]==0)
    model.add(rank[1]==1)
    for label,pos in pins.items():
        model.add(rank[label]==pos)
    pairs={}
    for a,b,c in samples_index:
        for left,right in ((a,b),(b,c)):
            lo,hi=sorted((left,right))
            assert lo!=hi
            if (lo,hi) not in pairs:
                gap=model.new_int_var(1,82,f"gap_{lo}_{hi}")
                power=model.new_int_var(0,81,f"log_{lo}_{hi}")
                wrap=model.new_bool_var(f"negative_{lo}_{hi}")
                model.add(rank[hi]-rank[lo]+P*wrap==gap)
                model.add_element(power,EXP,gap)
                pairs[lo,hi]=power
    table=[model.new_int_var(0,len(observed)-1,f"meaning_{j}") for j in range(82)]
    for number,((a,b,c),letter) in enumerate(sorted(samples_index.items())):
        before=pairs[tuple(sorted((a,b)))]
        after=pairs[tuple(sorted((b,c)))]
        goal=observed.index(letter)
        if a==c:
            model.add(table[41]==goal)
            continue
        ratio=model.new_int_var(0,81,f"exponent_{number}")
        wrap=model.new_int_var(-1,1,f"wrap_{number}")
        correction=41 if (a>b)!=(b>c) else 0
        model.add(ratio+82*wrap==after-before+correction)
        model.add_element(ratio,table,goal)
    return model,rank,table,observed,len(pairs),len(samples_index)


def literal(rows,chart):
    return [[(chart[row[t]]-chart[row[t-1]])*pow((chart[row[t-1]]-chart[row[t-2]])%P,-1,P)%P
             for t in range(4,len(row))] for row in rows]


def frozen_check(rows,plain,chart):
    text=literal(rows,chart)
    book={}
    for row,letters in zip(text[:7],plain[:7],strict=True):
        for code,letter in zip(row,letters,strict=True):
            assert book.setdefault(code,letter)==letter
    hits,unknown,wrong=0,0,0
    for codes,row in zip(text[7:],plain[7:],strict=True):
        for x,ch in zip(codes,row,strict=True):
            if x not in book:
                unknown+=1
            elif book[x]==ch:
                hits+=1
            else:
                wrong+=1
    return dict(correct=hits,unseen=unknown,wrong=wrong,codebook=sorted(book.items()))


def run(name,rows,plain,pins,time):
    model,rank,table,letters,gaps,observations=model_for(rows[:7],plain[:7],pins)
    manifest=sha(str(model.proto).encode())
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=time
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    solver.parameters.random_seed=114400
    logfile=HERE/f"{name}.log"
    with logfile.open("w",encoding="utf-8") as log:
        def write(entry):
            log.write(entry+"\n")
            if "Starting search" in entry:
                log.flush()
                print(name,entry.strip(),flush=True)
        solver.log_callback=write
        status=solver.solve(model)
    out=dict(status=solver.status_name(status),wall=solver.wall_time,conflicts=solver.num_conflicts,
             branches=solver.num_branches,model_sha256=manifest,observations=observations,gaps=gaps,
             pins=sorted(pins.items()),limit=time,log_sha256=sha(logfile.read_bytes()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        q=[solver.value(x) for x in rank]
        out.update(chart=q,chart_sha256=sha(bytes(q)),reserve=frozen_check(rows,plain,q),
                   complete_table=[letters[solver.value(t)] for t in table])
    print(name,out["status"],out["wall"],out.get("reserve",{}).get("correct"),flush=True)
    return out


def main():
    corpus=json.loads(CORPUS.read_bytes())
    full=[corpus["full"][n] for n in corpus["names"]]
    assert sum(map(len,full))==1036
    prior=json.loads(PRIOR.read_bytes())
    plant=prior["plants"]["ratio"]
    rows=plant["rows"]
    known=plant["truth"]["plaintext"]
    chart=plant["chart"]
    base,step=chart[0],pow((chart[1]-chart[0])%P,-1,P)
    truth=[(x-base)*step%P for x in chart]
    assert literal(rows,truth)==plant["truth"]["codes"]
    output={}
    tests=(("fixed",83,15),("eight-withheld",75,35),("blind",0,90))
    for name,n,time in tests:
        output[name]=run(name,rows,known,{i:truth[i] for i in range(n)},time)
    frozen=output["blind"]
    gate=(frozen.get("chart")==truth and frozen["reserve"]["correct"]==sum(map(len,known[7:])))
    if gate:
        for name,case in prior["sources"].items():
            family,lang,mode=name.split("-")
            if family!="ratio":
                continue
            read=read_book(ROOT/BOOKS[lang],mode)
            for i,variant in enumerate(case["witnesses"]):
                plain=[read[s:s+len(r)-4] for s,r in zip(variant["starts"],full,strict=True)]
                output[f"{name}-{i}"]=run(f"{name}-{i}",full,plain,{},90)
    dependencies=[CORPUS,PRIOR,Path(__file__),ROOT/"experiments/relative_rank_feedback/audit.py",
                  *(ROOT/file for file in BOOKS.values())]
    summary=dict(gate=gate,cases=output,truth_sha256=sha(bytes(truth)),
                 hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in dependencies})
    (HERE/"result.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
