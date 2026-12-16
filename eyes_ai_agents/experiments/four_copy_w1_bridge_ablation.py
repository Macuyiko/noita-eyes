"""Factor the W1 repeat exclusion into entry and cross-panel assumptions."""
import hashlib,itertools,json,random
from pathlib import Path
import seeded_passage_tied_completion as tied
from seeded_passage_tied_completion import base

def evaluate(data,deck,rows,cls,body):
    ends={'W1':57,'E2':62,'E1':50}
    _,root,heads=base.train(data,deck,ends,rows,cls,'classes')
    def advance(q,j):return [rows[j][v] for v in q]
    def rel(a,b):
        inv=sorted(range(83),key=b.__getitem__)
        return [inv[s] for s in a]
    invrows=[sorted(range(83),key=row.__getitem__) for row in rows]
    states={}
    for k,hs in heads.items():
        states[k]=[list(range(83))]
        for h in hs:states[k].append(advance(states[k][-1],cls[h]))
    mp=rel(states['W1'][29],states['E2'][34])
    h5=[(c,d,mp) for c,d in zip(data['W1'][30:57],data['E2'][35:62])]
    def restrict(d,c,q,j):d[c]&=sum(1<<i for i,v in enumerate(q) if cls[v]==j)
    configs=[('local',32,()),('W1',1,()),('W1+E1',1,('E1',)),('W1+E2',1,('E2',)),('W1+E2+H5',1,('E2','H5')),('all_classes',1,('E1','E2')),('all',1,('E1','E2','H5'))]
    rewind_result=None
    def rewind(gs,entry):
        # q maps the labels' unknown root coordinates to their positions at t+1.
        nodes=0
        def dfs(t,q,gs):
            nonlocal nodes
            nodes+=1
            if nodes>5000:raise TimeoutError
            if t==0:
                st,_,pos=tied.solve(gs,[],rows,cls,10000)
                if st=='yes':return [q[v] for v in pos]
                return None
            c=data['W1'][t]
            i=next(i for i,g in enumerate(gs) if c in g[0][1])
            for j,inv in enumerate(invrows):
                prev=[inv[v] for v in q]
                opts=[o for o in gs[i] if cls[prev[o[1][c]]]==j]
                if not opts:continue
                small=gs.copy()
                small[i]=opts
                if t%5==1:
                    st,_,_=tied.solve(small,[],rows,cls,1000)
                    if st=='no':continue
                found=dfs(t-1,prev,small)
                if found is not None:return found
        try:return dfs(31,entry,gs)
        except TimeoutError:return None
    def test(start,extras):
        nonlocal rewind_result
        d0=[(1<<83)-1]*83
        for k in ('W1',*(v for v in extras if v!='H5')):
            for t in range(start if k=='W1' else 1,ends[k]):
                restrict(d0,data[k][t],states[k][t-1],cls[heads[k][t-1]])
        fits=caps=0
        witness=None
        for word in itertools.product(range(3),repeat=5):
            q=states['W1'][56]
            d=d0.copy()
            for c,j in zip(body[:5],word):
                restrict(d,c,q,j)
                q=advance(q,j)
            if not all(d):continue
            move=rel(states['W1'][31],q)
            links=[(c,b,move) for c,b in zip(data['W1'][32:57],body[5:])]
            groups=tied.components(d,links+(h5 if 'H5' in extras else []))
            result,_,pos=tied.solve(groups,[],rows,cls,100000)
            if result=='unknown':caps+=1
            if pos is None:continue
            fits+=1
            if start==32 and rewind_result is None:
                found=rewind(groups,states['W1'][31])
                if found is not None:
                    seq_all=data['W1'][1:57]+body
                    allh=base.replay(seq_all,found,rows,cls)
                    assert base.encrypt(allh,found,rows,cls)==seq_all
                    assert allh[31:56]==allh[61:86]
                    assert [cls[h] for h in allh[31:56]]==[cls[h] for h in heads['W1'][31:56]]
                    rewind_result=dict(root=found,word=word,heads=allh,
                        changed_early_classes=[t for t in range(1,32) if cls[allh[t-1]]!=cls[heads['W1'][t-1]]],
                        outside_widths={k:len(base.replay(v[1:],found,rows,cls)) for k,v in data.items() if k!='W1'})
            initial=[states['W1'][start-1][v] for v in pos]
            seq=data['W1'][start:57]+body
            hs=base.replay(seq,initial,rows,cls)
            assert base.encrypt(hs,initial,rows,cls)==seq
            assert hs[32-start:57-start]==hs[-25:]
            assert [cls[h] for h in hs[:57-start]]==[cls[h] for h in heads['W1'][start-1:]]
            assert tuple(cls[h] for h in hs[57-start:62-start])==word
            for k in extras:
                if k=='H5':
                    assert hs[30-start:57-start]==other['E2'][34:61]
                else:
                    if k==extras[0]:other={}
                    out=base.replay(data[k][1:ends[k]],pos,rows,cls)
                    assert base.encrypt(out,pos,rows,cls)==data[k][1:ends[k]]
                    assert [cls[h] for h in out]==[cls[h] for h in heads[k]]
                    other[k]=out
            if witness is None:witness=dict(start=start,root=initial,word=word,heads=hs)
        return dict(fits=fits,caps=caps,witness=witness)
    results={name:test(s,e) for name,s,e in configs}
    if results['local']['fits'] and results['W1']['fits']==results['W1']['caps']==0:
        lo,hi=1,32
        while hi-lo>1:
            mid=(lo+hi)//2
            r=test(mid,())
            results['start_'+str(mid)]=r
            if r['fits']:hi=mid
            elif not r['caps']:lo=mid
            else:break
        results['boundary']=[lo,hi]
    results["rewind"]=rewind_result
    return results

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
        pr=random.Random(2054)
        plant=base.encrypt(hs+pr.choices([h for h in range(83) if cls[h]>=0],k=5)+hs[31:56],root,rows,cls)[56:]
        for kind,b in [('plant',plant),('target',data['W1'][57:87])]:
            r=evaluate(data,deck,rows,cls,b)
            print(name,kind,{k:(v['fits'],v['caps']) if isinstance(v,dict) and 'fits' in v else (bool(v) if k=='rewind' else v) for k,v in r.items()},flush=True)
            if kind=='plant':assert all(v['fits'] for k,v in r.items() if k!='rewind')
            results[name+'_'+kind]=r
    files=[base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        scope='Raw header-inclusive; start is first W1 read. W1[32:57) identical inputs to [62:87). Early W1/E1/E2 fitted classes used only for stated start and panels; H5 links optional. All exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

