"""Exact Caboose source joins and algebraic screening of frozen source witnesses."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
import html
import json
from pathlib import Path
from random import Random
import re
import unicodedata

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES={
    "en_grimm":"experiments/english_grimm_source/raw_2591.txt",
    "fi_grimm":"experiments/lumikki_rank_source/raw_collection.txt",
    "bible":"experiments/formulaic_source/bible.normalized.txt",
    "holmes":"experiments/formulaic_source/holmes.normalized.txt",
    "game":"experiments/book_source/resources/common.csv",
}
P=83


def normalize(text,mode):
    s=unicodedata.normalize("NFC",text.casefold())
    if mode=="letters":
        return "".join(c for c in s if c.isalpha())
    return " ".join("".join(c if c.isalpha() else " " for c in s).split())


def source(name):
    p=ROOT/FILES[name]
    if name=="game":
        with p.open(encoding="utf-8-sig",newline="") as f:
            rd=csv.reader(f)
            col=next(rd).index("en")
            entries={r[0]:re.sub(r"<[^>]*>","",html.unescape(r[col]).replace(r"\n"," "))
                     for r in rd if r and ("book" in r[0].lower() or "tablet" in r[0].lower())}
        assert len(entries)==63
        return entries
    raw=p.read_text(encoding="utf-8-sig")
    if name.endswith("_grimm"):
        raw=re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",raw)[1]
    return {name:raw}


def offsets(gap,panel):
    if panel=="E2":
        return (45-2,80-2),list(range(24))
    return (40-2,70-2),[k+2*(k>=gap) for k in range(24)]


def candidates(text,length,base,relative):
    x=np.frombuffer(text.encode("utf-32-le"),dtype="<u4")
    count=len(x)-length+1
    if count<=0:
        return []
    starts=np.arange(count,dtype=np.int32)
    a,b=base
    for i in relative:
        starts=starts[x[starts+a+i]==x[starts+b+i]]
        if not len(starts):
            break
    return starts.tolist()


def screen(fields,lengths,gap):
    word={n:defaultdict(list) for n in lengths}
    count={n:0 for n in lengths}
    for label,text in fields.items():
        for n,length in lengths.items():
            base,relative=offsets(gap,n)
            starts=candidates(text,length,base,relative)
            count[n]+=len(starts)
            for s in starts:
                chars="".join(text[s+base[0]+i] for i in relative)
                word[n][chars].append((label,s))
    common=sorted(word["W1"].keys()&word["E2"].keys())
    pair_count=sum(len(word["W1"][key])*len(word["E2"][key]) for key in common)
    witnesses=[]
    for k in common[:20]:
        witnesses.append(dict(sequence=k,starts={n:word[n][k][0] for n in lengths}))
    return dict(counts=count,common_sequences=len(common),compatible_pairs=pair_count,
                examples=witnesses)


def control(lengths,gap):
    rng=Random(50900+gap)
    chars="abcdefghijklmnopqrstuvw"
    code=rng.choices(chars,k=24)
    fields={}
    for n,length in lengths.items():
        text=rng.choices(chars,k=length)
        base,relative=offsets(gap,n)
        for b in base:
            for i,c in zip(relative,code,strict=True):
                text[b+i]=c
        fields[n]="".join(text)
    r=screen(fields,lengths,gap)
    assert r["compatible_pairs"]>=1
    return r


def eliminate(rows,passages):
    alphabet=sorted(set("".join(passages.values())))
    mapping={c:i for i,c in enumerate(alphabet)}
    m=3*P
    basis={}
    projected=[]
    for n,eyes in rows.items():
        text=passages[n]
        assert len(eyes)-2==len(text)
        for t,c in enumerate(text,2):
            row=np.zeros(m+len(alphabet),np.int64)
            row[eyes[t]]=1
            row[P+eyes[t-1]]=-1
            row[2*P+eyes[t-2]]=-1
            row[m+mapping[c]]=-1
            row%=P
            for i,rule in sorted(basis.items()):
                if row[i]:
                    row=(row-row[i]*rule)%P
            idx=np.flatnonzero(row[:m])
            if len(idx):
                i=int(idx[0])
                basis[i]=row*pow(int(row[i]),-1,P)%P
            else:
                projected.append(row[m:].copy())
    # Row-span test for a unit difference on character codes.
    p={}
    for row in projected:
        a=row.copy()
        for i,r in sorted(p.items()):
            if a[i]:
                a=(a-a[i]*r)%P
        idx=np.flatnonzero(a)
        if len(idx):
            i=int(idx[0])
            p[i]=a*pow(int(a[i]),-1,P)%P
    forced=[]
    for i in range(len(alphabet)):
        for j in range(i+1,len(alphabet)):
            r=np.zeros(len(alphabet),np.int64)
            r[i]=1
            r[j]=P-1
            for k,v in sorted(p.items()):
                if r[k]:
                    r=(r-r[k]*v)%P
            if not np.any(r):
                forced.append(alphabet[i]+alphabet[j])
    return dict(table_rank=len(basis),projected_rank=len(p),symbols=len(alphabet),
                forced=forced)


def main():
    data=ROOT/"data/corpus.json"
    prior=ROOT/"experiments/formulaic_source/result.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    lengths={n:len(rows[n])-2 for n in ("W1","E2")}
    result={}
    for name in FILES:
        fields=source(name)
        for mode in ("letters","spaces"):
            pool={n:normalize(s,mode) for n,s in fields.items()}
            for gap in (11,12):
                r=screen(pool,lengths,gap)
                result[f"{name}_{mode}_{gap}"]=r
                print(name,mode,gap,r["counts"],r["compatible_pairs"],flush=True)
    fixed={}
    old=json.loads(prior.read_bytes())["sources"]
    for n,r in old.items():
        passages={panel:text[1:] for panel,text in r["selected_passages"].items()}
        fixed[n]=eliminate(rows,passages)
        print(n,"fixed",fixed[n]["table_rank"],fixed[n]["projected_rank"],
              len(fixed[n]["forced"]),flush=True)
    files=(data,prior,HERE/"PLAN.md",Path(__file__),*(ROOT/p for p in FILES.values()))
    payload=dict(source_scan=result,fixed=fixed,plants={g:control(lengths,g) for g in (11,12)},
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
