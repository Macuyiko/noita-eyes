"""Check lexical fits using literal card replay and a separate dictionary scan."""

import hashlib
import json
import re
from collections import Counter
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOOK = HERE.parent/"english_grimm_source/raw_2591.txt"
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def vocabulary():
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    cover = [i for i,l in enumerate(lines) if l.startswith(("*** START OF THE PROJECT GUTENBERG EBOOK",
                                                         "*** END OF THE PROJECT GUTENBERG EBOOK"))]
    assert len(cover) == 2
    words = Counter()
    for line in lines[cover[0]+1:cover[1]]:
        words.update(re.findall("[a-z]+",line.lower()))
    order = sorted(words,key=lambda w:(-words[w],w))
    return [tuple(ord(c)-96 for c in word) for word in order]


def read(mode):
    raw = (HERE/f"{mode}.json").read_bytes()
    content = json.loads(raw)
    for path,value in content["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == value
    return content,sha(raw)


def decode(q,row,stride,rule,max_head):
    n = len(rule)
    chart = {c:i for i,c in enumerate(q)}
    after = {p:i for i,p in enumerate(rule)}
    recovered = []
    for c in row:
        i = chart[c]
        if i > max_head:
            break
        recovered.append(i)
        chart = {x:after[v] if i==0 else (v-stride)%n for x,v in chart.items()}
    return recovered


def stands(tape,words):
    stream = bytes(tape).split(b"\0")
    for part in stream[:-1]:
        if tuple(part) not in words:
            return False
    tail = tuple(stream[-1])
    return not tail or any(x[:len(tail)] == tail for x in words)


def all_tiny(result):
    tested = 0
    for small in result["tiny"]:
        raw,v,n = small["input"],small["trigger"],len(small["trigger"])
        words = set(map(tuple,small["words"]))
        by_deck = []
        for deck in permutations(range(n)):
            if all(stands(decode(deck,row,small["stride"],v,n-1),words) for row in raw.values()):
                by_deck.append(list(deck))
            tested += 1
        assert sorted(by_deck) == sorted(small["keys"])
    return tested


def verify_fit(content,lex,plant):
    fixture = content["fixture"]
    fit = content["outcome"]
    s,g = fixture["stride"],fixture["trigger"]
    assert sorted(g) == list(range(P))
    train = fit["fitted"]
    held = ("W4","E5")
    assert set(train) == set(fixture["rows"])-set(held)
    checked = 0
    if plant:
        q = fixture["chart"]
        true = {p:decode(q,row,s,g,26) for p,row in fixture["rows"].items()}
        assert true == fixture["tapes"]
        assert all(stands(row,lex) for row in true.values())
        assert all("".join(" " if x == 0 else chr(96+x) for x in row) == fixture["sources"][p] for p,row in true.items())
        assert all(h not in (g[:27] if h==0 else [(j+s)%P for j in range(27)]) for h in range(27))
        checked = sum(map(len,true.values()))
    if found := fit["outcome"]:
        q = found["deck"]
        assert sorted(q) == list(range(P))
        tapes = {p:decode(q,row,s,g,26) for p,row in fixture["rows"].items()}
        for p in train:
            assert len(tapes[p]) == len(fixture["rows"][p]) and stands(tapes[p],lex)
        for p in held:
            assert tapes[p] == found["reserve"][p]
            assert found["reserve_lexical"][p] == (len(tapes[p]) == len(fixture["rows"][p]) and stands(tapes[p],lex))
        if plant:
            assert fit["exact"] == (q == fixture["chart"] and tapes == fixture["tapes"])
    else:
        assert not fit["exact"]
    return checked


def verify_crib(crib,plant,words):
    fixture,fit = plant["fixture"],plant["outcome"]
    q = fixture["chart"]
    stride,trigger = fixture["stride"],fixture["trigger"]
    inputs = fixture["tapes"]["E1"]
    raw = fixture["rows"]
    updates = {c:i for i,c in enumerate(trigger)}
    previous = []
    for attempt in crib["attempts"]:
        left = attempt["words"]
        bound = inputs.index(0)
        for _ in range(left-1):
            bound = inputs.index(0,bound+1)
        assert bound+1 == attempt["efirst_body_length"]
        state = {r:i for i,r in enumerate(q)}
        revealed = {}
        for c,h in zip(raw["E1"][:bound+1],inputs[:bound+1],strict=True):
            assert state[c] == h
            revealed[c] = q.index(c)
            state = {x:updates[v] if h==0 else (v-stride)%P for x,v in state.items()}
        assert sorted(revealed.items()) == list(map(tuple,attempt["pins"]))
        candidate = attempt["candidate"]
        if candidate:
            assert all(candidate[i] == c for c,i in revealed.items())
            decoded = {p:decode(candidate,r,stride,trigger,26) for p,r in raw.items()}
            assert all(len(decoded[p]) == len(raw[p]) and stands(decoded[p],words) for p in fit["fitted"])
            assert attempt["reserve"] == {p:decoded[p] for p in ("W4","E5")}
            assert attempt["passed"] == (candidate == q and decoded == fixture["tapes"])
        else:
            assert not attempt["passed"]
        previous.append(left)
    assert previous == [1,2,4,8][:len(previous)]
    assert not any(t["passed"] for t in crib["attempts"][:-1])
    return len(previous)


def main():
    ordered = vocabulary()
    vocab_hash = sha(json.dumps(ordered).encode())
    words = set(ordered)
    manifest = {}
    data = {}
    for kind in ("tiny","plant0","plant1"):
        data[kind],manifest[kind] = read(kind)
    test = all_tiny(data["tiny"])
    control = sum(verify_fit(data[n],words,True) for n in ("plant0","plant1"))
    advanced = all(data[n]["outcome"]["exact"] for n in ("plant0","plant1"))
    if advanced:
        for name in ("eyes-mon","eyes-inv"):
            data[name],manifest[name] = read(name)
            verify_fit(data[name],words,False)
    else:
        assert not any((HERE/f"{p}.json").exists() for p in ("eyes-mon","eyes-inv"))
    assert all(r["vocabulary_sha256"]==vocab_hash and r["vocabulary"]==len(words) for r in data.values())
    crib_checks = 0
    for i in ("0","1"):
        crib,manifest[f"crib{i}"] = read("crib"+i)
        crib_checks += verify_crib(crib,data["plant"+i],words)
    result = dict(status="PASS",records=manifest,code_sha256=sha(Path(__file__).read_bytes()),
                  lexicon=len(words),deck_oracles=test,physical_control_cells=control,gate=advanced,
                  crib_checks=crib_checks)
    (HERE/"audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(result,flush=True)


if __name__ == "__main__":
    main()
