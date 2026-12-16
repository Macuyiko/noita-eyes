import hashlib
import itertools
import json
import random
import runpy
import subprocess
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    path = HERE/name
    data = path.read_bytes()
    return data, json.loads(data)


def inverse(positions, a, s, head):
    target = (a-head) % N
    return {c: ((target if p == head else head if p == target else p)+s)%N for c,p in positions.items()}


def physical(key, rows, root):
    a,s,k = key
    answer = []
    for row in rows:
        pos = {value:i for i,value in enumerate(root)}
        decoded = []
        for c in row:
            i = pos[c]
            if i >= k:
                break
            decoded.append(i)
            pos = inverse(pos, a,s,i)
            assert pos[c] >= k
        answer.append(decoded)
    return answer


def scalar(rows, a, s, k):
    pre = [[set() for _ in range(N)] for _ in range(2)]
    for p,h in itertools.product(range(N),range(k)):
        j = (a-h)%N
        target = (j if p==h else h if p==j else p)
        pre[int(p==h)][(target+s)%N].add(p)
    common = [set(range(N)) for _ in range(N)]
    for row in rows:
        last = {c:i for i,c in enumerate(row)}
        for c,stop in last.items():
            domain = set(range(k))
            for t in range(stop-1,-1,-1):
                if len(domain)==N and row[t]!=c:
                    continue
                domain = set().union(*(pre[int(row[t]==c)][p] for p in domain))
                if not domain:
                    return 0
            common[c] &= domain
    if not all(common):
        return 1
    owner = {}
    for c in sorted(range(N),key=lambda i:len(common[i])):
        used = set()
        def search(x):
            for p in common[x]-used:
                if p in used:
                    continue
                used.add(p)
                if p not in owner or search(owner[p]):
                    owner[p] = x
                    return True
            return False
        if not search(c):
            return 2
    return 3


def paired_reference(rows, jobs, cmd):
    form = lambda r: " ".join(map(str,r))+"\n"
    source = "".join(form([len(row),*row]) for row in rows)+"".join(form(key) for key in jobs)
    result = subprocess.run(cmd("/out/reference"),input=source,text=True,
                            capture_output=True,check=True,timeout=90)
    return list(map(int,result.stdout.split()))


def charts(mode):
    if mode==0:
        return [sorted(range(N),key=lambda c:c*a%N) for a in range(1,N)]
    return [sorted(range(N),key=lambda c:tuple(glyph[((c//25,c//5%5,c%5)[i])] for i in axis))
            for axis in itertools.permutations(range(3)) for glyph in itertools.permutations(range(5))]


def verify_grid(frame, row, mode, expected):
    count, sampled = 0, 0
    for chart, original in enumerate(charts(mode)):
        for cut in range(N):
            deck = original[-cut:]+original[:-cut] if cut else original
            minimum = max(3,1+max(deck.index(r[0]) for r in row))
            if minimum>41:
                continue
            count += 82*(84-2*minimum)
            # Recheck the whole ordinary scan, and a fixed sample of external cuts.
            if frame!="ordinary" and (11*chart+cut)%313:
                continue
            for s in range(1,N):
                for offset in range(2*minimum-1,N):
                    k = (offset+1)//2
                    a = (offset-s)%N
                    for r in row:
                        loc = {c:i for i,c in enumerate(deck)}
                        for c in r:
                            pos = loc[c]
                            if pos >= k:
                                break
                            loc = inverse(loc,a,s,pos)
                        else:
                            continue
                        break
                    else:
                        raise AssertionError((frame,mode,chart,a,s,cut,k))
                    sampled += 1
    assert count==expected["screened"]
    return sampled


def main():
    start, one = read("result.json")
    pairs, coupled = read("paired.json")
    fixed, structured = read("structured.json")
    raw = (ROOT/"data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    body = [r[1:] for r in rows]
    assert sum(map(len,rows))==1036
    assert one["corpus_sha256"]==structured["corpus_sha256"]==sha(raw)
    assert coupled["prior_sha256"]==sha(start)
    assert coupled["source_sha256"]==sha((HERE/"paired.py").read_bytes())
    assert coupled["native_sha256"]==sha((HERE/"paired.cpp").read_bytes())
    assert structured["source_sha256"]==sha((HERE/"structured.py").read_bytes())
    assert structured["native_sha256"]==sha((HERE/"structured.cpp").read_bytes())
    for file,digest in one["sources"].items():
        assert sha((HERE/file).read_bytes())==digest
    for frame in (rows,body):
        forks = defaultdict(set)
        for r in frame:
            for i,c in enumerate(r):
                forks[tuple(r[:i])].add(c)
        assert max(map(len,forks.values())) >= 3
    for p in one["plants"]:
        assert physical(p["key"],p["rows"],p["root"])==p["selectors"]
        assert scalar(p["rows"],*p["key"])==3
    ref = runpy.run_path(str(HERE/"run.py"))
    subprocess.run(ref["cmd"]("g++")+["-O3","-std=c++17","reference.cpp","-o","reference"],
                   check=True,timeout=90)
    rng = random.Random(1102)
    totals = {}
    for tag, data in (("ordinary",rows),("external",body),("ordinary37",rows),("external37",body)):
        table = one["tests"][tag]
        expected = []
        jobs, predicted = [], []
        for s in range(1,N):
            for a in range(N):
                k = 37 if tag.endswith("37") else ((a+s)%N+1)//2
                if k>=3 and 2*k-1 <= (a+s)%N:
                    expected.append([a,s,k])
        assert [r[:3] for r in table]==expected
        by_class = defaultdict(list)
        for row in table:
            by_class[row[-1]].append(row)
        samples = 0
        for entries in by_class.values():
            for a,s,k,status in rng.sample(entries,min(3,len(entries))):
                assert scalar(data,a,s,k)==status
                samples += 1
        case = coupled["cases"][tag]
        assert [x[:3] for x in case] == [r[:3] for r in table if r[2]>=5 and r[-1]==3]
        successes = [r for r in case if r[-1][-1]==2]
        for a,s,k,status in [r for r in case if r[-1][-1]!=2]+rng.sample(successes,2):
            pair = coupled["marked"][len(status)-1]
            jobs.append([a,s,k,*pair])
            predicted.append(status[-1])
        assert paired_reference(data,jobs,ref["cmd"])==predicted
        totals[tag] = dict(scalar_samples=samples, literal_pair_cases=len(jobs), surviving=len(successes))
        if tag.endswith("37"):
            modern = {(a,s):v for a,s,k,v in table}
            assert all(modern[(72-a)%N,83-s]==v for (a,s),v in modern.items())
        print(tag,totals[tag],flush=True)
    for p in structured["plants"]:
        mode = p["mode"]
        for root_mode,a,s,cut,k in p["reserve_exact"]:
            root = charts(mode)[root_mode]
            root = root[-cut:]+root[:-cut] if cut else root
            assert physical([a,s,k],p["rows"][-2:],root)==p["selectors"][-2:]
        assert p["reserve_exact"] == [p["key"]]
    review = {}
    for c in structured["tests"]:
        assert not c["keys"]
        data = rows if c["frame"]=="ordinary" else body
        n = verify_grid(c["frame"],data,c["mode"],c)
        review[c["frame"]+str(c["mode"])]=n
        print("structured",c["frame"],c["mode"],n,flush=True)
    report = dict(status="PASS", corpus_sha256=sha(raw), one_sha256=sha(start),
                  paired_sha256=sha(pairs), structured_sha256=sha(fixed),
                  source_sha256=sha(Path(__file__).read_bytes()),
                  reference_sha256=sha((HERE/"reference.cpp").read_bytes()), totals=totals, grid_audit=review)
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
