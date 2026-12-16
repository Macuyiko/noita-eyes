"""Independent exact join checks and cross-time-context identifiability audit."""
import gzip
import hashlib
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BOOKS={"en":"experiments/english_grimm_source/raw_2591.txt",
       "fi":"experiments/lumikki_rank_source/raw_collection.txt"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def book(name,spaces):
    lines=(ROOT/BOOKS[name]).read_text(encoding="utf-8-sig").splitlines()
    lo=next(i for i,l in enumerate(lines) if l.startswith("*** START OF THE PROJECT GUTENBERG EBOOK"))
    hi=next(i for i,l in enumerate(lines) if l.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"))
    whole=unicodedata.normalize("NFC","\n".join(lines[lo+1:hi]).casefold())
    boundary=" " if spaces else ""
    letters="".join(c if unicodedata.category(c).startswith("L") else boundary for c in whole)
    return " ".join(letters.split()) if spaces else letters


def gather(rows,memory,cut=1):
    panels=[]
    occurrence=defaultdict(list)
    outgoing=defaultdict(set)
    for p,row in enumerate(rows):
        positions=defaultdict(list)
        for i,k in enumerate(zip(*(row[d+cut:] for d in range(memory+1)))):
            positions[k].append(i)
            occurrence[k].append((p,i+memory+cut))
            outgoing[k[:-1]].add(k[-1])
        panels.append(positions)
    return panels, occurrence, outgoing


def finite_domains(panels,text,lengths,m):
    code=np.frombuffer(text.encode("utf-32-le"),dtype="<u4")
    original=[]
    for positions,n in zip(panels,lengths,strict=True):
        starts=np.arange(len(text)-(n-m-1)+1,dtype=np.int32)
        flags=np.ones(len(starts),dtype=np.bool_)
        for indices in positions.values():
            for q in indices[1:]:
                flags &= code[starts+q]==code[starts+indices[0]]
        original.append(starts[flags].tolist())
    return original


def join_exact(a,b,text,pa,pb):
    if len(a)>len(b):
        second,first=join_exact(b,a,text,pb,pa)
        return first,second
    def signature(i, offsets):
        return "".join(text[i+t] for t in offsets)
    small={signature(i,pa) for i in a}
    pairs=[(i,s) for i in b if (s:=signature(i,pb)) in small]
    valid={s for _,s in pairs}
    return [i for i in a if signature(i,pa) in valid],[i for i,_ in pairs]


def audit_zero(case,panels,text,lengths,m):
    domains=finite_domains(panels,text,lengths,m)
    assert list(map(len,domains))==case["original"]
    for a,b,old_a,old_b,new_a,new_b in case["reductions"]:
        assert [len(domains[a]),len(domains[b])]==[old_a,old_b]
        cross=sorted(set(panels[a]) & set(panels[b]))
        pa=[panels[a][k][0] for k in cross]
        pb=[panels[b][k][0] for k in cross]
        domains[a],domains[b]=join_exact(domains[a],domains[b],text,pa,pb)
        assert [len(domains[a]),len(domains[b])]==[new_a,new_b]
    assert case["after"]==list(map(len,domains)) and not all(domains)
    assert case["same_start_count"]==0 and not case["witnesses"]
    return len(case["reductions"])


def codebook(witness,panels,m,text):
    key=witness["key"]
    assert witness["key_sha256"]==sha(json.dumps(key,separators=(",",":")).encode())
    installed={tuple(prefix):dict(entries) for prefix,entries in key}
    alphabet=set(text)
    for ctx,d in installed.items():
        assert len(ctx)==m and ctx[-1] not in d
        assert set(d.values())==alphabet
    for starts,gloss in zip(witness["starts"],panels,strict=True):
        for cipher,pos in gloss.items():
            for i in pos:
                assert installed[cipher[:-1]][cipher[-1]]==text[starts+i]


def truth_compatible(starts,panels,text):
    by_key={}
    for base,index in zip(starts,panels,strict=True):
        for k,positions in index.items():
            for i in positions:
                char=text[base+i]
                assert by_key.setdefault(k,char)==char


def describe(rows,memory,cut=1):
    _,tokens,branches=gather(rows,memory,cut)
    repeated=[v for v in tokens.values() if len(v)>1]
    return dict(distinct=len(tokens),repeated=len(repeated),cross_time=sum(
        len({t for p,t in v})>1 for v in repeated),max_choices=max(map(len,branches.values())))


def main():
    result_file=HERE/"result.json"
    raw=result_file.read_bytes() if result_file.exists() else gzip.decompress((HERE/"result.json.gz").read_bytes())
    out=json.loads(raw)
    for path,digest in out["hashes"].items():
        assert sha((ROOT/path).read_bytes())==digest
    base=json.loads((ROOT/"data/corpus.json").read_bytes())
    rows=[base["full"][n] for n in base["names"]]
    assert rows==out["rows"] and out["names"]==base["names"] and sum(map(len,rows))==1036
    lengths=list(map(len,rows))
    structure={str(m):describe(rows,m) for m in range(1,5)}
    ordinary={str(m):describe(rows,m,0) for m in range(1,5)}
    assert structure["2"]["cross_time"]==0
    assert structure["2"]["max_choices"]+27<=82
    assert ordinary["2"]["cross_time"]==0 and ordinary["2"]["distinct"]==909
    assert ordinary["2"]["max_choices"]+27<=82
    reports=0
    book_cache={(language,mode):book(language,mode=="spaces") for language in BOOKS
                for mode in ("letters","spaces")}
    for name,case in out["cases"].items():
        m=case["memory"]
        if name.startswith("plant"):
            r=case["rows"]
            text=book_cache["en","spaces"]
        else:
            language,mode,_=name.split("-")
            r=rows
            text=book_cache[language,mode]
        panel,occurrences,choices=gather(r,m)
        assert list(map(len,r))==lengths
        assert case["repeats"]==[sum(len(i)-1 for i in p.values()) for p in panel]
        assert max(map(len,choices.values()))+len(set(text))<=82
        if name.startswith("plant"):
            truth_compatible(case["truth"],panel,text)
            assert case["witnesses"]
            if m==1:
                assert [w["starts"] for w in case["witnesses"]]==[case["truth"]]
            else:
                assert case["same_start_count"]>0
        elif case["status"]=="empty-domain":
            reports+=audit_zero(case,panel,text,lengths,m)
        else:
            assert structure[str(m)]["cross_time"]==0
            expected=len(text)-(max(lengths)-m-1)+1
            assert case["same_start_count"]==expected and case["status"]=="same-start-compatible"
            assert case["same_start_sha256"]==sha(np.arange(expected,dtype="<i4").tobytes())
            assert [w["starts"] for w in case["witnesses"]]==[[0]*9,[1]*9]
        for key in case["witnesses"]:
            codebook(key,panel,m,text)
    receipt=dict(status="PASS", result_sha256=sha(raw),audit_sha256=sha(Path(__file__).read_bytes()),
                 structure=structure,ordinary=ordinary,empty_domain_certificate_steps=reports,
                 witnesses=sum(len(x["witnesses"]) for x in out["cases"].values()))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__=="__main__":
    main()
