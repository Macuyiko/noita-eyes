import json
import random
import runpy
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=83


def position(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask ^= bit


def access(rows, jobs, iterations, mode, helper):
    format_row=lambda row:" ".join(map(str,row))+"\n"
    source="".join(format_row([len(r),*r]) for r in rows)+format_row([iterations,mode])
    source+="".join(format_row(j) for j in jobs)
    result=subprocess.run(helper["cmd"]("/out/heads_reference"),input=source,text=True,
                          capture_output=True,check=True,timeout=150)
    return result.stdout.splitlines()


def literal_gaps(row, domains, offset, stride):
    sorted_heads=[list(position(domains[i][c])) for i,c in enumerate(row)]
    # Enumerate actual legal heads then record the projection on one other card.
    unknown=[]
    for live in sorted_heads:
        before=[]
        for x in range(N):
            targets=set()
            for h in live:
                if h==x:
                    continue
                partner=(offset-h)%N
                targets.add(((h if partner==x else x)+stride)%N if partner==x else (x+stride)%N)
            before.append(targets)
        unknown.append(before)
    past={}
    found=[]
    for end,c in enumerate(row):
        if c not in past:
            past[c]=end
            continue
        start=past[c]
        past[c]=end
        arrivals={(offset-head+stride)%N for head in sorted_heads[start]}
        states={x:(0,0) for x in arrivals}
        for tick in range(start+1,end):
            admitted=domains[tick][c]
            next_states={}
            for x,(minimum,availability) in states.items():
                if not (admitted>>x)&1:
                    continue
                normal=(x+stride)%N
                for y in unknown[tick][x]:
                    # A held card can't change its backing location without a hit.
                    is_passive=y!=normal
                    bound=minimum+is_passive
                    union=availability|((1<<tick) if is_passive else 0)
                    prev=next_states.get(y,(1000,0))
                    next_states[y]=(min(bound,prev[0]),union|prev[1])
            states=next_states
        final=[states[j] for j in sorted_heads[end] if j in states]
        assert final
        minimum=min(t[0] for t in final)
        if not minimum:
            continue
        any_live=0
        for _,eligible in final:
            any_live|=eligible
        found.append(dict(label=c,start=start,end=end,min=minimum,times=list(position(any_live))))
    return found


def hall(demand):
    owner={}
    for i, item in enumerate(demand):
        for _ in range(item["min"]):
            seen=set()
            relevant=set()

            def move(index):
                relevant.add(index)
                for t in demand[index]["times"]:
                    if t in seen:
                        continue
                    seen.add(t)
                    if t not in owner or move(owner[t]):
                        owner[t]=index
                        return True
                return False

            if not move(i):
                core=[demand[j] for j in sorted(relevant)]
                sum_=sum(v["min"] for v in core)
                times={t for v in core for t in v["times"]}
                assert len(times)<sum_
                return dict(gaps=core,time_slots=sorted(times),required=sum_)
    return None


def main():
    helper=runpy.run_path(str(HERE/"run.py"))
    sha=helper["sha"]
    names=["result.json","paired.json","shared_heads.json","passive_gaps.json"]
    packets=[(HERE/n).read_bytes() for n in names]
    old,pairs,shared,after=map(json.loads,packets)
    assert shared["base_sha256"]==sha(packets[0])
    assert shared["pairs_sha256"]==sha(packets[1])
    assert after["shared_heads_sha256"]==sha(packets[2])
    assert shared["source_sha256"]==sha((HERE/"shared_heads.py").read_bytes())
    assert shared["code_sha256"]==sha((HERE/"shared_heads.cpp").read_bytes())
    assert all(sha((HERE/name).read_bytes())==value for name,value in after["compiler_sources"].items())
    raw=(ROOT/"data/corpus.json").read_bytes()
    assert sha(raw)==old["corpus_sha256"]==shared["corpus_sha256"]==after["corpus_sha256"]
    panels=json.loads(raw)["full"]
    assert sum(map(len,panels.values()))==1036
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","heads_reference.cpp",
                                          "-o","heads_reference"],check=True,timeout=90)
    for p in old["plants"]:
        trial=access(p["rows"],[p["key"]],shared["passes"],0,helper)
        assert int(trial[0])>0
    rng=random.Random(1103)
    audit={}
    for tag,values in shared["results"].items():
        assert [row[:3] for row in values]==[row[:3] for row in pairs["cases"][tag] if row[-1][-1]==2]
        assert [row[:3] for row in values if row[-1]>0]==[row[:3] for row in after["results"][tag]]
        ordinary=tag.startswith("ordinary")
        rows=list(panels.values()) if ordinary else [r[1:] for r in panels.values()]
        strata=defaultdict(list)
        for case in values:
            strata[case[-1]].append(case)
        selected=[]
        for status, cases in strata.items():
            selected.extend(cases if tag.endswith("37") and status<0 else rng.sample(cases,min(len(cases),2)))
        expected=[v[-1] for v in selected]
        verdict=list(map(int,access(rows,[v[:3] for v in selected],shared["passes"],0,helper)))
        assert verdict==expected
        certificates=[]
        for a,s,k,status,_,_ in after["results"][tag]:
            if status==1:
                continue
            assert status==-100
            out=iter(access(rows,[[a,s,k]],shared["passes"],1,helper))
            assert int(next(out))>0
            for name,row in zip(panels,rows,strict=True):
                dom=[]
                for _ in row:
                    packed=list(map(int,next(out).split()))
                    assert len(packed)==166
                    dom.append([p+(q<<64) for p,q in zip(packed[::2],packed[1::2],strict=True)])
                cut=hall(literal_gaps(row,dom,a,s))
                if cut:
                    assert ordinary
                    certificates.append(dict(key=[a,s,k],panel=name,**cut))
                    break
            else:
                raise AssertionError("No physical Hall contradiction in the reported case")
        audit[tag]=dict(checked_literal_heads=len(selected),
                        shared_verdicts=dict(Counter(v[-1] for v in values)),
                        passive_survivors=sum(v[3]==1 for v in after["results"][tag]),cuts=certificates)
        print(tag,audit[tag]["checked_literal_heads"],audit[tag]["passive_survivors"],
              [(c["key"],c["panel"],c["required"],len(c["time_slots"])) for c in certificates],flush=True)
    result=dict(status="PASS",corpus_sha256=sha(raw),inputs={n:sha(p) for n,p in zip(names,packets,strict=True)},
                source_sha256=sha((HERE/"heads_reference.cpp").read_bytes()),
                audit_sha256=sha(Path(__file__).read_bytes()),results=audit,
                coordinates="Hall cuts use raw zero-based header-inclusive time; endpoints named start and end")
    (HERE/"head_audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
