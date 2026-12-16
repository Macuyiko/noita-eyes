"""Recompute selected full scans by extending forward from every start."""

from collections import Counter
import json
from pathlib import Path

from run import CORPUS,HERE,P,sha


def coordinates(value):
    first,tail=divmod(value,25)
    second,third=divmod(tail,5)
    return first,second,third


def put(seq,axis):
    keep=[i for i in range(3) if i!=axis]
    return [tuple(coordinates(x)[i] for i in keep) for x in seq]


def bijective(a,b):
    return len(set(zip(a,b)))==len(set(a))==len(set(b))


def scan(raw,axis):
    converted=[put(row,axis) for row in raw]
    recorded=[]
    best=(-1,0,0,0,0,0)
    spans=[set(),set(),set()]
    bins=[0,0,0]
    for i,a in enumerate(converted):
        for j in range(i,len(converted)):
            b=converted[j]
            endings={}
            for start_a in range(len(a)-15):
                for start_b in range(start_a+16 if i==j else 0,len(b)-15):
                    limit=min(len(a)-start_a,len(b)-start_b)
                    if i==j:
                        limit=min(limit,start_b-start_a)
                    forward={}
                    reverse={}
                    for t in range(limit):
                        x,y=a[start_a+t],b[start_b+t]
                        if forward.setdefault(x,y)!=y or reverse.setdefault(y,x)!=x:
                            break
                        n=t+1
                        if n>=16:
                            endings.setdefault((start_a+n,start_b+n),(start_a,start_b))
            for (stop_a,stop_b),(start_a,start_b) in endings.items():
                part_a,part_b=a[start_a:stop_a],b[start_b:stop_b]
                if part_a==part_b:
                    continue
                if bijective(raw[i][start_a:stop_a],raw[j][start_b:stop_b]):
                    continue
                n=stop_a-start_a
                r=n-len(set(part_a))
                candidate=(r,n,-i,-start_a,-j,-start_b)
                best=max(best,candidate)
                if r>=3:
                    recorded.append((i,start_a,j,start_b,n,r))
                for index,threshold in enumerate((3,5,7)):
                    if r>=threshold:
                        bins[index]+=1
                        spans[index].update((i,t) for t in range(start_a,stop_a))
                        spans[index].update((j,t) for t in range(start_b,stop_b))
    r,n,i,a,j,b=best
    result=dict(repeated=r,length=n,window=[-i,-a,-j,-b,n],
                coverage=list(map(len,spans)),suffix_counts=bins)
    return result,recorded


def verify_book(rows,expected):
    motifs=[]
    for axis,case in enumerate(expected):
        values,windows=scan(rows,axis)
        assert values==case
        motifs.append(windows)
    return motifs


def main():
    result=json.loads((HERE/"result.json").read_bytes())
    pinned={"corpus":CORPUS,"source":HERE/"run.py","scanner":HERE/"scan.cpp","binary":HERE/"scan"}
    assert all(result[f"{name}_sha256"]==sha(path) for name,path in pinned.items())
    book=json.loads(CORPUS.read_bytes())["full"]
    raw=list(book.values())
    assert sum(map(len,raw))==1036 and result["thresholds"]==[3,5,7]
    assert result["min_length"]==16
    evidence=verify_book(raw,result["eyes"])
    assert evidence==[[(3,49,8,36,16,3)],[],[]]
    for plant in result["plants"]:
        rows=plant["rows"]
        verify_book(rows,plant["result"])
        a,i,b,j,l=plant["location"]
        tested=plant["result"][plant["axis"]]
        p,s,q,t,n=tested["window"]
        assert a==p and b==q and s<=i<i+l<=s+n and j-t==i-s
        assert l>=47 and not bijective(rows[a][i:i+l],rows[b][j:j+l])
    frequencies=Counter(x for row in raw for x in row)
    control_summary={}
    for name,permutations in result["labels"].items():
        cases=result["controls"][name]
        assert len(permutations)==len(cases)==64
        for labels in permutations:
            assert sorted(labels)==list(range(P))
            if name=="histogram":
                assert all(frequencies[x]==frequencies[y] for x,y in enumerate(labels))
        # Check a preassigned index using the literal less efficient scan.
        labels=permutations[0]
        verify_book([[labels[x] for x in row] for row in raw],cases[0])
        r=result["eyes"][0]["repeated"]
        control_summary[name]=dict(first_more=sum(x[0]["repeated"]>r for x in cases),
                                   first_tied=sum(x[0]["repeated"]==r for x in cases),
                                   best_any_axis=max(a["repeated"] for x in cases for a in x))
    summary=dict(status="PASS",full_literal_audits=15,qualifying_eyes=evidence,
                 controls=control_summary,result_sha256=sha(HERE/"result.json"),
                 audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
