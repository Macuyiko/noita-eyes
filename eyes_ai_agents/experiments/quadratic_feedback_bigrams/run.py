import hashlib
import json
import random
import re
import subprocess
from collections import Counter
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PROSE=HERE.parent/"english_grimm_source"/"en_space.txt"
P=83
CHARTS=tuple(range(84))
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
MODES=("ordinary","external")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def tool(executable):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out","--entrypoint",executable,IMAGE]


def chart_map(chart):
    return list(range(P)) if not chart else [
        pow((x-chart+1)%P,81,P) for x in range(P)]


def decode(block,key):
    chart,r,a,b=key
    q=chart_map(chart)
    result=[]
    for line in block:
        v=[q[x] for x in line]
        result.append([(c-r*x-a*y*y-b*y)%P for x,y,c in zip(v,v[1:],v[2:])])
    return result


def feature(rows):
    training=Counter()
    reserve=Counter()
    prefixes=set()
    for p, row in enumerate(rows):
        target=training if p<7 else reserve
        for j in range(4,len(row)+1):
            path=tuple(row[:j])
            if path not in prefixes:
                prefixes.add(path)
                target[tuple(row[j-4:j])]+=1
    return training,reserve


def metrics(source,key):
    q,r,a,b=key
    m=chart_map(q)
    by=Counter()
    for (v,w,x,y), count in source.items():
        v,w,x,y=(m[v],m[w],m[x],m[y])
        i=(x-r*v-a*w*w-b*w)%P
        j=(y-r*w-a*x*x-b*x)%P
        by[i,j]+=count
    unconditional=sum(v*(v-1)//2 for v in source.values())
    actual=sum(v*(v-1)//2 for v in by.values())
    return dict(new_collision_pairs=actual-unconditional, literal_collision_pairs=unconditional,
                total=sum(by.values()), repeated=sum(by.values())-len(by),
                high_pair_count=max(by.values(),default=0))


def rank(rows):
    training,reserve=feature(rows)
    content=f"{len(training)}\n"
    content+="".join(" ".join(map(str,[*quad,n]))+"\n" for quad,n in sorted(training.items()))
    content+=" ".join(map(str,CHARTS))
    result=subprocess.run(tool("/out/score"),input=content,text=True,capture_output=True,
                          check=True,timeout=420)
    best=sorted([list(map(int,r.split())) for r in result.stdout.splitlines()],key=lambda v:(-v[-1],v[:-1]))
    assert len(best)==8*len(CHARTS)
    finalists=[]
    for v in best[:8]:
        train=metrics(training,v[:-1])
        assert train["new_collision_pairs"]==v[-1]
        finalists.append(dict(key=v[:-1],training=train,reserve=metrics(reserve,v[:-1])))
    return dict(finalists=finalists, by_chart=best, training=sum(training.values()), reserve=sum(reserve.values()))


def allocate(source, rng):
    alphabet=" abcdefghijklmnopqrstuvwxyz"
    freq=Counter(source)
    pool={c:1 for c in alphabet}
    for _ in range(P-len(pool)):
        pool[max(alphabet,key=lambda c:freq[c]/(pool[c]+0.5))]+=1
    labels=rng.sample(range(P),P)
    result={}
    for c,n in pool.items():
        result[c],labels=labels[:n],labels[n:]
    assert not labels
    return result


def plant(text,rows,key,seed,homophonic):
    rng=random.Random(seed)
    chosen=allocate(text,rng) if homophonic else {c:[i] for i,c in enumerate(" abcdefghijklmnopqrstuvwxyz")}
    q,r,a,b=key
    chart=chart_map(q)
    invert={v:i for i,v in enumerate(chart)}
    words, encrypted, anchors=[],[],[]
    for p in rows:
        at=rng.randrange(500,len(text)-len(p))
        phrase=text[at:at+len(p)-2]
        word=[rng.choice(chosen[c]) for c in phrase]
        values=[rng.randrange(P),rng.randrange(P)]
        for t in word:
            x,y=values[-2:]
            values.append((r*x+a*y*y+b*y+t)%P)
        anchors.append(at)
        words.append(word)
        encrypted.append([invert[v] for v in values])
    assert decode(encrypted,key)==words
    return dict(key=key,seed=seed,homophonic=homophonic,rows=encrypted,codes=words,
                offsets=anchors,palette=chosen)


def main():
    raw=(ROOT/"data/corpus.json").read_bytes()
    actual=list(json.loads(raw)["full"].values())
    assert sum(map(len,actual))==1036
    prose=PROSE.read_bytes()
    # These passages are controls, not source candidates for the cipher.
    text=re.sub("[^a-z ]+"," ",prose.decode("utf-8").lower())
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","score.cpp","-o","score"],
                   check=True,timeout=90)
    specs=[([0,17,31,19],110500,False),([27,73,6,29],110501,True),([75,38,43,10],110502,True)]
    controls=[]
    for key,seed,style in specs:
        p=plant(text,actual,key,seed,style)
        p["rank"]=rank(p["rows"])
        first=p["rank"]["finalists"][0]
        best=first["training"]["new_collision_pairs"]
        p["unique"]=sum(row[-1]==best for row in p["rank"]["by_chart"])==1
        p["recovered"]=first["key"]==key
        p["reserve_correct"]=decode(p["rows"][-2:],first["key"])==p["codes"][-2:]
        controls.append(p)
        print("control",seed,p["recovered"],p["unique"],best,first["reserve"]["repeated"],flush=True)
    gate=all(p["recovered"] and p["unique"] and p["reserve_correct"] for p in controls)
    results={}
    permutation=list(range(P))
    random.Random(110590).shuffle(permutation)
    if gate:
        for kind,data in (("actual",actual),("renamed",[[permutation[x] for x in row] for row in actual])):
            for skip,frame in enumerate(MODES):
                result=rank([row[skip:] for row in data])
                results[f"{kind}_{frame}"]=result
                top=result["finalists"][0]
                print(kind,frame,top["key"],top["training"],top["reserve"],flush=True)
    report=dict(corpus_sha256=sha(raw),prose_sha256=sha(prose),native_sha256=sha((HERE/"score.cpp").read_bytes()),
                source_sha256=sha(Path(__file__).read_bytes()), key_count=84*82*83*83,
                controls=controls,gate=gate,results=results,control_permutation=permutation,
                prior_exposure=True,coordinates="zero-based header-inclusive, with two ciphertext primers per frame")
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
