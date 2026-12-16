from run import HERE,ROOT,assignment,chart_domains,decode,encode,support,BAD
from pathlib import Path
from collections import Counter
from itertools import permutations
import random,json,hashlib
def audit():
    data=json.loads((HERE/'result.json').read_text())
    jobs={}
    for l in (ROOT/'experiments/r3_prefix_tree/eyes.jobs').read_text().splitlines():
        i,s,k,*G=map(int,l.split())
        jobs[i,s]=G
    rng=random.Random(106201)
    for _ in range(32):
        W=[[rng.randrange(50) for _ in range(5)] for _ in range(5)]
        q=assignment(W)
        assert sum(W[c][i] for i,c in enumerate(q))==min(sum(W[c][i] for i,c in enumerate(v)) for v in permutations(range(5)))
    comparison=[]
    for r in data['cases']:
        G=jobs[r['family'],r['stride']]
        R=[(a+r['stride'])%83 for a in range(83)]
        width=r['width']
        start=r['source_key'];words=r['words'];cipher=r['cipher']
        assert cipher==[encode(start,w,R,G) for w in words]
        trials=[]
        for n in (1,2,3,5,7):
            prefix=words[:n]
            known=[[h==0 for h in p] for p in prefix]
            dom,cost,_=chart_domains(cipher[:n],known,R,G,width)
            root=assignment([[value if slot in dom[c] else BAD for slot,value in enumerate(line)] for c,line in enumerate(cost)])
            fixed=83-sum(len(a)>1 for a in support(dom,start))
            assert [len(w) for w in prefix]==[len(decode(root,row,R,G,width)) for row in cipher[:n]]
            decoded=[decode(root,row,R,G,width) for row in cipher[7:]]
            trials.append(dict(train=n,fixed=fixed,
                held_exact=decoded==words[7:],key_exact=root==start,
                held_available=sum(map(len,decoded)),
                held_right=sum(x==y for a,b in zip(decoded,words[7:]) for x,y in zip(a,b))))
        assert trials[-1]['held_exact']==r['guesses'][1]['held_full']
        comparison.append(trials)
    import statistics
    summary=[]
    for j,n in enumerate((1,2,3,5,7)):
        U=[r[j] for r in comparison]
        summary.append(dict(train=n,median_fixed=statistics.median(x['fixed'] for x in U),held_exact=sum(x['held_exact'] for x in U),
                    key_exact=sum(x['key_exact'] for x in U),median_held_available=statistics.median(x['held_available'] for x in U)))
    errors=sum(v for row in data['cases'] for _,_,v in row['admission'])
    assert not errors
    print(summary)
    paths=[Path(__file__),HERE/'run.py',HERE/'result.json']
    (HERE/'audit.json').write_text(json.dumps(dict(summary=summary,training_masks_with_one_error_accepted=errors,
        input_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
if __name__=='__main__':audit()
