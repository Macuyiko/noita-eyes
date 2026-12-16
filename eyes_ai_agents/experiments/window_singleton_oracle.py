"""Oracle diagnostic: even reveal the true trigger tape. Every remaining root matching fits it."""
from window_singleton_recovery import *
from functools import lru_cache
from itertools import permutations

def ambiguity(root,geom,q,plain,ctrows):
    # Work in physical coordinates. Deck holds original labels so edges x->y
    # mean x could occupy y's true initial slot.
    domains=[set(range(83)) for _ in range(83)]
    for inputs,outputs in zip(plain,ctrows):
        deck=root.copy()
        for h,x in zip(inputs,outputs):
            slots=[q] if h==q else [s for s in heads if s!=q]
            domains[x].intersection_update(deck[s] for s in slots)
            if h==q:
                for a,b in (geom[:2],geom[2:]):deck[a],deck[b]=deck[b],deck[a]
            deck=deck[-25:]+deck[:-25]
    assert all(x in dom for x,dom in enumerate(domains))
    reachable=[d.copy() for d in domains]
    for k in range(83):
        for d in reachable:
            if k in d:d.update(reachable[k])
    unseen=set(range(83));parts=[]
    while unseen:
        x=min(unseen)
        component=sorted(y for y in reachable[x] if x in reachable[y])
        unseen.difference_update(component)
        parts.append(component)
    allowed=[{y for y in domains[x] if x in reachable[y]} for x in range(83)]
    fixed_cells=sum(len(allowed[x])==1 for row in ctrows for x in row)
    ways=1
    conflicting_relabel=False
    for part in parts:
        if len(part)>22:ways=None;break
        masks=[sum(1<<j for j,y in enumerate(part) if y in domains[x]) for x in part]
        @lru_cache(None)
        def count(used):
            i=used.bit_count()
            if i==len(masks):return 1
            rest=masks[i]&~used
            total=0
            while rest:
                bit=rest&-rest
                total+=count(used|bit)
                rest-=bit
            return total
        block_count=count(0)
        if len(part)<=8:
            assignments=[p for p in permutations(part) if all(y in domains[x] for x,y in zip(part,p))]
            assert len(assignments)==block_count
            if len(assignments)>1:
                alt=root.copy()
                for x,y in zip(part,assignments[-1]):alt[root.index(y)]=x
                mapping={}
                for ins,outs in zip(plain,ctrows):
                    decoded=code(alt,geom,q,outs,True)
                    assert [s==q for s in decoded]==[s==q for s in ins]
                    assert code(alt,geom,q,decoded,False)==outs
                    for x,y in zip(ins,decoded):
                        if x in mapping and mapping[x]!=y:conflicting_relabel=True
                        mapping[x]=y
        ways*=block_count
    return dict(fixed_input_cells=fixed_cells,total_cells=sum(map(len,ctrows)),alternative_changes_equality_pattern=conflicting_relabel,forced=sum(len(s)==1 for s in parts),variable_components=[len(s) for s in parts if len(s)>1],keys=ways)

def main():
    rng=random.Random(1460)
    report=[]
    for kind in range(3):
        q=rng.choice(heads)
        while True:
            g=rng.sample(range(83),4)
            if kind:
                if q in g:continue
                g[0]=q
                if (((g[1]+25)%83 in heads)!=(kind==2)):continue
            elif q in g:continue
            break
        root=rng.sample(range(83),83)
        plain=[rng.choices(heads,k=len(r)) for r in rows]
        for j,r in enumerate(plain):
            r[1:20]=plain[0][1:20];r[26:40]=plain[0][26:40]
            if kind==2:r[40:42]=[q,(g[1]+25)%83]
        encoded=[code(root,g,q,r,False) for r in plain]
        h=hashlib.sha256(bytes(root+g+[q])).hexdigest()
        assert h==json.loads((here/"window_singleton_0.json").read_bytes())["controls"][kind]["key_hash"]
        report.append(dict(hash=h,training=ambiguity(root,g,q,plain[:-1],encoded[:-1]),full=ambiguity(root,g,q,plain,encoded)))
    print(report)
    (here/"window_singleton_oracle.json").write_text(json.dumps(dict(results=report,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/"window_singleton_0.json")}),indent=2))
if __name__=="__main__":main()
