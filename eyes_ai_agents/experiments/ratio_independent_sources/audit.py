"""Direct start enumeration and physical control replay, independent of bitsets."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
BOOKS = {"en":"experiments/english_grimm_source/raw_2591.txt",
         "fi":"experiments/lumikki_rank_source/raw_collection.txt"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(path,norm):
    raw = (ROOT/path).read_text(encoding="utf-8-sig")
    covers = list(re.finditer(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",raw))
    start,end = covers
    body = unicodedata.normalize("NFC",raw[start.end():end.start()].casefold())
    if norm == "letters":
        return "".join(c for c in body if c.isalpha())
    return " ".join("".join(c if c.isalpha() else " " for c in body).split())


def signatures(raw,q):
    out = {}
    for j,(a,b,c) in enumerate(zip(raw[2:],raw[3:],raw[4:])):
        if a == c:
            out[j] = P-1
        elif min(q[a],q[b],q[c]) >= 0:
            d = (q[b]-q[a])%P
            out[j] = (q[c]-q[b])*pow(d,P-2,P)%P
    return out


@njit
def literal(text, count, equalities):
    match = np.zeros((count+7)//8,np.uint8)
    total = 0
    for i in range(count):
        valid = True
        for a,b in equalities:
            if text[i+a] != text[i+b]:
                valid = False
                break
        if valid:
            match[i//8] |= np.uint8(1 << (i%8))
            total += 1
    return total,match


@njit(parallel=True)
def all_domains(text,lengths,equalities,split):
    counts = np.empty(len(lengths),np.int64)
    padded = np.empty((len(lengths),(len(text)+8)//8),np.uint8)
    for k in prange(len(lengths)):
        row,mask = literal(text,len(text)-lengths[k]+1,equalities[split[k]:split[k+1]])
        counts[k] = row
        padded[k,:len(mask)] = mask
    return counts,padded


def screen(book,tests):
    text = np.array([ord(c) for c in book],np.uint32)
    dmax = max(len(r)-4 for r,*_ in tests)
    likely = [0]+[np.count_nonzero(text[:-d] == text[d:]) for d in range(1,dmax)]
    lengths,split,pairs = [],[0],[]
    for row,chart,report,planted in tests:
        by_code = {}
        determined = signatures(row,chart)
        for j,r in determined.items():
            by_code.setdefault(r,[]).append(j)
        # Use the last occurrence for each equality class rather than the first.
        eq = [(i,g[-1]) for g in by_code.values() for i in g[:-1]]
        pairs.extend(sorted(eq,key=lambda p:(likely[p[1]-p[0]],p)))
        split.append(len(pairs))
        lengths.append(len(row)-4)
        assert report["determined"] == len(determined) and report["constraints"] == len(eq)
    totals,packed = all_domains(text,np.array(lengths),np.array(pairs,np.int32).reshape(-1,2),np.array(split))
    opportunities = 0
    for j,(row,q,expected,planted) in enumerate(tests):
        legal = len(text)-len(row)+5
        assert legal == expected["legal"] and totals[j] == expected["retained"]
        bitset = packed[j,:(legal+7)//8]
        assert sha(bitset.tobytes()) == expected["sha256"]
        if planted is not None:
            assert (int(bitset[planted//8]) >> (planted%8)) & 1
        opportunities += legal
    return opportunities


def main():
    set_num_threads(16)
    raw = (HERE/"result.json").read_bytes()
    all_receipts = json.loads(raw)
    for path, digest in all_receipts["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [corpus["full"][n] for n in corpus["names"]]
    assert sum(map(len,rows)) == 1036 and corpus["names"] == all_receipts["names"]
    prior = json.loads((HERE.parent/"ratio_late_homophones/result.json").read_bytes())
    keys = [k["chart"] for k in prior["keys"]]
    assert len(keys) == 144
    tested = qualified = opportunity_count = replayed = 0
    for profile,report in all_receipts["target"].items():
        locale,mode = profile.split("-")
        book = source(BOOKS[locale],mode)
        assert len(book) == report["source_size"]
        tests = [(row,chart,result,None) for chart,case in zip(keys,report["domains"],strict=True)
                 for row,result in zip(rows,case,strict=True)]
        count = screen(book,tests)
        tested += len(tests)
        opportunity_count += count
        assert report["allows_all_panels"] == sum(all(d["retained"] for d in a) for a in report["domains"]) == 0
        assert report["empty"] == [sum(case[j]["retained"] == 0 for case in report["domains"]) for j in range(9)]
        qualified += sum(report["empty"])
        if profile in all_receipts["controls"]:
            fixture = all_receipts["controls"][profile]
            q = fixture["chart"]
            masked = fixture["partial"]
            assert sorted(q) == list(range(P))
            assert len(set(fixture["starts"])) == 9 and masked.count(-1) == 25
            assert all(x < 0 or x == y for x,y in zip(masked,q,strict=True))
            assert list(map(len,fixture["rows"])) == list(map(len,rows))
            checks = []
            for i,(row,offset) in enumerate(zip(fixture["rows"],fixture["starts"],strict=True)):
                codes = signatures(row,q)
                expected = book[offset:offset+len(row)-4]
                assert "".join(fixture["meaning"][codes[j]-1] for j in range(len(row)-4)) == expected
                assert all(a != b for a,b in zip(row,row[1:]))
                replayed += len(expected)
                for k in ("chart","partial"):
                    checks.append((row,fixture[k],fixture[k+"-domains"][i],offset))
            opportunity_count += screen(book,checks)
            tested += len(checks)
        print(profile,count,flush=True)
    payload = dict(status="PASS",result_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                   domains=tested,legal_offset_tests=opportunity_count,empty_target_domains=qualified,
                   physical_control_cells=replayed)
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(payload,flush=True)


if __name__ == "__main__":
    main()
