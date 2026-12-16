"""Independent literal transforms and exact full-text starts via bitsets."""
import hashlib
import json
import re
import unicodedata
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
Q=83
BOOKS={"en":"experiments/english_grimm_source/raw_2591.txt",
       "fi":"experiments/lumikki_rank_source/raw_collection.txt"}
INV=[0]+[next(y for y in range(1,Q) if x*y%Q==1) for x in range(1,Q)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def chartset():
    policies=[list(range(Q))]
    policies.extend([[INV[(x-a)%Q] for x in range(Q)] for a in range(Q)])
    glyph=[tuple(int(c) for c in np.base_repr(x,base=5).zfill(3)) for x in range(Q)]
    for axis in permutations(range(3)):
        for weight in permutations(range(5)):
            pairs=sorted(tuple(weight[glyph[x][a]] for a in axis)+(x,) for x in range(Q))
            slot={record[-1]:n for n,record in enumerate(pairs)}
            policies.append([slot[j] for j in range(Q)])
    return list(dict.fromkeys(tuple((x-v[0])*INV[(v[1]-v[0])%Q]%Q for x in v) for v in policies))


def frames(rows,cut):
    panels=[]
    starts=[]
    for row in rows:
        prepared=[]
        for t in range(4,len(row)):
            history=list(dict.fromkeys(row[cut:t][::-1]))
            if len(history)>=3:
                prepared.append((*history[:3],row[t]))
        starts.append(len(row)-len(prepared))
        panels.append(prepared)
    return panels,starts


def solve_chart(frames,order,mode):
    result=[]
    for row in frames:
        selected=[]
        for a,b,d,x in row:
            a,b,d,x=(order[k] for k in (a,b,d,x))
            if mode=="ratio":
                code=(x-a)*INV[(a-b)%Q]%Q
            elif d==x:
                code=83
            else:
                top=(x-a)*INV[(x-d)%Q]%Q
                bottom=(b-a)*INV[(b-d)%Q]%Q
                code=top*INV[bottom]%Q
            selected.append(code)
        assert 0 not in selected
        result.append(selected)
    return result


def read_book(path,mode):
    lines=path.read_text(encoding="utf-8-sig").splitlines()
    starts=[j for j,line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK")]
    ends=[j for j,line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK")]
    left,=starts
    right,=ends
    source=unicodedata.normalize("NFC","\n".join(lines[left+1:right]).casefold())
    sep=" " if mode=="spaces" else ""
    text="".join(c if unicodedata.category(c).startswith("L") else sep for c in source)
    return " ".join(text.split()) if sep else text


def bitsets(text,length):
    code=np.frombuffer(text.encode("utf-32-le"),dtype="<u4")
    out={}
    for d in range(1,length):
        bits=np.packbits(code[d:]==code[:-d],bitorder="little")
        out[d]=int.from_bytes(bits.tobytes(),"little")
    return out


def allowed(text,decoded,constraints):
    seen=defaultdict(list)
    for i,x in enumerate(decoded):
        seen[x].append(i)
    full=(1<<(len(text)-len(decoded)+1))-1
    for times in seen.values():
        for a,b in zip(times,times[1:]):
            full &= constraints[b-a]>>a
            if not full:
                return 0
    return full


def identical_masks(rows,starts):
    def make(cut):
        seen=set()
        used=set()
        for p,(row,start) in enumerate(zip(rows,starts,strict=True)):
            for t in range(max(31,start+1),len(row)):
                signed=bytes(row[cut:t+1])
                if signed not in seen:
                    used.add((p,t))
                seen.add(signed)
        return used
    left=make(0)
    assert left==make(1)
    return left


def scores(codes,starts,mask):
    total=[Counter(),Counter()]
    for p,(code,start) in enumerate(zip(codes,starts,strict=True)):
        for i,(a,b) in enumerate(zip(code,code[1:]),start+1):
            if (p,i) in mask and a!=b:
                total[p>=7][a,b]+=1
    train,reserve=total
    return sum(n*(n-1)//2 for n in train.values()),sum(train[k]*n for k,n in reserve.items())


def main():
    buffer=(HERE/"result.json").read_bytes()
    quotient=(HERE/"quotient.json").read_bytes()
    initial,latest=json.loads(buffer),json.loads(quotient)
    assert not initial["gate"] and latest["gate"] and latest["original_sha256"]==sha(buffer)
    assert latest["producer_sha256"]==sha((HERE/"quotient.py").read_bytes())
    for file,checksum in initial["hashes"].items():
        assert sha((ROOT/file).read_bytes())==checksum
    corpus=json.loads((ROOT/"data/corpus.json").read_bytes())
    names=corpus["names"]
    rows=[corpus["full"][n] for n in names]
    assert rows==initial["target"] and sum(map(len,rows))==1036
    charts=chartset()
    assert len(charts)==initial["num_charts"]==443
    assert sha(bytes(x for chart in charts for x in chart))==initial["charts_sha256"]
    geometry=[frames(rows,c) for c in (0,1)]
    assert geometry[0]==geometry[1]
    encoded={(i,m):solve_chart(geometry[0][0],chart,m) for i,chart in enumerate(charts)
             for m in ("ratio","projective")}
    count=0
    for language,book in BOOKS.items():
        for mode in ("letters","spaces"):
            text=read_book(ROOT/book,mode)
            constraints=bitsets(text,max(map(len,rows)))
            corpus_records=initial["sources"][f"{language}-{mode}"]
            assert len(corpus_records)==1772
            seen=set()
            cache={}
            for record in corpus_records:
                i,m,c=record["key"]
                seen.add((i,m,c))
                ((p,n),)=record["local"]
                assert n==0
                token=(i,m,p)
                if token not in cache:
                    cache[token]=allowed(text,encoded[i,m][p],constraints)
                assert cache[token]==0
                count+=1
            assert seen=={(i,m,c) for i,m in encoded for c in (0,1)}
    actions={n:case["rows"] for n,case in initial["cases"].items()}
    actions["eyes"]=rows
    protected=json.loads((ROOT/"experiments/short_lag_resync_audit/controls.json").read_bytes())[:4]
    actions.update({f"control-{f['seed']}":[f["full"][n] for n in names] for f in protected})
    replays=0
    for name,case in latest["cases"].items():
        actual=actions[name]
        bank0,starts=frames(actual,0)
        assert (bank0,starts)==frames(actual,1)
        eligible=identical_masks(actual,starts)
        scanned=[]
        for i,chart in enumerate(charts):
            for m in ("ratio","projective"):
                decoded=solve_chart(bank0,chart,m)
                score,transfer=scores(decoded,starts,eligible)
                scanned.append(dict(key=[i,m,0],other_cut=1,score=score,transfer=transfer))
        scanned.sort(key=lambda e:(-e["score"],e["key"]))
        assert case["classes"]==len(scanned) and scanned[:16]==case["finalists"]
        assert case["ties"]==sum(s["score"]==scanned[0]["score"] for s in scanned)
        replays+=len(scanned)
        if name.startswith("plant"):
            truth=initial["cases"][name]["truth"]
            i,m,c=initial["cases"][name]["key"]
            assert sha(bytes(charts[i]))==truth["chart_sha256"]
            plain=read_book(ROOT/BOOKS["en"],"spaces")
            actual_codes=solve_chart(bank0,charts[i],m)
            assert actual_codes==truth["codes"]
            assert ["".join(truth["meaning"][x-1] for x in col) for col in actual_codes]==truth["plaintext"]
            assert [plain[x:x+len(r)] for x,r in zip(truth["source_starts"],actual_codes,strict=True)]==truth["plaintext"]
            _,common=Counter(truth["meaning"]).most_common(1)[0]
            assert common>=2 and min(Counter(truth["meaning"]).values())>=2
            assert initial["cases"][name]["source"]["solutions"]==[truth["source_starts"]]
            assert case["ties"]==1 and scanned[0]["key"][:2]==[i,m]
    out=dict(status="PASS", result_sha256=sha(buffer), quotient_sha256=sha(quotient),
             audit_sha256=sha(Path(__file__).read_bytes()), source_filters=count,replayed_rankings=replays)
    (HERE/"audit.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(out,flush=True)


if __name__=="__main__":
    main()
