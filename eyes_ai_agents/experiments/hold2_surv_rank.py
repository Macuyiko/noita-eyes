from hold2_surv_masks import *
src=Path(__file__)
def forced(ed):
    runs=list(split(ed,0));eq=[];slots=set()
    for i,(k,l,r) in enumerate(runs):
        for x,y in G[k][l:r]:
            slots.update([x,y]);v=[0]*(83+len(runs));v[x]+=1;v[y]-=1;v[83+i]=1;eq.append(v)
    collisions=set(itertools.combinations(sorted(slots),2))
    for p in (2,41):
        basis={}
        for row in eq:
            v=[x%p for x in row]
            for i in range(len(row)):
                if not v[i]:continue
                if i not in basis:
                    inv=pow(v[i],-1,p);basis[i]=[x*inv%p for x in v];break
                v=[(a-v[i]*b)%p for a,b in zip(v,basis[i])]
        def rep(t):
            v=[0]*len(eq[0]);v[t]=1
            for i in sorted(basis):
                if v[i]:v=[(a-v[i]*b)%p for a,b in zip(v,basis[i])]
            return tuple(v)
        reps={t:rep(t)for t in slots}
        collisions={e for e in collisions if reps[e[0]]==reps[e[1]]}
    return sorted(collisions)
if __name__=='__main__':
    data=json.loads(src.with_name('hold2_surv_masks.json').read_text())
    out=[forced(m)for m in data['masks']]
    print(Counter(map(len,out)),[i for i,v in enumerate(out)if not v])
    src.with_suffix('.json').write_text(json.dumps(out))
