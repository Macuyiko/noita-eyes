"""Pack repeated labels only; allocate one-time labels during a paired physical replay."""
import hashlib,json,random
from pathlib import Path
from four_fork_naugam_pack import HERE,lanes,pack,fill

def complete(rows,blocks,starts,K,D,S,skip,rng):
    reserved=set();fixed=[{},{}]
    for (x,y,w,reads),start in zip(blocks,starts):
        reserved.update((start+j)*D%83 for j in range(w))
        for z,c in enumerate((x,y)):
            if c is not None:fixed[z][c]=start*D%83
    for _ in range(40):
        tracks=[list(range(83)),list(range(83))]
        assigned=[dict(m) for m in fixed];used=[set(m.values()) for m in assigned]
        words=[[],[]]
        for t,(a,b) in enumerate(zip(rows[0][:-1],rows[1][:-1])):
            choices=[]
            for z,c in enumerate((a,b)):
                if c in assigned[z]:
                    h=tracks[z].index(assigned[z][c])
                    ways=[h] if h<K else []
                else:
                    ways=[h for h in range(K) if tracks[z][h] not in used[z]
                          and (h-t*S)%83 not in reserved and (h+D-t*S)%83 not in reserved]
                choices.append(ways)
            if t not in skip:
                common=sorted(set(choices[0])&set(choices[1]))
                if not common:break
                h=rng.choice(common);pair=(h,h)
            else:
                pairs=[(h,g) for h in choices[0] for g in choices[1] if h!=g]
                if not pairs:break
                pair=rng.choice(pairs)
            for z,(h,c) in enumerate(zip(pair,(a,b))):
                words[z].append(h);d=tracks[z];origin=d[h]
                assigned[z][c]=origin;used[z].add(origin)
                j=(h+D)%83;d[h],d[j]=d[j],d[h]
                tracks[z]=d[-S:]+d[:-S] if S else d
        else:
            decks=[fill(d) for d in assigned];nextheads=[]
            for deck,word,row in zip(decks,words,rows):
                cur=deck[:]
                for h,c in zip(word,row[:-1],strict=True):
                    assert 0<=h<K and cur[h]==c
                    j=(h+D)%83;cur[h],cur[j]=cur[j],cur[h]
                    cur=cur[-S:]+cur[:-S] if S else cur
                nextheads.append(cur.index(row[-1]))
            assert [i for i,(x,y) in enumerate(zip(*words)) if x!=y]==skip
            assert all((h+D+S)%83>=K for h in range(K))
            return dict(K=K,D=D,S=S,words=words,decks=decks,nextheads=nextheads,
                        keyhash=[hashlib.sha256(bytes(deck)).hexdigest() for deck in decks])

def search(rows,skip):
    blocks=lanes(*(row[:-1] for row in rows),skip)
    if blocks is None:return dict(reason='inconsistent assigned pairs')
    blocks=[g for g in blocks if g[2]>2]
    attempts=caps=0;rng=random.Random(1875)
    for K in (37,41):
        for D in (33,8,*[v for v in range(1,83) if v not in (33,8)]):
            for G in sorted(range(K,84-K),key=lambda v:abs(v-41)):
                S=(G-D)%83;attempts+=1;res=pack(blocks,K,D,S)
                if res is None:caps+=1
                if isinstance(res,list):
                    w=complete(rows,blocks,res,K,D,S,skip,rng)
                    if w:return dict(attempts=attempts,caps=caps,witness=w)
    return dict(attempts=attempts,caps=caps)

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    rr=[r['E4'][68:112],r['W4'][71:115]];skip=[34,35,40,41]
    target=search(rr,skip);controls=[]
    for d in (1,7):
        a=rr[0];controls.append(search([a[:28]+a[28+d:43]+a[28:28+d]+a[43:],rr[1]],skip))
    return dict(target=target,controls=controls,seed=1875,frame='E4 raw[68,111), W4 raw[71,114); next raw111/114 frozen; private entries',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'four_fork_naugam_pack.py',HERE/'overlap_naugam_forks.py')})

if __name__=='__main__':print(json.dumps(main()))
