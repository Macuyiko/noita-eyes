from pathlib import Path
import sys,random,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
spec=[(6,68,7,71,34),(1,29,2,34,28),(2,39,2,74,32)]
def write(tag,rows):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
def main():
    corpus=list(load_corpus().values());write('eyes',corpus)
    # Repeated words are planted for all three trimmed alignments.
    rng=random.Random(1039);words=[[rng.randrange(37) for _ in r] for r in corpus]
    parent={(i,t):(i,t) for i,r in enumerate(corpus) for t in range(len(r))}
    def find(x):
        while x!=parent[x]:x=parent[x]
        return x
    for a,i,b,j,n in spec:
        for k in range(1,n):parent[find((a,i+k))]=find((b,j+k))
    for i,r in enumerate(words):
        for t in range(len(r)):
            a,k=find((i,t));r[t]=words[a][k]
    init=list(range(83));rng.shuffle(init);perm=list(range(81));rng.shuffle(perm)
    schedule=[0,1,0,0,1];out=[]
    for w in words:
        deck=init[:81];hold=init[81:];row=[]
        for t,h in enumerate(w):
            b=schedule[t%5];row.append(deck[h]);hold[b],deck[h]=deck[h],hold[b]
            tmp=deck[:]
            for i,j in enumerate(perm):deck[j]=tmp[i]
        out.append(row)
    write('plant',out);(HERE/'plant.json').write_text(json.dumps(dict(init=init,perm=perm,words=words,schedule=schedule)))
if __name__=='__main__':main()
