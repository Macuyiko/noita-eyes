import itertools,json,hashlib,random
from pathlib import Path
from three_cycle_saturated import ROOT,expand

def classify(rows,frame,case,depth=2):
    p,q,w,H=case;a,b=expand(p,q,w);N=(1<<83)-1
    ends=[sum(w[:i])-1 for i in (1,2,3)]
    edge=[(1<<j,(1<<a[j])|(1<<b[j]),1<<a[j],1<<b[j]) for j in ends]
    linear=N^sum(e[0] for e in edge)
    # Force first two update choices. Couple later decisions only within each panel.
    options=[]
    for row in rows:
        opts=[]
        for flags in itertools.product((0,1),repeat=depth):
            roots=[]
            for c in range(83):
                live=N
                for t in range(len(row)-1,frame-1,-1):
                    hit=row[t]==c
                    if hit:live&=~H
                    j=2+flags[t-frame] if t-frame<depth else 1
                    live=(live>>1)&linear | sum(e[0] for e in edge if live&e[j])
                    if hit:live&=H
                    if not live:break
                roots.append(live)
            if all(roots):opts.append((flags,roots))
        options.append(opts)
    nodes=0
    def visit(i,domains,decisions):
        nonlocal nodes
        nodes+=1
        if i==len(rows):return True
        row=rows[i]
        for flags,roots in options[i]:
            keys=tuple((flags[:j],row[frame+j]) for j in range(depth))
            if any(k in decisions and decisions[k]!=f for k,f in zip(keys,flags)):continue
            updated=[r&d for r,d in zip(roots,domains)]
            if not all(updated):continue
            owner={}
            def aug(c,seen):
                bits=updated[c]
                while bits:
                    v=bits&-bits;bits-=v
                    if v in seen:continue
                    seen.add(v)
                    if v not in owner or aug(owner[v],seen):owner[v]=c;return True
                return False
            if not all(aug(c,set()) for c in sorted(range(83),key=lambda c:updated[c].bit_count())):continue
            if visit(i+1,updated,decisions|dict(zip(keys,flags))):return True
        return False
    ok=visit(0,[N]*83,{})
    return dict(passes=ok,nodes=nodes)

def main():
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_text())['full'].values())
    path=Path(__file__);res=path.with_name('three_cycle_card_paths.json');mt=path.with_name('three_cycle_card_matching.json')
    out=[];plants=[];depth3=[]
    for z in range(2):
        fits=[case for case,n in zip(json.loads(res.read_text())['survivors'][z],json.loads(mt.read_text())['match_sizes'][z]) if n==83]
        out.append([classify(rows,z,c) for c in fits]);print(z,out[-1],flush=True)
        depth3.append([classify(rows,z,c,3) for c in fits] if z==0 else [])
        print("depth3",depth3[-1],flush=True)
        for i,case in enumerate(fits):
            p,q,w,H=case;a,b=expand(p,q,w)
            rng=random.Random(191930+10*z+i)
            deck=rng.sample(range(83),83)
            heads=[j for j in range(83) if H>>j&1]
            moves={h:rng.choice([m for m in (a,b) if not H>>m[h]&1]) for h in heads}
            fake=[]
            for row in rows:
                d=deck[:];r=row[:z]
                for _ in row[z:]:
                    h=rng.choice(heads);r.append(d[h]);nxt=d[:]
                    for x,y in enumerate(moves[h]):nxt[y]=d[x]
                    d=nxt
                fake.append(r)
            assert classify(fake,z,case,3)["passes"]
            plants.append(hashlib.sha256(bytes(deck+heads+[int(moves[h]==a) for h in heads]+list(a)+list(b))).hexdigest())
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,depth3=depth3,plants=plants,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,res,mt,path.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()

