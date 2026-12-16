from pathlib import Path
import sys,json,random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(HERE.parent/'two_spare_clock')]
from inputs import spec,load_corpus
clock=(0,0,1,0,1,1)
def write(tag,rows):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
def main():
    rows=list(load_corpus().values());write('eyes',rows);rng=random.Random(1040)
    keys=list(range(83));rng.shuffle(keys);perm=list(range(81));rng.shuffle(perm)
    ph=[rng.randrange(6) for r in rows];parent={(i,t):(i,t) for i,r in enumerate(rows) for t in range(len(r))}
    def root(x):
        while x!=parent[x]:x=parent[x]
        return x
    for a,i,b,j,n in spec:
        for k in range(1,n):parent[root((a,i+k))]=root((b,j+k))
    values={x:rng.randrange(37) for x in sorted({root(x) for x in parent})}
    ct=[];words=[]
    for i,row in enumerate(rows):
        w=[values[root((i,t))] for t in range(len(row))];words.append(w)
        deck=keys.copy();out=[]
        for t,h in enumerate(w):
            out.append(deck[h]);j=81+clock[(ph[i]+t)%6];deck[h],deck[j]=deck[j],deck[h]
            active=deck[:81]
            for k,p in enumerate(perm):deck[p]=active[k]
        ct.append(out)
    write('plant',ct);(HERE/'plant.json').write_text(json.dumps(dict(key=keys,shuffle=perm,phase=ph,words=words)))
if __name__=='__main__':main()
