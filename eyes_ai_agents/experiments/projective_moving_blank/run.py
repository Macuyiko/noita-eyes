import hashlib, json, random, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q, INF = 83, 83

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def point(g, x):
    u,v,w,z = g
    n,d = (u,w) if x == INF else ((u*x+v)%Q,(w*x+z)%Q)
    return INF if d == 0 else n*pow(d,-1,Q)%Q

def inverse(g, x):
    u,v,w,z=g
    return point((z,-v,-w,u),x)

def advance(g,p):
    u,v,w,z=g
    return ((u*p+v)%Q, -u%Q, (w*p+z)%Q, -w%Q)

def initial(a,b):
    return list(range(Q))+[-1], (a,b,0,1)

def encrypt(word, state):
    board,g=state;board=board.copy();out=[]
    for p in word:
        assert 1<=p<Q
        old=point(g,INF);new=point(g,p)
        assert board[old]==-1 and board[new]>=0
        out.append(board[new]);board[old],board[new]=board[new],board[old]
        g=advance(g,p)
    return out,(board,g)

def decrypt(seq,state):
    board,g=state;board=board.copy();loc=[board.index(c) for c in range(Q)];word=[]
    for c in seq:
        old=point(g,INF);new=loc[c];p=inverse(g,new)
        assert p!=INF and p!=0
        word.append(p);board[old],board[new]=board[new],board[old];loc[c]=old
        g=advance(g,p)
    return word,(board,g)

def source(rows,seed):
    rng=random.Random(seed);a=rng.randrange(1,Q);b=rng.randrange(Q)
    alphabet=sorted(rng.sample(range(1,Q),37))
    commands={n:[rng.choice(alphabet) for _ in row] for n,row in rows.items()}
    full={n:encrypt(w,initial(a,b))[0] for n,w in commands.items()}
    return dict(seed=seed,key=[a,b],alphabet=alphabet,commands=commands,full=full)

def census(rows,cuts):
    start=time.monotonic();counts=[];best=84;key=None
    for a in range(1,Q):
        # b=0 may make the first command zero only when first ciphertext is 0.
        # Decode with a safe b, then discard that command: later state independent of b.
        safe=next(b for b in range(Q) if all(row[0]!=b for row in rows.values()))
        words={n:decrypt(row[:cuts[n]],initial(a,safe))[0] for n,row in rows.items()}
        tail=set(p for word in words.values() for p in word[1:])
        for b in range(Q):
            first=[(row[0]-b)*pow(a,-1,Q)%Q for row in rows.values()]
            count=84 if 0 in first else len(tail.union(first))
            counts.append(count)
            if count<best:best=count;key=[a,b]
        assert time.monotonic()-start<120
    return dict(minimum=best,key=key,counts=counts,seconds=time.monotonic()-start)

def recover(src,rec,cuts):
    a,b=rec['key'];rename={};reverse={};states={}
    for n,row in src['full'].items():
        inferred,state=decrypt(row[:cuts[n]],initial(a,b));states[n]=state
        for p,r in zip(src['commands'][n][:cuts[n]],inferred):
            if (p in rename and rename[p]!=r) or (r in reverse and reverse[r]!=p):
                return dict(passed=False,reason='no global training input bijection')
            rename[p]=r;reverse[r]=p
    # Training map frozen here, before touching reserved commands.
    predictions={}
    for n,row in src['full'].items():
        suffix=src['commands'][n][cuts[n]:]
        if any(p not in rename for p in suffix):return dict(passed=False,reason='unseen source command')
        predicted=encrypt([rename[p] for p in suffix],states[n])[0]
        predictions[n]=predicted
        if predicted!=row[cuts[n]:]:return dict(passed=False,reason='reserved prediction mismatch')
    return dict(passed=True,rename=rename,predictions=predictions,reserved=sum(len(x) for x in predictions.values()))

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    cuts={n:4*len(row)//5 for n,row in rows.items()}
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    cases={f'source{i}':source(rows,794000+i) for i in range(2)}
    cases['actual']=dict(full=rows)
    cases.update({f'control{i}':dict(full=controls[i]['full'],seed=controls[i]['seed']) for i in range(2)})
    (HERE/'inputs.json').write_text(json.dumps(dict(cuts=cuts,cases=cases),indent=2)+'\n')
    results={}
    for name,case in cases.items():
        if name=='actual' and not all(results[f'source{i}'].get('recovery',{}).get('passed') for i in range(2)):break
        rec=census(case['full'],cuts)
        if name.startswith('source'):rec['recovery']=recover(case,rec,cuts)
        results[name]=rec
        print(name,rec['minimum'],rec['key'],rec.get('recovery',{}).get('passed'),round(rec['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',ROOT/'experiments/short_lag_resync_audit/controls.json',HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']
    result=dict(coordinates='zero-based, header-inclusive, half-open',training=sum(cuts.values()),reserved=1036-sum(cuts.values()),results=results,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
