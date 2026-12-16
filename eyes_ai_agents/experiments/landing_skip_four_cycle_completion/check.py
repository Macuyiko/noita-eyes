import hashlib
import itertools
import json
from collections import Counter

from run import HERE, LABELS, POLICY, ROOT, adequate, anchored, inputs, observations, read, sha


def digest(values):
    return hashlib.sha256(bytes(values)).hexdigest()


def complete_book(serialized,rows,skips,ties):
    n = len(LABELS)
    book = [tuple(p[str(a)] for a in LABELS) if isinstance(p,dict) else tuple(p)
            for p in serialized]
    reverse = []
    distributions = []
    for p in book:
        assert sorted(p)==list(LABELS)
        reverse.append([p.index(a) for a in LABELS])
        visits = set()
        sizes = Counter()
        for a in LABELS:
            if a in visits:
                continue
            cycle = [a]
            while p[cycle[-1]]!=a:
                cycle.append(p[cycle[-1]])
            assert len(cycle) in (1,2,4) and not visits.intersection(cycle)
            visits.update(cycle)
            sizes[len(cycle)] += 1
        assert len(visits)==n
        distributions.append(sizes)
    lookup = {}
    for newest,older in itertools.permutations(LABELS,2):
        options = {}
        for k,p in enumerate(book):
            first = p[older]
            out = p[first] if first==newest else first
            assert out!=newest and out not in options
            inverse = reverse[k]
            last = inverse[out]
            assert (inverse[last] if last==newest else last)==older
            options[out] = k
        lookup[older,newest] = options
    decoded = {}
    by_panel = {}
    for panel,row in rows.items():
        rebuilt = row[:3].copy()
        codes = []
        for i in range(3,len(row)):
            a,b = rebuilt[-2:]
            code = lookup[a,b][row[i]]
            p = book[code]
            if p[a]==b:
                assert (panel,i) in skips
                rebuilt.append(p[b])
            else:
                assert (panel,i) not in skips
                rebuilt.append(p[a])
            decoded[panel,i] = code
            codes.append(code)
        assert rebuilt==row
        by_panel[panel] = codes
    assert sum(map(len,rows.values()))==1036 and len(decoded)==1009
    assert len(set(decoded.values()))==len(book)
    assert all(decoded[tuple(l)]==decoded[tuple(r)] for l,r in (tie["cells"] for tie in ties))
    return dict(maps=book,inputs=by_panel,book_sha256=digest(a for p in book for a in p),
                decoded_sha256=digest(decoded.values()),
                states_checked=n*(n-1)*len(book),fixed=sum(c[1] for c in distributions),
                transposition_codes=sum(c[2]>0 for c in distributions)),decoded


def verify_groups(colored,history,maps,extensions):
    for group,color in zip(colored["groups"],colored["assignment"],strict=True):
        assert all(maps[color][int(a)]==b for a,b in group.items())
    for cycle in history:
        assert any(all(p[a]==b for a,b in zip(cycle,cycle[1:]+cycle[:1])) for p in maps)
    for u,a in extensions["assignments"]:
        assert maps[u][a]==a


def verify_domains(spec,record):
    _,groups,rows,skips,_ = spec
    maps,owners,bits = anchored(groups,observations(rows,skips))
    paths = record["paths"]
    for cut in record["cuts"]:
        assert adequate(paths,cut,maps,owners,bits)
    for i,possible in enumerate(record["domains"]):
        actual = [d for d in LABELS if adequate(paths,[(i,d)],maps,owners,bits) is None]
        assert possible==actual
    assert adequate(paths,record["chosen"],maps,owners,bits) is None


def main():
    names = ("result.json","pack.json","color.json","fill.json","ambiguity.json")
    files = [HERE/p for p in names]
    artifacts = list(map(read,files))
    for i,record in enumerate(artifacts):
        base = HERE if i else ROOT
        assert all(sha(base/path)==value for path,value in record["hashes"].items())
    ties = read(POLICY)["retained"]
    results = []
    public = []
    for spec,path,pack,colored,filled,varied in zip(inputs(),
            *(record["cases"] for record in artifacts),strict=True):
        name,_,rows,skips,plant = spec
        assert name==path["name"]==pack["case"]==colored["name"]==filled["name"]==varied["name"]
        verify_domains(spec,path)
        if plant:
            expected,known = complete_book(plant["known"],rows,skips,ties)
            assert list(known.values())==plant["inputs"]
        generated = filled["cases"][-1]
        assert generated["status"]=="FULL" and varied["status"]=="DIFFERENT"
        primary,first = complete_book(generated["maps"],rows,skips,ties)
        alternative,second = complete_book(varied["maps"],rows,skips,ties)
        assert list(first.values())==generated["replay"]["inputs"]
        assert list(second.values())==varied["decoded"]
        verify_groups(colored,pack["runs"][-1]["history"],primary["maps"],colored["fixed"])
        l,r = [tuple(x["cell"]) for x in varied["witness"]]
        assert (first[l]==first[r]) != (second[l]==second[r])
        for cell,value in zip((l,r),varied["witness"],strict=True):
            assert (first[cell],second[cell]) == (value["old"],value["new"])
        receipt = dict(name=name,mode_skip=len(skips),cycles_added=len(pack["runs"][-1]["history"]),
                       stats=[{key:val for key,val in x.items() if key not in ("maps","inputs")}
                              for x in (primary,alternative)],witness=varied["witness"])
        if plant:
            receipt["source_sha256"] = digest(a for row in rows.values() for a in row)
            receipt["plant_book_sha256"] = expected["book_sha256"]
        else:
            public.append(dict(name=name,skip_cells=sorted(skips),
                               initial={name:row[:3] for name,row in rows.items()},
                               books=[primary,alternative],ambiguity=varied["witness"]))
        results.append(receipt)
        print(name,primary["fixed"],primary["transposition_codes"],varied["witness"],flush=True)
    witness = HERE/"witnesses.json"
    witness.write_text(json.dumps(dict(schema="landing-skip-order-four-witnesses-v1",
        coordinates="zero-based, header-inclusive, half-open",ciphertext_emissions=1009,
        books_by_mode=public),separators=(",",":")),encoding="utf-8")
    refs = (*files,witness,HERE/"check.py")
    (HERE/"audit.json").write_text(json.dumps(dict(status="PASS",cases=results,
        hashes={p.name:sha(p) for p in refs}),indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
