from lag_join import *
g=Path(__file__)
def inspect(k,i,seq,s):
    prev,*tape=seq
    assert all(0<=x<37 for x in seq)
    r=D[k];end=i+len(tape)
    addr,states=trace(s,tape,prev)
    loc=dict(zip(addr,r[i:end]))
    assert len(set(loc.values()))==len(loc) and [loc[u]for u in addr]==r[i:end]
    last=move(states[-1],s,tape[-1],tape[-2])
    free=sorted(set(range(83))-set(loc.values()))
    deck=[loc[x]if x in loc else free.pop()for x in range(83)]
    d=deck[:];p=prev
    hist={};t={j:h for j,h in enumerate(seq,i-1)}
    for j,h in enumerate(tape,i):
        hist[j]=d[:]
        assert d[h]==r[j]
        d[h],d[p]=d[p],d[h]
        d=d[-s:]+d[:-s];p=h
    assert d==[deck[x]for x in last]
    if k=='W1':
        assert t[31]==(t[29]+2*s)%83 and t[61]==(t[58]+3*s)%83
        assert t[31]!=t[61] and t[32]not in (t[31],t[61])
        assert hist[32][t[31]]==21 and hist[62][t[61]]==64
    else:
        assert hist[37][t[36]]==40 and hist[72][t[71]]==0
        assert t[36]==(t[34]+2*s)%83
    a=last[:];p=tape[-1];forced=[]
    for j in range(end,end+9):
        h=t[j-(30 if k=='W1'else 35)]
        forced.append((j,loc.get(a[h]),r[j]))
        a=move(a,s,h,p);p=h
    # Propagate all placements until failure, stopping at 25000 states
    active=[(last,tape[-1],loc)]
    branches=[]
    for j in range(end,len(r)):
        nxt=[]
        for row,prior,mapping in active:
            for h in range(37):
                x=row[h]
                if x in mapping:
                    if mapping[x]!=r[j]:continue
                    other=mapping
                elif r[j]in mapping.values():continue
                else:other={**mapping,x:r[j]}
                nxt.append((move(row[:],s,h,prior),h,other))
            if len(nxt)>25000:break
        branches.append((j,r[j],len(nxt)))
        active=nxt
        if not active or len(nxt)>25000:break
    valid=[]
    for test in range(37):
        ids,_=trace(s,tape,test)
        if len(set(ids))==len(set(r[i:end]))==len(set(zip(ids,r[i:end]))):valid.append(test)
    print('predecessors',valid)
    print(k,s,'tied',forced,'untied',branches)
    return dict(start=i,end=end,previous=prev,inputs=tape,deck=deck,previous_options=valid,bound=sorted(loc),tied=forced,untied=branches)
def main():
    for line in g.with_suffix('.txt').read_text().splitlines():
        s,rep,t,c,*v=map(int,line.split())
        if c:continue
        w=inspect('W1',29,v[:59],s)
        e=inspect('E2',34,v[59:],s)
        common=w['inputs'][3:28]
        assert common==w['inputs'][33:58]==e['inputs'][3:28]==e['inputs'][38:63]
        print('common',common)
        return dict(s=s,rep=rep,t=t,W1=w,E2=e)
if __name__=='__main__':
    out=main()
    assert out['W1']['previous_options']==[4] and out['s']==38
    assert out['E2']['untied'][-1]==(100,77,0)
    d=out['E2']['deck'][:];p=out['E2']['previous']
    for i in range(34,100):
        h=d.index(D['E2'][i]);assert h<37
        d=move(d,38,h,p);p=h
    assert d[68]==77
    out['E2']['raw100_slot']=68
    out['coordinates']='raw zero-based header-inclusive half-open, previous at start-1'
    files=[C,g]+[g.with_name(x)for x in ['lag_join.py','lag_join.json','lag_bridge.cpp','lag_repair.cpp','lag_repair.txt','branch_phase.py','branch_min.py']]
    out['hashes']={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files}
    for v in ('W1','E2'):
        out[v]['key_sha256']=hashlib.sha256(json.dumps([out[v][k]for k in ('deck','previous','inputs')]).encode()).hexdigest()
    g.with_suffix('.json').write_text(json.dumps(out,indent=2))
