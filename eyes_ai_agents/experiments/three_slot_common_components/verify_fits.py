from controls import *
from functools import lru_cache
def pattern(seq):
    d={};return tuple(d.setdefault(c,len(d)) for c in seq)
@lru_cache(None)
def valid(z,word):
    for start in itertools.permutations(range(2*len(z)+1)):
        deck=list(start)
        for c in word:
            h=deck.index(c)
            if h%2==0:break
            t=h+1;s=z[(h-1)//2];deck[h],deck[t],deck[s]=deck[s],deck[h],deck[t]
        else:return True
    return False
def main():
    corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    groups=[tuple(map(int,line.split())) for line in (HERE/'loose2.sets').read_text().splitlines()]
    output=set()
    for group in groups:
        words=[pattern([c for c in row if c in group]) for row in rows.values()]
        if any(all(valid(z,w) for w in words) for z in itertools.product(range(1),range(3))):output.add(group)
    assert output=={tuple(map(int,l.split())) for l in (HERE/'loose2.fits').read_text().splitlines()}
    source=ROOT/'experiments/three_slot_joint_partition/all_93.json'
    solution=json.loads(source.read_bytes());new=json.loads((HERE/'pair.json').read_bytes())['fits']['first']
    assert new['chart']==solution['recipe']
    for p,w in new['words'].items():solution['panels'][p]=dict(word=w,deck=new['deck'])
    z=solution['recipe'];used=set()
    for p,ct in rows.items():
        r=solution['panels'][p];w=r['word'];used.update(w)
        assert len(w)==len(ct)
        assert sorted(r['deck'])==list(range(83))
        d=r['deck'].copy()
        for c,u in zip(ct,w):
            h=d.index(c);assert h==2*u+1;t=h+1;s=z[u]
            d[h],d[t],d[s]=d[s],d[h],d[t]
        for c,u in zip(reversed(ct),reversed(w)):
            t=d.index(c);assert t==2*u+2;h=t-1;s=z[u]
            d[h],d[t],d[s]=d[t],d[s],d[h]
        assert d==r['deck']
    for p,a,q,b,n in [('E2',41,'E2',76,30),('E4',59,'E5',60,31),('E4',70,'W4',73,32)]:
        assert solution['panels'][p]['word'][a:a+n]==solution['panels'][q]['word'][b:b+n]
    count=len({tuple(r['deck']) for r in solution['panels'].values()})
    assert count==8
    (HERE/'eight_decks.json').write_text(json.dumps(solution,indent=2))
    scopes={}
    for tag,result in json.loads((HERE/'prefix.json').read_bytes())['fits'].items():
        if tag=='plant':continue
        n=int(tag)
        assert all(trace(z,result['words'][p],result['deck'])==rows[p][:n] for p in rows)
        scopes[tag]=n
    files=['eight_decks.json','oracle.cpp','oracle.py','oracle.json','audit.json','prefix.cpp','prefix.py','prefix.json','pair.cpp','pair.py','pair.json','verify_fits.py']
    (HERE/'receipt.json').write_text(json.dumps(dict(cells=sum(map(len,rows.values())),ties=93,starting_decks=count,used_inputs=len(used),common_prefixes=scopes,
       hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in files}),indent=2))
    print(count,len(used),scopes)
if __name__=='__main__':main()
