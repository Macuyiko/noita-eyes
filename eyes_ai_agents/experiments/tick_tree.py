from tick_swap import *
from fresh_clock import ties
from wheel_header_coupling import opening_clauses
B=Path(__file__)
eq=[(u,v) for u,v,_,r in ties(D) if r]
assert len(eq)==60
def ctrl_data(d,start):
    r=random.Random(2201000+d+start*100)
    root=r.sample(range(83),83)
    a=next(x for x in range(2,81) if d not in (x,x-1))
    H={a-1,a}
    for x in r.sample(range(1,83),82):
        if x!=d and x-1 not in H and (x+1)%83 not in H:H.add(x)
    special={x for x in sorted(H) if r.randrange(2)}
    v={(k,i):[r.choice(sorted(H-{a}))]for k,row in D.items()for i in range(start,len(row))}
    for u,w in eq:
        for i in v:
            if v[i] is v[w] and i!=w:v[i]=v[u]
        v[w]=v[u]
    rows=[]
    for k,row in D.items():
        state=root[:];out=[]
        for i in range(start,len(row)):
            h=v[k,i][0];out.append(state[h])
            if h in special:state[0],state[d]=state[d],state[0]
            state=state[1:]+state[:1]
        rows.append(out)
    assert all(v[u]==v[w] for u,w in eq)
    return rows,root,H,special
def run(job):
    d,start,cap,ctrl=job
    if ctrl:rows,root,H,special=ctrl_data(d,start)
    else:rows=[row[start:]for row in D.values()]
    cnf,card,bad=build(rows,d)
    cells=[(k,i) for k,row in D.items() for i in range(start,len(row))]
    reads=[-z[0] for z in cnf if len(z)==2 and z[0]<-166 and 1<=z[1]<=83]
    assert len(reads)==83*len(cells)
    R={u:reads[i*83:i*83+83] for i,u in enumerate(cells)}
    events=[cl[2] for cl in cnf if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
    assert len(events)==len(cells)
    switches=dict(zip(cells,events))
    if not start:cnf.extend(opening_clauses(rows,d,card,events))
    # Equal input requires equal update, even before a card has been assigned.
    for u,w in eq:
        i,j=switches[u],switches[w]
        cnf.extend(([-i,j],[i,-j]))
        for x,y in zip(R[u],R[w]):
            cnf.extend(([-x,y],[x,-y]))
    with Cadical195(bootstrap_with=cnf) as s:
        if ctrl:
            for i,c in enumerate(root):
                s.add_clause([card(i,c)]);s.add_clause([i+1 if i in H else -i-1]);s.add_clause([84+i if i in special else -84-i])
        s.conf_budget(cap);ans=s.solve_limited()
        res=dict(d=d,start=start,status=str(ans),cap=cap,stats=s.accum_stats(),control=ctrl)
        if ans:
            model=set(s.get_model())
            key=[next(c for c in range(83) if card(i,c) in model) for i in range(83)]
            heads=[i for i in range(83) if i+1 in model];sw=[i for i in heads if 84+i in model]
            assert len(set(key))==83
            assert sum(((d-h if h in sw and h in (0,d) else h)-1)%83 in heads for h in heads)<=1
            if ctrl:assert key==root and H==set(heads) and set(sw)==special
            M={}
            for k,row in zip(D,rows):
                deck=key[:]
                for i,c in enumerate(row,start):
                    h=M[k,i]=deck.index(c);assert h in heads and R[k,i][h] in model
                    if h in sw:deck[0],deck[d]=deck[d],deck[0]
                    deck=deck[1:]+deck[:1]
            assert all(M[u]==M[w] for u,w in eq)
            res.update(key=key,heads=heads,sw=sw,hash=sha(json.dumps([rows,key,heads,sw]).encode()))
        if ctrl:assert ans
    print(d,start,ctrl,ans,res['stats']['conflicts'],flush=True)
    return res
if __name__=='__main__':
    sweep=len(sys.argv)>1
    pilot=[(d,start) for d in (1,2,7,21,41) for start in range(2)]
    cases=[(d,start)for d in range(1,42)for start in (0,1) if (d,start) not in pilot] if sweep else pilot
    jobs=[(d,start,115000,ctrl) for ctrl in [True,False] for d,start in cases if not ctrl or not sweep or d in (3,5,17,30,40)]
    with ProcessPoolExecutor(6) as pool:rec=list(pool.map(run,jobs))
    files=[Z,B,source,B.with_name('fresh_clock.py')]+[Z.parent/'faro_mirrors'/(x+'.py')for x in ['wheel_single_bad_pair','wheel_shared_scan','wheel_token_cnf','block_tree','wheel_header_coupling']]
    B.with_name('tick_tree_more.json' if sweep else 'tick_tree.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 or raw1 full to end, one possible double, 60 weak ties',results=rec))+'\n')
