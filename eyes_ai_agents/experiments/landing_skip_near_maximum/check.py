import collections
import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
runner = runpy.run_path(str(HERE/"run.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def independent_books():
    # Each of the two 38-vertex paths has maximum independent sets
    # of size 19. Compress each of the 18 mandatory separating gaps.
    half = [tuple(x+i for i,x in enumerate(positions))
            for positions in itertools.combinations(range(2,22),19)]
    books = []
    for first,second in itertools.product(half,repeat=2):
        exponents = (0,41,*first,*(x+41 for x in second))
        book = tuple(sorted(pow(2,x,83) for x in exponents))
        assert len(set(book))==40 and not set(book)&{2*x%83 for x in book}
        books.append(book)
    return sorted(books)


def check_support(books):
    rng = random.Random(943)
    mask, support, rotate = (runner[k] for k in ("mask","triple_support","shift"))
    checked = 0
    for _ in range(1200):
        code = set(rng.choice(books))
        double = {2*u%83 for u in code}
        domains = [rng.sample(range(83),rng.randint(1,8)) for _ in range(3)]
        exact = [set() for _ in range(3)]
        for a,b,c in itertools.product(*domains):
            if len({a,b,c})==3 and ((c-a)%83 in code or (
                (b-a)%83 in code and (c-b)%83==(b-a)%83)):
                for bucket,value in zip(exact,(a,b,c),strict=True):
                    bucket.add(value)
        flags = [mask(code),mask(double)]
        rotations = [[rotate(x,k) for k in range(83)] for x in flags]
        result = support(*(mask(d) for d in domains),*rotations)
        # Singleton all-different removals may be deferred one sweep.
        assert all(mask(s)&m==mask(s) for s,m in zip(exact,result,strict=True))
        checked += 1
    return checked


def audit():
    path = HERE/"result.json"
    report = read(path)
    for rel,digest in report["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    all_books = independent_books()
    assert [list(book) for book in all_books]==report["books"]
    buckets = collections.Counter()
    shapes = set()
    for book in all_books:
        shape = min(tuple(sorted(k*u%83 for u in book)) for k in range(1,83))
        shapes.add(shape)
        buckets[sum(83-u in book for u in book)//2] += 1
    assert len(shapes)==20 and len(all_books)==400
    src = read(HERE/"sources.json")
    rows = [p["rows"] for p in src]+[read(runner["CORPUS"])["full"]]
    totals = []
    for i,(case,dataset) in enumerate(zip(report["cases"],rows,strict=True)):
        assert len(case["statuses"])==400 and sum(map(len,dataset.values()))==1036
        assert all(o["status"]=="survives" for o in case["statuses"])
        if i<2:
            p = src[i]
            key = p["ring"]
            assert sha(bytes(key))==report["key_hashes"][i]
            assert key[:2]==[17,36] and tuple(p["book"]) in all_books
            q = {c:j for j,c in enumerate(key)}
            codes = set(p["book"])|{0}
            traces = {}
            for panel,row in dataset.items():
                output = []
                for a,b,c in zip(row[1:],row[2:],row[3:]):
                    a,b,c = q[a],q[b],q[c]
                    normal,half = (c-a)%83,(b-a)%83
                    choices = {normal} | ({half} if (c-b)%83==half else set())
                    assert len(choices&codes)==1
                    output.append(next(iter(choices&codes)))
                traces[panel] = output
            assert sha(json.dumps(traces).encode())==p["inputs_sha256"]
        counts = [sum(o["domain_sizes"]) for o in case["statuses"]]
        assert all(o["domain_sizes"].count(1)==2 for o in case["statuses"])
        totals.append(dict(min_slots=min(counts),max_slots=max(counts),fixed_labels=2,survivors=400))
    result = dict(status="PASS", proof_books=len(all_books), scale_shapes=len(shapes),
                  normalized_books_by_antipodal_pairs=dict(sorted(buckets.items())),
                  support_checks=check_support(all_books), cases=totals,
                  result_sha256=sha(path.read_bytes()), checker_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(result)


if __name__=="__main__":
    audit()
