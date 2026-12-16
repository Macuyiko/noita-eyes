import hashlib,json
from pathlib import Path
base=Path(__file__).parent
rows=json.loads((base.parent/'data/corpus.json').read_bytes())['full']
fix=set(rows['E1'][1:25]+rows['E4'][1:21]);forced=[]
for exponent,a,b,start,end in [(1,'E1','W1',25,50),(2,'E4','E5',21,43)]:
    for t in range(start,end):
        x,y=rows[a][t],rows[b][t]
        if x!=y and (x in fix or y in fix):forced.append((a,t,x,y))
assert len(forced)==9
# Either P^2 maps x to y and P must move x, or the P^2 cell itself is a miss.
extra=[]
for b,a in [(22,41),(41,31)]:
    x,y=rows['E4'][b],rows['E5'][b]
    assert x!=y and x==rows['E1'][a]==rows['W1'][a]
    extra.append([['E4',b],['E1',a]])
assert len(set([(a,t) for a,t,_,_ in forced]+[(a,t) for pair in extra for a,t in pair]))==13
record=json.loads((base/'stutter_setup_power.json').read_bytes())
for k,res in record['runs'].items():
    p=list(range(83));moved=set();swaps=0
    for cyc in res['cycles']:
        assert not moved.intersection(cyc)
        swaps+=len(cyc)-1;moved.update(cyc)
        for x,y in zip(cyc,cyc[1:]+cyc[:1]):p[x]=y
    assert swaps<=int(k) and not moved.intersection(fix)
    # Construct successively relabelled decks; advance paired decks by the same
    # position permutation at every read. Test the decoded head equalities.
    decks=[list(range(83))]
    for m in range(8):decks.append([p[c] for c in decks[-1]])
    misses=[]
    for a,b,i,j,end in [('E1','W1',0,1,50),('E4','E5',6,8,43)]:
        l=decks[i][:];r=decks[j][:]
        for t in range(1,end):
            if l.index(rows[a][t])!=r.index(rows[b][t]):misses.append([a,t])
            cut=(7*t)%83;l=l[cut:]+l[:cut];r=r[cut:]+r[:cut]
    assert misses==res['errors']
out={'forced':forced,'extraDisjointPairs':extra,'globalLower':len(forced)+len(extra),'firstAttained':next(int(k) for k,v in record['runs'].items() if v['upper']==11),'sourceSHA256':hashlib.sha256((base/'stutter_setup_power.json').read_bytes()).hexdigest()}
(base/'stutter_setup_certificate.json').write_text(json.dumps(out,indent=2))
