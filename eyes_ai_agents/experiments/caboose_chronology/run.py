"""Exact same-hub replay and minimal repairs of the frozen Caboose ties."""
from collections import defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COPIES=(("E2",45),("E2",80),("W1",40),("W1",70))


def ties(gap, independent):
    groups=[]
    def site(i,k):
        n,start=COPIES[i]
        return (str(i),k) if independent else (n,start+k)
    for k in range(24):
        groups.append([site(i,k+2*(i>=2 and k>=gap)) for i in range(4)])
    groups.extend([[site(2,k),site(3,k)] for k in (gap,gap+1)])
    return groups


def chronology(rows):
    forced=[]
    forbid=[]
    for name, (start, eyes) in rows.items():
        last={}
        for i,value in enumerate(eyes,start):
            at=(name,i)
            prev=last.get(value)
            if prev is None:
                forbid.extend((at,(name,j),"first") for j in range(start+1,i))
            else:
                forced.append((at,(name,prev+1)))
                forbid.extend((at,(name,j),"repeat") for j in range(prev+2,i))
            last[value]=i
    return forced,forbid


def judge(rows, rules, groups, mask, same=None):
    forced,forbid=rules
    graph=defaultdict(list)
    parent={ (name,i):(name,i) for name,(start,eyes) in rows.items()
             for i in range(start,start+len(eyes))}
    def root(a):
        while a!=parent[a]:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    def tie(a,b,reason):
        u,v=root(a),root(b)
        if u!=v:
            parent[u]=v
            graph[a].append((b,reason))
            graph[b].append((a,reason))
    for a,b in forced:
        tie(a,b,None)
    for j,group in enumerate(groups):
        if mask>>j&1:
            for b in group[1:]:
                tie(group[0],b,j)
    if same is True:
        tie(groups[-2][0],groups[-1][0],None)
    extra=[(groups[-2][0],groups[-1][0],"distinct gap heads")] if same is False else []
    for a,b,reason in [*extra,*forbid]:
        if root(a)!=root(b):
            continue
        queue=deque([a])
        back={a:None}
        while b not in back:
            x=queue.popleft()
            for y,tag in graph[x]:
                if y not in back:
                    back[y]=(x,tag)
                    queue.append(y)
        chain=[]
        while b!=a:
            x,tag=back[b]
            chain.append((x,b,tag))
            b=x
        return dict(status="UNSAT",reason=reason,chain=chain[::-1])
    panels=defaultdict(set)
    for p in parent:
        panels[root(p)].add(p[0])
    occupied=defaultdict(set)
    index={}
    for group,names in sorted(panels.items(),key=lambda item:(-len(item[1]),item[0])):
        unavailable=set().union(*(occupied[n] for n in names))
        color=next(i for i in range(82) if i not in unavailable)
        index[group]=color
        for name in names:
            occupied[name].add(color)
    return dict(status="SAT",heads={p:index[root(p)] for p in parent})


def replay(rows, code):
    width=1+max(code.values())
    assert width<=82
    initial={}
    for name,(start,eyes) in rows.items():
        deck=list(range(width+1))
        values={}
        labels={}
        for i,eye in enumerate(eyes,start):
            h=code[name,i]
            card=deck[h]
            assert values.setdefault(card,eye)==eye
            assert labels.setdefault(eye,card)==card
            deck[h],deck[-1]=deck[-1],deck[h]
        rest=iter(x for x in range(83) if x not in labels)
        initial[name]=[values[k] if k in values else next(rest) for k in range(width+1)]
        deck=initial[name].copy()
        for i,eye in enumerate(eyes,start):
            h=code[name,i]
            deck[h],deck[-1]=deck[-1],deck[h]
            assert deck[-1]==eye
    return initial


def serial(rows, verdict):
    if verdict["status"]=="SAT":
        h=verdict["heads"]
        decks=replay(rows,h)
        return dict(status="SAT",width=1+max(h.values()),decks=decks,
                    heads={n:[h[n,i] for i in range(s,s+len(a))] for n,(s,a) in rows.items()})
    return verdict


def repair(rows,rules,groups,same,original):
    full=(1<<len(groups))-1
    pending={full}
    tried=set()
    count=0
    for size in range(len(groups)+1):
        winners=[]
        children=set()
        for mask in sorted(pending):
            if count>=50000:
                return dict(status="UNKNOWN",checks=count)
            if mask in tried:
                continue
            tried.add(mask)
            res=original if mask==full else judge(rows,rules,groups,mask,same)
            count+=1
            if res["status"]=="SAT":
                winners.append(dict(dropped=[i for i in range(len(groups)) if not mask>>i&1],
                                    witness=serial(rows,res)))
            else:
                for a,b,tag in res["chain"]:
                    if tag is not None:
                        children.add(mask^(1<<tag))
        if winners:
            return dict(status="COMPLETE",minimum=size,checks=count,winners=winners)
        if not children:
            return dict(status="UNSAT_WITHOUT_TIES",checks=count)
        pending=children


def plant():
    rng=Random(49801)
    heads=[0,1,0,2,3,1,0,3,2,3,0,1]*3
    rows={}
    for n in ("A","B"):
        deck=rng.sample(range(83),5)
        eyes=[]
        for h in heads:
            deck[h],deck[-1]=deck[-1],deck[h]
            eyes.append(deck[-1])
        rows[n]=(0,eyes)
    rules=chronology(rows)
    groups=[[("A",i),("B",i)] for i in range(len(heads))]
    good=judge(rows,rules,groups,(1<<len(groups))-1)
    serial(rows,good)
    assert good["status"]=="SAT"
    groups.append([("A",1),("A",2)])
    bad=judge(rows,rules,groups,(1<<len(groups))-1)
    assert bad["status"]=="UNSAT"


def main():
    source=ROOT/"data/corpus.json"
    body=json.loads(source.read_bytes())["full"]
    assert sum(map(len,body.values()))==1036
    plant()
    records=[]
    for gap in (11,12):
        for mode in ("local","raw0","raw1"):
            rows=({str(i):(0,body[n][s:s+24+2*(n=="W1")])
                   for i,(n,s) in enumerate(COPIES)} if mode=="local" else
                  {n:(int(mode[-1]),body[n][int(mode[-1]):]) for n in ("E2","W1")})
            rules=chronology(rows)
            groups=ties(gap,mode=="local")
            baseline=serial(rows,judge(rows,rules,groups,0))
            for same in (False,True):
                mask=(1<<len(groups))-1
                result=judge(rows,rules,groups,mask,same)
                record=dict(gap=gap,mode=mode,same=same,baseline=baseline,
                            result=serial(rows,result))
                if mode!="local" and result["status"]=="UNSAT":
                    record["repairs"]=repair(rows,rules,groups,same,result)
                records.append(record)
                r=record.get("repairs",{})
                print(gap,mode,same,result["status"],r.get("minimum"),r.get("checks"),
                      len(r.get("winners",[])),flush=True)
    paths=(source,HERE/"PLAN.md",Path(__file__))
    result=dict(records=records,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main()
