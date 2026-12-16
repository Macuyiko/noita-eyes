"""Exhaustive five-cell W1 bridge under two fitted three-panel schedules."""
import hashlib
import itertools
import json
from pathlib import Path
import random

import seeded_passage_tied_completion as tied
from seeded_passage_tied_completion import base

def evaluate(data,deck,rows,cls,body):
    ends={'W1':57,'E2':62,'E1':50}
    dom,root,heads=base.train(data,deck,ends,rows,cls,'classes')
    def advance(q,j):return [rows[j][v] for v in q]
    def state(k,i):
        q=list(range(83))
        for h in heads[k][:i-1]:q=advance(q,cls[h])
        return q
    def mapping(left,right):
        inv=sorted(range(83),key=right.__getitem__)
        return [inv[s] for s in left]
    old=state('W1',32)
    pre=state('W1',57)
    mp=mapping(state('W1',30),state('E2',35))
    h5=[(c,d,mp) for c,d in zip(data['W1'][30:57],data['E2'][35:62])]
    def restrict(d,c,q,j):
        d[c]&=sum(1<<i for i,v in enumerate(q) if cls[v]==j)
        return bool(d[c])
    totals={'classes':{},'inputs':{}}
    witnesses={}
    unresolved=[]
    edits=dict(fits=0,caps=0,solutions=[])
    for word in itertools.product(range(3),repeat=5):
        d=dom.copy()
        q=pre
        for c,j in zip(body[:5],word):
            if not restrict(d,c,q,j):break
            q=advance(q,j)
        else:
            # Allow one differing class, and leave all 25 later heads free.
            def edited(t,state,dd,change):
                if t==25:
                    gs=tied.components(dd,h5)
                    status,_,r=tied.solve(gs,[],rows,cls,100000)
                    if status=='unknown':edits['caps']+=1
                    if r is not None:
                        seq=data['W1'][1:57]+body
                        hs=base.replay(seq,r,rows,cls)
                        assert base.encrypt(hs,r,rows,cls)==seq
                        actual=[i for i in range(25) if cls[hs[31+i]]!=cls[hs[61+i]]]
                        assert actual==([] if change is None else [change])
                        es=base.replay(data['E2'][1:62],r,rows,cls)
                        assert es[34:61]==hs[29:56]
                        edits['fits']+=1
                        if change is not None:
                            left,right=old,q
                            possible=[]
                            candidates=[]
                            for t in range(25):
                                rel=mapping(left,right)
                                extra=(data['W1'][32+t],body[5+t],rel)
                                v,_,_=tied.solve(tied.components(dd,h5+[extra]),[],rows,cls,100000)
                                assert v!='unknown'
                                if v=='yes':
                                    possible.append(t)
                                    candidates.append(extra)
                                left=advance(left,cls[hs[31+t]])
                                right=advance(right,cls[hs[61+t]])
                            optimum=[]
                            best_root=r
                            if body==data['W1'][57:87]:
                                def maximize(i,chosen,current):
                                    nonlocal optimum,best_root
                                    if len(chosen)+len(candidates)-i<=len(optimum):return
                                    if i==len(candidates):
                                        optimum=chosen
                                        best_root=current
                                        return
                                    pick=chosen+[i]
                                    edges=h5+[candidates[v] for v in pick]
                                    st,_,mr=tied.solve(tied.components(dd,edges),[],rows,cls,100000)
                                    assert st!='unknown'
                                    if mr is not None:
                                        h=base.replay(seq,mr,rows,cls)
                                        assert base.encrypt(h,mr,rows,cls)==seq
                                        assert all(h[31+possible[v]]==h[61+possible[v]] for v in pick)
                                        maximize(i+1,pick,mr)
                                    maximize(i+1,chosen,current)
                                maximize(0,[],r)
                                optimum=[possible[v] for v in optimum]
                        else:
                            possible=list(range(25))
                            optimum=possible
                            best_root=r
                        edits['solutions'].append(dict(root=r,change=change,word=word,possible_equal_offsets=possible,max_equal_root=(best_root if body==data['W1'][57:87] else None),max_equal_offsets=(optimum if body==data['W1'][57:87] else None),identical_inputs=sum(a==b for a,b in zip(hs[31:56],hs[61:86]))))
                    return
                expected=cls[heads['W1'][31+t]]
                for j in (range(3) if change is None else [expected]):
                    nd=dd.copy()
                    if restrict(nd,body[t+5],state,j):
                        edited(t+1,advance(state,j),nd,t if j!=expected else change)
            edited(0,q,d,None)
            relation=mapping(old,q)
            ds=[d]
            for i,c in enumerate(body[5:]):
                nxt=ds[-1].copy()
                j=cls[heads['W1'][31+i]]
                restrict(nxt,c,q,j)
                ds.append(nxt)
                q=advance(q,j)
            for mode in totals:
                def run(length):
                    dd=ds[length]
                    if not all(dd):return 'no',None
                    edges=h5 if mode=='classes' else h5+[(data['W1'][32+t],body[5+t],relation) for t in range(length)]
                    gs=tied.components(dd,edges)
                    status,nodes,r=tied.solve(gs,[],rows,cls,100000)
                    return status,r
                lo,hi=-1,26
                best=None
                # Monotone satisfiability in tied prefix length.
                while lo+1<hi:
                    mid=(lo+hi)//2
                    status,r=run(mid)
                    if status=='unknown':
                        unresolved.append([word,mode,mid])
                        break
                    if status=='no':hi=mid
                    else:lo,best=mid,r
                if best is not None:
                    got={k:base.replay(data[k][1:end],best,rows,cls) for k,end in ends.items()}
                    assert all([cls[h] for h in got[k]]==[cls[h] for h in heads[k]] for k in ends)
                    assert got['W1'][29:56]==got['E2'][34:61]
                    seq=data['W1'][1:57]+body[:5+lo]
                    hs=base.replay(seq,best,rows,cls)
                    assert base.encrypt(hs,best,rows,cls)==seq
                    assert tuple(cls[h] for h in hs[56:61])==word
                    assert [cls[h] for h in hs[61:]]==[cls[h] for h in hs[31:31+lo]]
                    if mode=='inputs':assert hs[61:]==hs[31:31+lo]
                    if mode not in witnesses or witnesses[mode]['length']<lo:
                        witnesses[mode]=dict(length=lo,root=best,word=word)
                tab=totals[mode]
                tab[lo]=tab.get(lo,0)+1
            continue
        for tab in totals.values():tab[-1]=tab.get(-1,0)+1
    return dict(at_most_one_class_edit=edits,histograms=totals,witnesses=witnesses,unresolved=unresolved)

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes']
    results={}
    for name,deck in [('original',original),('alternate',new)]:
        root=sorted(range(83),key=deck.__getitem__)
        hs=base.replay(data['W1'][1:57],root,rows,cls)
        pr=random.Random(2053)
        plant=base.encrypt(hs+pr.choices([h for h in range(83) if cls[h]>=0],k=5)+hs[31:56],root,rows,cls)[56:]
        for kind,b in [('plant',plant),('target',data['W1'][57:87])]:
            r=evaluate(data,deck,rows,cls,b)
            print(name,kind,r['histograms'],len(r['unresolved']),r['at_most_one_class_edit']['fits'],r['at_most_one_class_edit']['caps'],flush=True)
            if kind=='plant':assert all(v['length']==25 for v in r['witnesses'].values()) and len(r['witnesses'])==2
            results[name+'_'+kind]=r
    files=[base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        scope='Raw header-inclusive. Common root, raw1 starts, N1394 or N2045 fixed early class schedules and H5 head ties. W1[57:62) observed five-cell bridge; test W1[32:57) and [62:87). Corpus exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()





