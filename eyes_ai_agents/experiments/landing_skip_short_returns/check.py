import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def support(left,right,flags,translated):
    span = {}

    def subtract(a,b,mul=1):
        out = dict(a)
        for k,v in b.items():
            out[k] = (out.get(k,0)-mul*v)%P
        return {k:v%P for k,v in out.items() if v%P}

    def reduce(form):
        for column,row in span.items():
            if column in form:
                form = subtract(form,row,form[column])
        return form

    def add(form):
        reduced = reduce(form)
        if reduced:
            c = min(reduced)
            inv = pow(reduced[c]%P,-1,P)
            span[c] = {k:v*inv%P for k,v in reduced.items()}

    used = []
    for i in range(2,len(left)):
        w,v = tuple(left[i-2:i+1]),tuple(right[i-2:i+1])
        values = []
        for a,b,c in [w,v]:
            skip = (a,b,c) in flags
            chord = {c:42 if skip else 1,a:-42 if skip else -1} if a!=c else {}
            values.append(chord)
            if skip:
                add({a:1,b:-2,c:1})
        if values[0]:
            used.append(values[0])
        add(subtract(*values))
    gaps = []
    for (a,b),(c,d) in itertools.pairwise(zip(left,right,strict=True)):
        form = Counter([a,d])
        form.subtract([b,c])
        clean = {k:v%P for k,v in form.items() if v%P}
        gaps.append(clean)
        if translated:
            add(clean)
    if any(not reduce({a:1,b:82}) for a,b in itertools.combinations(sorted(set(left)|set(right)),2)):
        return "rank_collision",False
    if not translated and any(not reduce(d) for d in gaps):
        return "translation_forced",False
    if any(not reduce(subtract(a,b,2)) or not reduce(subtract(b,a,2))
           for a,b in itertools.combinations(used,2)):
        return "doubling",False
    return "survives",len(used)==2 and not reduce(subtract(used[0],used[1],-1))


def main():
    path = HERE/"result.json"
    report = read(path)
    for rel,digest in report["hashes"].items():
        assert sha(ROOT/rel)==digest
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    corpus = read(ROOT/"data/corpus.json")["full"]
    geometry = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]
    mode_data = read(HERE.parent/"landing_skip_sparse_modes/result.json")["cases"]
    trials = []
    for rows,case,shape,m in zip([s["rows"] for s in sources]+[corpus],report["cases"],geometry,mode_data,strict=True):
        assert m["available"]==case["available"]
        flags = [tuple(x) for x in m["available"]]
        ids = {w:i for i,w in enumerate(flags)}
        expected = []
        for w in shape["windows"]:
            pa,a,b = w["cells"][0]
            pb,c,d = w["cells"][1]
            for i,j in itertools.combinations(range(b-a),2):
                if 3<=j-i<=7 and rows[pa][a+i]==rows[pa][a+j] and rows[pb][c+i]==rows[pb][c+j]:
                    expected.append((w["policy"],[i,j],[[pa,a+i,a+j+1],[pb,c+i,c+j+1]]))
        assert expected==[(e["window"],e["relative"],e["cells"]) for e in case["entries"]]
        tested = 0
        for e in case["entries"]:
            p,a,b = e["cells"][0]
            r,c,d = e["cells"][1]
            x,y = rows[p][a:b],rows[r][c:d]
            scope = sorted({ids[word] for row in (x,y) for i in range(2,len(row))
                            if (word:=tuple(row[i-2:i+1])) in ids})
            assert scope==e["flags"]
            for translated,c in enumerate(e["cases"]):
                counts = Counter()
                accepted = []
                for bit in itertools.product((0,1),repeat=len(scope)):
                    on = [i for i,v in zip(scope,bit,strict=True) if v]
                    state,opposite = support(x,y,{flags[i] for i in on},translated)
                    counts[state] += 1
                    if state=="survives":
                        accepted.append(dict(on=on,opposite=opposite))
                    tested += 1
                assert dict(counts)==c["counts"] and accepted==c["accepted"]
        trials.append(tested)
    h1 = next(e for e in report["cases"][-1]["entries"] if e["window"]==0 and e["relative"]==[8,11])
    assert h1["cases"][0]["accepted"]==[dict(on=[49,94],opposite=True),dict(on=[26,107],opposite=True)]
    audit = dict(status="PASS",checks=trials,result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
