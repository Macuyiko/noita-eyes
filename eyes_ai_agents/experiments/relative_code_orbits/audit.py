"""Check physical lift traces, complete codebook witnesses, and learned clauses."""
import hashlib
import json
import sys
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
sys.path.insert(0,str(ROOT))
from experiments.relative_rank_feedback.audit import BOOKS,read_book


def sha(data):
    return hashlib.sha256(data).hexdigest()


def eval_cross(values):
    t=[(int(v!=P)*v+int(v==P),int(v!=P)) for v in values]
    def difference(i,j):
        return t[i][0]*t[j][1]-t[j][0]*t[i][1]
    a= difference(0,2)*difference(1,3)
    b= difference(0,3)*difference(1,2)
    return P if b%P==0 else a*pow(b,P-2,P)%P


def permute(x,shape):
    basis=(x,1,0,P)
    return eval_cross([basis[i] for i in shape])


def normalized_table(rows,text,mode,key,assignment):
    active=defaultdict(set)
    frames=defaultdict(dict)
    total=set()
    anchored={}
    for raw,plain in zip(rows,text,strict=True):
        assert len(raw)-4==len(plain)
        for t,letter in enumerate(plain,4):
            a,b,d=list(dict.fromkeys(raw[:t][::-1]))[:3]
            x=raw[t]
            if mode=="ratio":
                d=P
            if x in (a,b,d):
                c=0 if x==a else 1 if x==b else P
                assert anchored.setdefault(c,letter)==letter
                continue
            order=(x,b,a,d)
            original=tuple(sorted(order))
            total.add(original)
            shape=tuple(original.index(u) for u in order)
            assert key[permute(assignment[original],shape)]==letter
            active[original].add((shape,letter))
            a0,b0,d0=sorted((a,b,d))
            normalized=tuple(original.index(u) for u in (x,b0,a0,d0))
            code=permute(assignment[original],normalized)
            assert frames[a0,b0,d0].setdefault(x,(code,original))==(code,original)
    assert total==set(assignment)
    checked={g for g,v in active.items() if len(v)>1}
    link_count=0
    for group in frames.values():
        assert len({c for c,_ in group.values()})==len(group)
        if len(group)>1:
            checked.update(q for c,q in group.values())
            link_count+=len(group)*(len(group)-1)//2
    return checked,anchored,link_count


def check_trace(trace,equations,mode):
    seed=trace["anchor"]
    assert len(seed)==3 and len(set(seed))==3
    assert (P in seed)==(mode=="ratio") and (mode!="ratio" or seed[2]==P)
    q=dict(zip(seed,(0,1,P),strict=True))
    for quad,target,x,r in trace["steps"]:
        assert equations[tuple(quad)]==target and x not in q and r not in q.values()
        assert set(quad)-set(q)=={x}
        usable=[v for v in range(84) if v not in {q[y] for y in quad if y!=x}
                and eval_cross([v if y==x else q[y] for y in quad])==target]
        assert usable==[r]
        q[x]=r
    if trace["status"]=="conflict":
        kind,quad,target,*details=trace["reason"]
        assert equations[tuple(quad)]==target
        if kind=="equation":
            (actual,)=details
            assert eval_cross([q[x] for x in quad])==actual!=target
        else:
            assert kind=="collision"
            x,y,r=details
            assert x not in q and q[y]==r and y not in quad
            assert eval_cross([q[v] if v!=x else r for v in quad])==target
    else:
        assert trace["ranks"]==[list(obj) for obj in sorted(q.items())]
        for quad,value in equations.items():
            k=set(quad)&set(q)
            if len(k)==4:
                assert eval_cross([q[x] for x in quad])==value
            else:
                assert len(k)<=2
        assert trace["known"]==len(q)
        assert (trace["status"]=="complete")== (len(q)==(84 if mode=="ratio" else 83))


def contradiction(choices,anchor):
    ranks=dict(zip(anchor,(0,1,P),strict=True))
    for _ in range(len(choices)+1):
        progress=False
        for raw,code in choices:
            unknown=[x for x in raw if x not in ranks]
            if len(unknown)>1:
                continue
            if not unknown:
                if eval_cross([ranks[x] for x in raw])!=code:
                    return True
                continue
            (x,)=unknown
            valid=[rank for rank in range(84) if rank not in ranks.values() and
                   eval_cross([rank if t==x else ranks[t] for t in raw])==code]
            if not valid:
                return True
            assert len(valid)==1
            ranks[x]=valid[0]
            progress=True
        if not progress:
            return False
    return False


def main():
    frozen={name:(HERE/f"{name}.json").read_bytes() for name in ("result","lift","refinement")}
    first,lift,refine=(json.loads(frozen[n]) for n in ("result","lift","refinement"))
    for name,digest in first["hashes"].items():
        assert sha((ROOT/name).read_bytes())==digest
    assert first["gate"] and lift["parent_sha256"]==sha(frozen["result"])
    assert lift["code_sha256"]==sha((HERE/"lift.py").read_bytes())
    assert refine["code_sha256"]==sha((HERE/"refine.py").read_bytes())
    source_data=(ROOT/"experiments/chart_free_relative_source/result.json").read_bytes()
    assert sha(source_data)==refine["prior_sha256"]
    source=json.loads(source_data)
    trans=[permute(x,p) for p in permutations(range(4)) for x in range(2,83)]
    assert sha(bytes(trans))==first["transform_sha256"]
    buckets={tuple(sorted({permute(x,p) for p in permutations(range(4))})) for x in range(2,83)}
    group_sizes=Counter(map(len,buckets))
    assert group_sizes=={3:1,6:13}
    traced=0
    for name,case in first["results"].items():
        assert case["status"]=="SAT"
        p=name.split("-")
        mode=p[1] if p[0]=="plant" else p[0]
        if p[0]=="plant":
            f=source["plants"][mode]
            rows,facts,chart=f["rows"],f["truth"],f["chart"]
            text=facts["plaintext"]
            assert case["pinned"]
        else:
            rows=source["target"]
            profiles=source["sources"]["-".join(p[:3])]["witnesses"]
            assert case["starts"]==profiles[int(p[3])]["starts"]
            letters=read_book(ROOT/BOOKS[p[1]],p[2])
            text=[letters[s:s+len(r)-4] for s,r in zip(case["starts"],rows,strict=True)]
        meanings={int(x):l for x,l in case["key"].items()}
        assignment={tuple(g):v for g,v in case["canonical"]}
        assert sorted(meanings)==list(range(2,83)) and all(2<=x<83 for x in assignment.values())
        active,constants,links=normalized_table(rows,text,mode,meanings,assignment)
        assert len(active)==case["active_groups"] and len(assignment)==case["groups"]
        assert constants=={int(x):l for x,l in case["anchor_meanings"].items()} and links==case["links"]
        check_trace(lift["results"][name]["active"],{g:v for g,v in assignment.items() if g in active},mode)
        check_trace(lift["results"][name]["complete_assignment"],assignment,mode)
        traced+=2
        if p[0]=="plant":
            canon={g:eval_cross([chart[x] if x<P else P for x in g]) for g in assignment}
            true_key={x:facts["meaning"][(x if mode=="projective" else P-x)-1] for x in range(2,83)}
            normalized_table(rows,text,mode,true_key,canon)
            trace=lift["results"][name]["generating"]
            check_trace(trace,canon,mode)
            assert trace["status"]=="complete"
            traced+=1
    truth=source["plants"]["ratio"]["chart"]
    learned=refine["plant"]["cuts"]
    orders=set()
    for clash in learned:
        clause=[(tuple(g),v) for g,v in clash["cut"]]
        orders.add(tuple(clause))
        assert contradiction(clause,clash["trace"]["anchor"])
        assert any(eval_cross([truth[x] if x<P else P for x in q])!=v for q,v in clause)
    assert len(orders)==len(learned)
    audit=dict(status="PASS",payloads={k:sha(b) for k,b in frozen.items()},
               audit_sha256=sha(Path(__file__).read_bytes()),orbit_sizes=dict(group_sizes),
               checked_traces=traced,checked_cuts=len(learned),cases=len(first["results"]))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__=="__main__":
    main()
