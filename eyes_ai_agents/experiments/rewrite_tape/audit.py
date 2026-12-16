"""Literal small tape enumeration, exact all-key recheck, and control replay."""

from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import subprocess

from run import CORPUS, HERE, atlas, packed, sha, tool


def exact(word, update,size):
    sites = [0]
    direction = 1
    for i in range(1,len(word)):
        direction *= -1 if i>1 and word[i]==update[word[i-2]] else 1
        sites.append((sites[-1]+direction)%size)
    reads = [[] for _ in range(size)]
    for site, letter in zip(sites,word):
        reads[site].append(letter)
    if any(update[x]!=y for letters in reads for x,y in zip(letters,letters[1:])):
        return False
    initial = [letters[0] if letters else None for letters in reads]
    unknown = [set(range(len(update))) for _ in range(size)]
    for i,(site,next_site) in enumerate(zip(sites,sites[1:])):
        other = (2*site-next_site)%size
        if initial[other]==word[i+1]:
            return False
        unknown[other].discard(word[i+1])
        if initial[other] is None and not unknown[other]:
            return False
        initial[site]=update[word[i]]
    return True


def brute():
    checked = 0
    for size,update in product((3,4),permutations(range(3))):
        reachable = set()
        for root in product(range(3),repeat=size):
            for steps in product((-1,1),repeat=3):
                state = list(root)
                word = [state[0]]
                site = 0
                reachable.add(tuple(word))
                for d in (1,*steps):
                    if state[(site+d)%size]==state[(site-d)%size]:
                        break
                    state[site]=update[state[site]]
                    site=(site+d)%size
                    word.append(state[site])
                    reachable.add(tuple(word))
        for n in range(1,6):
            for word in product(range(3),repeat=n):
                assert exact(word,update,size)==(word in reachable)
                checked += 1
    return checked


def replay(plant):
    update = plant["update"]
    reverse = {v:i for i,v in enumerate(update)}
    reserve = 0
    for panel,(word,initial,moves) in enumerate(zip(plant["rows"],plant["tapes"],plant["moves"])):
        assert exact(word,update,83)
        state = initial[:]
        site = 0
        assert state[site]==word[0]
        for i,n in enumerate(word[1:],1):
            direction, = [d for d in (-1,1) if state[(site+d)%83]==n]
            assert direction==moves[i-1]
            state[site]=update[state[site]]
            site=(site+direction)%83
            if panel>=7:
                reserve += 1
        for direction in reversed(moves):
            site=(site-direction)%83
            state[site]=reverse[state[site]]
        assert state==initial and site==0
    return reserve


def main():
    raw = json.loads((HERE/"result.json").read_bytes())
    asserts = dict(corpus=CORPUS,source=HERE/"run.py",scanner=HERE/"scan.cpp",binary=HERE/"scan")
    assert all(raw[f"{k}_sha256"]==sha(path) for k,path in asserts.items())
    names = json.loads(CORPUS.read_bytes())["full"]
    rows = list(names.values())
    assert sum(map(len,rows))==1036
    for name,(a,b) in {"W2":(20,24),"E3":(26,30),"W3":(25,29)}.items():
        x,y,z,y2,w = names[name][a:b+1]
        assert y==y2 and len({x,y,z,w})==4
        assert raw["static"][name]==[[a,b],[a,b]]
    tiny = brute()
    batch = []
    reserves = []
    for p in raw["plants"]:
        seed = str(p["seed"])
        assert [r["update"] for r in raw["records"][seed]["distinct"]]==[p["update"]]
        batch.append((seed,p["rows"][:7]))
        reserves.append(replay(p))
    assert reserves==[232,232]
    labels = raw["controls"]
    renamed = [[labels[x] for x in row] for row in rows]
    for name,data in (("eyes",rows),("renamed",renamed)):
        for start in (0,1):
            tag = f"{name}_{start}"
            batch.append((tag,[row[start:] for row in data]))
            assert raw["records"][tag]["descriptions"]==0
    charts,_ = atlas()
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","check.cpp","-o","check"],
                   timeout=90,check=True)
    run = subprocess.run(tool("/out/check"),input=packed(batch,charts),capture_output=True,
                         check=True,text=True,timeout=420)
    totals = list(map(int,run.stdout.split()))
    assert totals==[raw["records"][name]["descriptions"] for name,_ in batch]
    result = dict(status="PASS", tiny_words=tiny, descriptions=raw["budget"]*len(batch),
                  reserved_moves=reserves, script_sha256=sha(Path(__file__)), checker_sha256=sha(HERE/"check.cpp"),
                  result_sha256=sha(HERE/"result.json"),
                  planted_keys={p["seed"]:sha256(bytes(p["update"])).hexdigest()
                                for p in raw["plants"]})
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
