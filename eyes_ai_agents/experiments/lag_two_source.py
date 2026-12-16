"""Use the three lag-two W3 events to recover source placements and shuffle ties."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from allomorph_transcribing import passes

here=Path(__file__).resolve().parent
source=here/"english_grimm_source/en_letters.txt"
corpus=here.parent/"data/corpus.json"
raw=json.loads(corpus.read_bytes())["full"]
def encode(text):
    return np.frombuffer(text.encode("ascii"),np.uint8).astype(np.int64)-97

def scan(text,ct):
    p=encode(text)
    assert min(p)>=0 and max(p)<26
    c=np.array(ct)
    n=len(c)
    count=len(p)-n+1
    starts=np.flatnonzero(c[:-2]==c[2:])
    assert len(starts)==3
    a,b,d=starts
    def equal(i,j):return p[i:i+count]==p[j:j+count]
    pair=equal(a,b)&equal(a+2,b+2)
    candidates=np.flatnonzero(pair&equal(a,d)&equal(a+2,d+2))
    after_shape=0
    good=[]
    for offset in candidates:
        word=p[offset:offset+n]
        mids=set(word[starts+1].tolist())
        h,z=word[a],word[a+2]
        actual={i for i in range(n-2) if word[i]==h and word[i+2]==z and word[i+1] in mids}
        if actual!=set(starts):continue
        after_shape+=1
        groups=np.arange(26)
        for m in mids:groups[m]=min(mids)
        if passes(word,c,groups[word],83):
            good.append(dict(offset=int(offset),first=chr(h+97),last=chr(z+97),
                             middles="".join(chr(97+m) for m in sorted(mids))))
    return dict(raw_starts=(starts+1).tolist(),pair=int(pair.sum()),three=len(candidates),
                after_shape=after_shape,survivors=good)

def plant():
    # One ordinary cut; among the 26 read positions exactly one directed
    # distance-two pair a->b. Remaining gaps >=3 and no adjacent pair.
    heads=[0,2]+[2+3*i for i in range(1,25)]
    rng=random.Random(1707)
    deck=rng.sample(range(83),83)
    txt=list("".join(rng.choices("cdefghijklmnopqrstuvwxyz",k=123)))
    for t in (25,75,93):txt[t],txt[t+2]="a","b"
    c=[deck[(heads[ord(ch)-97]-t)%83] for t,ch in enumerate(txt)]
    distractor="".join(rng.choices("abcdefghijklmnopqrstuvwxyz",k=1000))
    result=scan(distractor[:317]+"".join(txt)+distractor[317:],c)
    assert [r["offset"] for r in result["survivors"]]==[317]
    return result

def three_panel(text, rows, w3):
    p=encode(text)
    answers=[]
    # All three opening words equal for five cells and pairwise differ at six.
    assert len({tuple(c[:5]) for c in rows})==1 and len({c[5] for c in rows})==3
    for r in w3:
        groups=set(r["middles"])
        h,z=r["first"],r["last"]
        start=r["offset"]
        txt3=text[start:start+len(rows[2])]
        others=[]
        for c in rows[:2]:
            lag=np.flatnonzero(np.array(c[:-2])==np.array(c[2:]))
            assert len(lag)==1
            i=int(lag[0]); n=len(text)-len(c)+1
            mask=(p[i:i+n]==ord(h)-97)&(p[i+2:i+2+n]==ord(z)-97)&(p[5:5+n]!=p[start+5])
            for j in range(5):mask &= p[j:j+n]==p[start+j]
            others.append([(int(t),i) for t in np.flatnonzero(mask)])
        solutions=[]
        for (u,i),(v,j) in itertools.product(*others):
            if text[u+5]==text[v+5]:continue
            mids=groups|{text[u+i+1],text[v+j+1]}
            words=(text[u:u+len(rows[0])],text[v:v+len(rows[1])],txt3)
            if all(all((w[k]==h and w[k+1] in mids and w[k+2]==z)==(c[k]==c[k+2])
                       for k in range(len(c)-2)) for w,c in zip(words,rows)):
                solutions.append([u,v])
        answers.append(dict(w3=start,prefix_and_endpoints=[len(v) for v in others],solutions=solutions))
    return answers

text=source.read_text().strip().lower()
c=raw["W3"][1:]
out={"plant":plant()}
for shift in (0,-19,-13,-7,7,13,19):
    shifted=np.roll(c,shift).tolist()
    out[str(shift)]=scan(text,shifted)
out["opening"]={}
out["opening_ineligible"]=[]
for shift in (0,-19,-13,-7,7,13,19):
    shifted=c[:5]+np.roll(c[5:],shift).tolist()
    rows=[raw["W2"][1:],raw["E3"][1:],shifted]
    if len({r[5] for r in rows})<3 or sum(a==b for a,b in zip(shifted,shifted[2:]))!=3:
        out["opening_ineligible"].append(shift)
        continue
    candidates=scan(text,shifted)["survivors"]
    out["opening"][shift]=three_panel(text,rows,candidates)

def joint_plant():
    rng=random.Random(1708)
    heads=[0,2]+[2+3*i for i in range(1,25)]
    deck=rng.sample(range(83),83)
    words=[];rows=[]
    for k,events in enumerate(((20,),(26,),(25,75,93))):
        body=list("".join(rng.choices("cdefghijklmnopqrstuvwxyz",k=123)))
        body[:6]=list("cdefg"+"hij"[k])
        for i in events:body[i],body[i+2]="a","b"
        word="".join(body)
        words.append(word)
        rows.append([deck[(heads[ord(ch)-97]-t)%83] for t,ch in enumerate(word)])
    src="".join(words)
    ans=three_panel(src,rows,scan(src,rows[2])["survivors"])
    assert any(r["w3"]==246 and [0,123] in r["solutions"] for r in ans)
    return ans
out["joint_plant"]=joint_plant()
out["scope"]="Forward contiguous normalized English Grimm, W3 raw[1,124), raw0 outside, all placements. Only the three observed lag-two events tied to the same start head, middle shuffle and end head. Other letters get separate permutations. Retrospective; circular controls keep equality structure apart from the seam. Source offsets zero-based."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,here/"allomorph_transcribing.py",Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print([(k,v["pair"],v["three"],v["after_shape"],len(v["survivors"])) for k,v in out.items() if isinstance(v,dict) and "pair" in v])
