"""Joint W2/W3 class-path search with physical common-deck witnesses."""
import hashlib
import json
from pathlib import Path
import random

import seeded_passage_w2_beam as single
from seeded_passage_w2_beam import base,tied

def search(seqs,groups,root,rows,cls):
    index={c:i for i,g in enumerate(groups) for c in g[0][1]}
    order=[(k,t) for t in range(max(map(len,seqs))) for k,s in enumerate(seqs) if t<len(s)]
    def score(widths):
        return next((i for i,(k,t) in enumerate(order) if widths[k]<=t),len(order)),sum(widths)
    def widths(r):return [len(base.replay(s,r,rows,cls)) for s in seqs]
    start=widths(root)
    ident=list(range(83))
    beam=[(groups,root,[ident,ident],start)]
    best=(score(start),root,start)
    calls=caps=dropped=0
    for k,t in order:
        c=seqs[k][t]
        i=index[c]
        children=[]
        for gs,r,states,span in beam:
            q=states[k]
            byclass={}
            for opt in gs[i]:
                j=cls[q[opt[1][c]]]
                if j>=0:byclass.setdefault(j,[]).append(opt)
            for j,opts in byclass.items():
                sub=gs.copy()
                sub[i]=opts
                if span[k]>t and cls[q[r[c]]]==j:
                    nr,ns=r,span
                else:
                    calls+=1
                    status,_,nr=tied.solve(sub,[],rows,cls,1000)
                    if status=='unknown':caps+=1
                    if nr is None:continue
                    ns=widths(nr)
                quality=score(ns)
                if quality>best[0]:best=quality,nr,ns
                if quality[0]==len(order):break
                updated=states.copy()
                updated[k]=[rows[j][v] for v in q]
                children.append((sub,nr,updated,ns))
            if best[0][0]==len(order):break
        if not children or best[0][0]==len(order):break
        children.sort(key=lambda child:score(child[3]),reverse=True)
        dropped+=max(0,len(children)-16)
        beam=children[:16]
    return dict(widths=best[2],root=best[1],calls=calls,caps=caps,dropped=dropped)

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes']
    seqs=[data[k][1:] for k in ('W2','W3')]
    shared=next(i for i,(a,b) in enumerate(zip(*seqs)) if a!=b)
    rp=random.Random(2048)
    free=sorted(set(range(83))-set(seqs[0][:shared]))
    rename=dict(zip(free,rp.sample(free,len(free))))
    decoy=[[rename.get(c,c) for c in s] for s in seqs]
    results={}
    for name,deck in [('original',original),('alternate',new)]:
        gs,root,heads=single.fit(data,deck,rows,cls)
        seen={c for k,hs in heads.items() for c in data[k][1:1+len(hs)]}
        rp=random.Random(2048)
        labels=sorted(set(range(83))-seen)
        plant=root.copy()
        for c,v in zip(labels,rp.sample([root[x] for x in labels],len(labels))):plant[c]=v
        usable=[i for i in range(83) if cls[i]>=0]
        prefix=base.replay(seqs[0][:2],plant,rows,cls)+rp.choices(usable,k=shared-2)
        branch=rp.sample(usable,2)
        synthetic=[base.encrypt(prefix+[branch[k]]+rp.choices(usable,k=len(s)-shared-1),plant,rows,cls) for k,s in enumerate(seqs)]
        for kind,ss in [('plant',synthetic),('decoy',decoy),('target',seqs)]:
            r=search(ss,gs,root,rows,cls)
            pos=r['root']
            hs={k:base.replay(data[k][1:len(h)+1],pos,rows,cls) for k,h in heads.items()}
            for k,h in heads.items():
                assert [cls[x] for x in h]==[cls[x] for x in hs[k]]
                assert base.encrypt(hs[k],pos,rows,cls)==data[k][1:1+len(h)]
            assert hs['W1'][29:56]==hs['E2'][34:61]
            for s,n in zip(ss,r['widths']):
                assert base.encrypt(base.replay(s,pos,rows,cls),pos,rows,cls)==s[:n]
            r['outside']={k:len(base.replay(data[k][1:],pos,rows,cls)) for k in ('E3','E4','W4','E5')}
            results[name+'_'+kind]=r
            print(name,kind,r['widths'],r['outside'],flush=True)
    files=[base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),Path(tied.__file__),Path(single.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,lengths=list(map(len,seqs)),shared=shared,scope='Raw1 starts, full W2/W3 jointly; same training class schedules/H5 ties as N2047. All target exposed. Beam16, packing cap1000.',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
