from pathlib import Path
import random,sys,json,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def trace(row,L):
    last={};heads=[];proof={}
    for t,c in enumerate(row):
        head=None
        if c in last:
            start=last[c];b=start+L;steps=[]
            while b<t and heads[b] is not None:
                steps.append((b,heads[b]))
                b+=L-heads[b]
            if b==t:return heads,dict(t=t,c=c,start=start,via=steps)
            if b>t:head=L+t-b
        heads.append(head);last[c]=t
    return heads,None
def test():
    rng=random.Random(1037)
    for n in [5,13,83]:
        for L in range(1,n+1):
            for rep in range(8):
                order=list(range(n));rng.shuffle(order)
                shuffle={order[i]:order[(i+1)%L] for i in range(L)}
                tail=order[L:];new=tail.copy();rng.shuffle(new);shuffle.update(zip(tail,new))
                pivot=order[0];deck=list(range(n));rng.shuffle(deck)
                ct=[];hseq=[]
                for _ in range(2*n+11):
                    h=rng.choice(order[1:]);ct.append(deck[h]);hseq.append(h)
                    deck[pivot],deck[h]=deck[h],deck[pivot]
                    updated=deck.copy()
                    for i,j in shuffle.items():updated[j]=deck[i]
                    deck=updated
                heads,fail=trace(ct,L)
                assert not fail and all(z is None or order[z]==h for z,h in zip(heads,hseq))
def main():
    test();c=load_corpus();results={}
    for begin in (0,1):
        rows=[r[begin:] for r in c.values()]
        (HERE/f'eyes{begin}.in').write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
        data={}
        for L in range(1,84):
            forced=set();fails={};gaps=set()
            for name,r in zip(c,rows):
                heads,fail=trace(r,L)
                if fail:fails[name]=fail
                forced.update(z for z in heads if z is not None)
                last={}
                for t,x in enumerate(r):
                    if x in last:gaps.add(t-last[x])
                    last[x]=t
            data[L]=dict(failures=fails,forced=sorted(forced),direct=L in gaps)
        results[begin]=data
        print(begin,[(l,len(v['forced'])) for l,v in data.items() if not v['failures']])
    (HERE/'trace.json').write_text(json.dumps(results,indent=1))
if __name__=='__main__':main()
