"""Calibrate lexical R3 recovery and gate the paired-rule Eyes test."""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from time import monotonic

from solver import Recovery

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
BOOK = HERE.parent/"english_grimm_source/raw_2591.txt"
TRIGGER_SOURCE = HERE.parent/"r3_nonaffine_warmup/run.py"
P = 83
ALPHABET = " abcdefghijklmnopqrstuvwxyz"
CAP = 100_000
SECONDS = 75


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_book():
    raw = BOOK.read_text(encoding="utf-8-sig")
    pieces = re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",raw)
    assert len(pieces) == 3
    return Counter(re.findall(r"[a-z]+",pieces[1].lower()))


def normalize_text(counter):
    return [tuple(ALPHABET.index(c) for c in token)
            for token in sorted(counter,key=lambda w:(-counter[w],w))]


def parse_heads(q,row,s,g):
    d = q.copy()
    tape = []
    for c in row:
        h = d.index(c)
        if h >= len(ALPHABET):
            break
        tape.append(h)
        d = d[s:]+d[:s] if h else [d[j] for j in g]
    return tape


def encode(q,tapes,s,g):
    result = {}
    for p,tape in tapes.items():
        d = q.copy()
        out = []
        for h in tape:
            out.append(d[h])
            d = d[s:]+d[:s] if h else [d[j] for j in g]
        result[p] = out
    return result


def rule(name,s):
    if name == "mongean":
        return list(range(82,-1,-2))+list(range(1,83,2))
    assert name == "inverse"
    return [pow((i+s)%P,P-2,P) for i in range(P)]


def build_control(lengths,counts,index):
    rng = random.Random(116500+index)
    vocab = list(counts)
    ranked = sorted(vocab,key=lambda w:(-counts[w],w))
    ordinary = [w for w in ranked[:900] if 2 <= len(w) <= 8]
    by_size = defaultdict(list)
    heads = defaultdict(lambda:defaultdict(list))
    for word in ordinary:
        by_size[len(word)].append(word)
        if len(word) >= 4:
            heads[word[:2]][word[2]].append(word)
    eligible = sorted(p for p,x in heads.items() if len(x)>=3)
    prefix = rng.choice(eligible)
    openers = [rng.choice(heads[prefix][c]) for c in rng.sample(sorted(heads[prefix]),3)]
    q = rng.sample(range(P),P)
    s = 37 if index == 0 else 31
    if index == 0:
        prefix_cards = rng.sample(range(1,P),len(ALPHABET))
        tail = list(set(range(P))-set(prefix_cards))
        rng.shuffle(tail)
        g = prefix_cards+tail
        kind = "arbitrary"
    else:
        g = rule("mongean",s)
        kind = "mongean"
    assert sorted(g) == list(range(P))
    groups = (("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5"))
    panel_words = {}
    for cluster,start in zip(groups,openers,strict=True):
        shared = [start]+rng.choices(ordinary,k=3)
        ending = rng.choices(ordinary,k=5)
        for j,p in enumerate(cluster):
            pair = shared.copy()
            if j == 1 or p in ("E2","E5"):
                x = pair[-1]
                choices = [w for w in by_size[len(x)] if w != x]
                pair[-1] = rng.choice(choices)
            middle = rng.choice(by_size[5 if p != "E5" else 6])
            panel_words[p] = pair+[middle]+ending+rng.choices(ordinary,k=60)
    sources = {p:" ".join(panel_words[p])[:lengths[p]] for p in lengths}
    tapes = {p:[ALPHABET.index(c) for c in word] for p,word in sources.items()}
    made = encode(q,tapes,s,g)
    assert all([len(r) for r in made.values()]) and all(
        a!=b for row in made.values() for a,b in zip(row,row[1:]))
    return dict(seed=116500+index,chart=q,stride=s,trigger=g,kind=kind,rows=made,tapes=tapes,sources=sources)


def child_check(row,legal,decode,q,s,g):
    d = list(q)
    word = []
    for c in row:
        head = d.index(c)
        if head == 0:
            if tuple(word) not in legal:
                return False
            word.clear()
        else:
            word.append(head)
        d = [d[j] for j in g] if not head else d[s:]+d[:s]
    return not word or any(w[:len(word)] == tuple(word) for w in legal)


def tiny():
    results = []
    for i in range(10):
        rng = random.Random(116510+i)
        n,s = 5,2
        g = rng.sample(range(n),n)
        q = rng.sample(range(n),n)
        vocab = [(1,),(2,),(1,2),(2,1),(3,2)]
        words = {name:[*rng.choice(vocab),0,*rng.choice(vocab),0,*rng.choice(vocab)]
                 for name in "AB"}
        raw = encode(q,words,s,g)
        if i%2:
            raw["B"][0] = (raw["B"][0]+1)%n
        oracle = [key for key in permutations(range(n))
                  if all(child_check(row,vocab,None,key,s,g) for row in raw.values())]
        model = Recovery(raw,s,g,vocab)
        found = list(model.search(10000,10,all_decks=True))
        assert not model.stop and sorted(tuple(v) for v in found) == oracle
        results.append(dict(input=raw,words=vocab,stride=s,trigger=g,keys=found))
    print("tiny key counts",[len(x["keys"]) for x in results],flush=True)
    return results


def trial(fixture,vocab):
    rows = fixture["rows"]
    fit = [p for p in rows if p not in ("W4","E5")]
    model = Recovery({p:rows[p] for p in fit},fixture["stride"],fixture["trigger"],vocab)
    start = monotonic()
    deck = next(model.search(CAP,SECONDS),None)
    diag = model.diagnostics()
    visited = monotonic()-start
    outcome = None
    if deck:
        tapes = {p:parse_heads(deck,rows[p],fixture["stride"],fixture["trigger"]) for p in rows}
        assert all(len(tapes[p]) == len(rows[p]) for p in fit)
        present = set(vocab)
        assert all(child_check(rows[p],present,None,deck,fixture["stride"],fixture["trigger"]) for p in fit)
        outcome = dict(deck=deck,reserve={p:tapes[p] for p in ("W4","E5")},
                       reserve_lexical={p:len(tapes[p]) == len(rows[p]) and child_check(
                           rows[p],present,None,deck,fixture["stride"],fixture["trigger"]) for p in ("W4","E5")})
    exact = deck is not None and fixture.get("chart") == deck and outcome["reserve"] == {
        p:fixture["tapes"][p] for p in ("W4","E5")}
    print(fixture["kind"],visited,diag,("complete training",outcome["reserve_lexical"]) if outcome else None,exact,flush=True)
    return dict(fitted=fit,diagnostics=diag,seconds=visited,outcome=outcome,exact=exact)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("tiny","plant0","plant1","eyes-mon","eyes-inv"))
    args = parser.parse_args()
    data = json.loads(CORPUS.read_bytes())
    lengths = {n:len(data["full"][n])-1 for n in data["names"]}
    assert sum(lengths.values()) == 1027
    counts = read_book()
    lex = normalize_text(counts)
    files = [CORPUS,BOOK,Path(__file__),HERE/"solver.py",HERE/"PLAN.md"]
    pairs = None
    fixture = None
    result = None
    if args.mode == "tiny":
        pairs = tiny()
    elif args.mode.startswith("plant"):
        fixture = build_control(lengths,counts,int(args.mode[-1]))
        result = trial(fixture,lex)
    else:
        choices = [HERE/"plant0.json",HERE/"plant1.json"]
        assert all(json.loads(p.read_bytes())["outcome"]["exact"] for p in choices)
        files += choices
        name,s = ("mongean",37) if args.mode.endswith("mon") else ("inverse",31)
        fixture = dict(kind=name,stride=s,trigger=rule(name,s),rows={p:data["full"][p][1:] for p in data["names"]})
        result = trial(fixture,lex)
    payload = dict(vocabulary=len(lex),vocabulary_sha256=sha(json.dumps(lex).encode()),tiny=pairs,fixture=fixture,
                   outcome=result,hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files})
    (HERE/f"{args.mode}.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
