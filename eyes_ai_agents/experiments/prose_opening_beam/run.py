import array
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
FILES = [ROOT/"data/corpus.json", D.parent/"formulaic_source/holmes.normalized.txt",
         D.parent/"english_grimm_source/raw_2591.txt", D.parent/"letter_blind_enum/ops.bin"]
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def make_model(text):
    alphabet = " abcdefghijklmnopqrstuvwxyz"
    counts = [array.array("I", [0])*(n*27) for n in (1,27,729,19683)]
    ctx = 0
    for c in text.strip():
        p = alphabet.index(c)
        for level, row in enumerate(counts):
            row[27*(ctx % 27**level)+p] += 1
        ctx = (27*ctx+p)%19683
    probs = [1/27]*27
    for level, row in enumerate(counts):
        q = []
        for j in range(27**level):
            freq = row[j*27:j*27+27]
            base = 27*j%len(probs)
            total = sum(freq)+10
            q.extend((f+10*probs[base+p])/total for p,f in enumerate(freq))
        probs = q
    assert sys.byteorder == "little" and array.array("i").itemsize == 4
    return array.array("i", [round(1000*math.log(x)) for x in probs])


def main():
    raw,holmes,book,ops = [f.read_bytes() for f in FILES]
    corp = json.loads(raw)
    lengths = [len(corp["full"][k])-1 for k in corp["names"]]
    assert sum(lengths)==1027
    text = " ".join(re.findall("[a-z]+", re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",book.decode("utf-8-sig"))[1].lower()))
    lm = make_model(holmes.decode())
    result = dict(hashes={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in [*FILES,D/"gate.cpp",D/"run.py",D/"PLAN.md"]}, model=sha(lm.tobytes()), cases=[])
    with tempfile.TemporaryDirectory(dir=Path.home()/"AppData/Local/Temp/opencode") as tmp:
        d = Path(tmp)
        def native(exe,*args):
            return subprocess.check_output(["docker","run","--rm","--cpus=2","--mount",f"type=bind,source={d},target=/w","-w","/w","--entrypoint",exe,IMAGE,*args],text=True,timeout=1800)
        (d/"gate.cpp").write_bytes((D/"gate.cpp").read_bytes())
        (d/"lm.bin").write_bytes(lm.tobytes())
        native("g++","-O3","gate.cpp","-o","gate")
        for case,seed in enumerate((118301,118302)):
            rng=random.Random(seed)
            deck=rng.sample(range(83),83)
            B= list(range(82,-1,-2))+list(range(1,82,2)) if not case else [pow((i+37)%83,81,83) for i in range(83)]
            x=B if not case else [pow(i,81,83) for i in range(83)]
            assert any(ops[i:i+83]==bytes(x) for i in range(0,len(ops),83))
            offsets=[text.index(" ",rng.randrange(len(text)//10,len(text)*9//10))+1 for n in lengths]
            rows=[list(text[o:o+n]) for n,o in zip(lengths,offsets)]
            for i in (1,2): rows[i][:24]=rows[0][:24]
            for i in (4,5,6,7,8): rows[i][:5]=rows[3][:5]
            for i in (6,7,8): rows[i][:9]=rows[4][:9]
            for i in (7,8): rows[i][:20]=rows[6][:20]
            plains=[[" abcdefghijklmnopqrstuvwxyz".index(c) for c in r] for r in rows]
            cipher=[]
            for plain in plains:
                perm=deck.copy()
                out=[]
                for p in plain:
                    out.append(perm[p])
                    perm=perm[37:]+perm[:37] if p else [perm[i] for i in B]
                cipher.append(out)
            rec=dict(seed=seed,offsets=offsets,deck_sha=sha(bytes(deck)),trigger_sha=sha(bytes(B)),cipher_sha=sha(b"".join(map(bytes,cipher))),counts=[])
            for relabel in (False,True):
                names=random.Random(82103).sample(range(83),83) if relabel else list(range(83))
                ct=[names[p] for p in cipher[0][:80]]
                (d/"input").write_text(" ".join(map(str,[80,37,*ct,*plains[0][:80],*B])))
                counts=[list(map(int,line.split())) for line in native("/w/gate","input","1000000","witness").splitlines()]
                depth,k,_=counts[-1]
                if k!=1000000: raise RuntimeError("No certificate; pooled search required")
                buf=(d/"witness").read_bytes()
                assert len(buf)==k*depth
                # Lexicographically increasing fixed-length records imply distinct paths.
                view=memoryview(buf)
                assert all(buf[i-depth:i]<buf[i:i+depth] for i in range(depth,len(buf),depth))
                rec["counts"].append(counts)
                if not relabel: rec.update(depth=depth,witness_sha=sha(buf))
                else: assert rec["witness_sha"]==sha(buf) and counts==rec["counts"][0]
                # Independent scalar replay using literal order and a partial root deck.
                for idx in random.Random(81017).sample(range(k),500):
                    word=view[idx*depth:(idx+1)*depth]
                    mapping={};inv={};perm=list(range(83));ctx=tc=cost=truecost=0;diff=False
                    for t,p in enumerate(word):
                        y=perm[p]; c=ct[t]; v=plains[0][t]
                        assert mapping.setdefault(y,c)==c and inv.setdefault(c,y)==y
                        cost+=lm[ctx*27+p];truecost+=lm[tc*27+v];diff |= p!=v
                        assert not diff or cost>truecost
                        ctx=(27*ctx+p)%19683;tc=(27*tc+v)%19683
                        perm=perm[37:]+perm[:37] if p else [perm[i] for i in B]
                    assert diff
                print(seed,relabel,depth,k,flush=True)
            result["cases"].append(rec)
    (D/"result.json").write_text(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
