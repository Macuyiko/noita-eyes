"""Freeze N2062 recency rules; conditional same-offset forecasts on E4/E5."""
from collections import Counter
import hashlib,json,random
from pathlib import Path
from five_ten_recency_family import CORPUS, encipher

def updates(recent,c,rule,forward,backward):
    if c in recent:recent.remove(c)
    recent.insert(0,c)
    if len(recent)<len(rule):return
    old=[backward[v] for v in recent[:len(rule)]]
    for j,u in enumerate(old):
        v=recent[rule[j]]
        forward[u]=v
        backward[v]=u

def forecast(donor,target,rule):
    charts=[(list(range(83)),list(range(83)),[]) for _ in range(2)]
    calls=[]
    for a,b in zip(donor,target):
        calls.append(charts[1][0][charts[0][1][a]])
        for (f,g,recent),c in zip(charts,(a,b)):updates(recent,c,rule,f,g)
    return calls

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    path=Path(__file__).with_name('five_ten_recency_family.json')
    rules=json.loads(path.read_bytes())['full_local_survivors']
    assert len(set(map(tuple,rules)))==124
    w,e=data['E4'][1:],data['E5'][1:]
    calls=[forecast(w,e,r) for r in rules]
    rows=[]
    for t in range(21,43):
        pred=Counter(c[t-1] for c in calls)
        rows.append(dict(raw=t,donor=w[t-1],observed=e[t-1],predictions=dict(sorted(pred.items()))))
    print([(r['raw'],r['donor'],r['observed'],len(r['predictions']),r['predictions'].get(r['observed'],0)) for r in rows])
    rr=random.Random(2063)
    for rule in rules:
        perm=rr.sample(range(83),83)
        renamed=forecast([perm[v] for v in w],[perm[v] for v in e],rule)
        assert renamed==[perm[v] for v in forecast(w,e,rule)]
        clock=[rr.sample(range(83),83) for _ in range(5)]
        a=rr.choices(range(83),k=65)
        b=[rr.randrange(83) if i in (21,22,25,36,47,51) else v for i,v in enumerate(a)]
        x,y=encipher(a,clock,rule),encipher(b,clock,rule)
        assert [p==q for p,q in zip(forecast(x,y,rule),y)]==[p==q for p,q in zip(a,b)]
    files=[CORPUS,path,Path(__file__),Path(__file__).with_name('five_ten_recency_family.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(rows=rows,scope='E4/E5 raw[21:43), one-step with previous target CT, current donor CT. Common body reset at raw1; hypothesize equal input only at the tested cell. All exposed; scores count frozen distinct rules, not a posterior.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
