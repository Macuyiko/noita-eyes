from physical import *
def main():
    group,ids,chart,image,orb=setup();rule=json.loads((HERE/'plant.json').read_text())['rule']
    data=json.loads((ROOT/'data/corpus.json').read_text())
    r=rule['moves'];cl=[rule['mask']>>o&1 for o in orb];inv=[ids[tuple(inverse(list(p)))] for p in group]
    step=[[ids[tuple(group[inv[v]][i] for i in p)] for p in group] for v in r]
    forb=[image[inv[r[cl[x]]]][x] for x in range(83)]
    def accepts(word):
        P=set(word)
        if P.intersection(forb[x] for x in P):return False
        # Max independent superset on disjoint cycles: fix used vertices, delete their neighbours.
        remaining=set(range(83))-P-{forb[x] for x in P}-{i for i in range(83) if forb[i] in P}
        maxsize=len(P)
        while remaining:
            y=next(iter(remaining));seg={y};remaining.remove(y);stack=[y]
            for u in stack:
                for x in [forb[u],forb.index(u)]:
                    if x in remaining:remaining.remove(x);seg.add(x);stack.append(x)
            cyclic=all(forb[x] in seg for x in seg)
            maxsize+=(len(seg)//2 if cyclic else (len(seg)+1)//2)
        return len(P)<=37<=maxsize
    hits=[]
    for n,s,m,t,L in specs[:2]:
        options=[]
        for state in range(len(group)):
            z=inv[state];word=[]
            for y in data['full'][n][s:s+L]:
                word.append(image[z][y]);z=step[cl[y]][z]
            if accepts(word):options.append((state,word))
        hits.append(options)
    paired=[(i,j) for i,w in hits[0] for j,v in hits[1] if accepts(w+v)]
    result=dict(single=[len(o) for o in hits],paired=len(paired),example=paired[:1])
    (HERE/'local.json').write_text(json.dumps(result,indent=2));print(result)
if __name__=='__main__':main()
