from pathlib import Path
import json,random,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus,NAMES
spec=[(6,68,7,71,34),(1,29,2,34,28),(2,39,2,74,32)]
def write(tag,rows):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
def main():
    c=load_corpus();rows=[c[n] for n in NAMES];write('eyes',rows)
    rng=random.Random(1032);parents={(i,j):(i,j) for i,r in enumerate(rows) for j in range(len(r))}
    def root(z):
        while z!=parents[z]:z=parents[z]
        return z
    for i,s,j,t,l in spec:
        for k in range(l):parents[root((i,s+k))]=root((j,t+k))
    for tag,D,S in [('plant',33,8),('other',8,31),('narrow',17,8)]:
        values={p:rng.randrange(26 if tag=='narrow' else 37) for p in sorted(set(map(root,parents)))}
        words=[[values[root((i,j))] for j in range(len(r))] for i,r in enumerate(rows)]
        deck=list(range(83));rng.shuffle(deck);cipher=[]
        for w in words:
            a=deck.copy();r=[]
            for h in w:
                r.append(a[h]);p=(h+D)%83;a[h],a[p]=a[p],a[h];a=a[-S:]+a[:-S]
            cipher.append(r)
        write(tag,cipher)
        (HERE/(tag+'.json')).write_text(json.dumps(dict(D=D,S=S,root=deck,words=words)))
if __name__=='__main__':main()

