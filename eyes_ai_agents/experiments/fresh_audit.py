from fresh_clock import *
Q=Path(__file__)
def plant(data,edges,h,rng):
    inputs={k:[rng.randrange(37) for x in r] for k,r in data.items()}
    for group in components(edges):
        head=rng.randrange(37)
        for k,t in group:inputs[k][t]=head
    steps=[rng.sample(range(83),83) for _ in range(5)]
    root=rng.sample(range(83),83)
    out={}
    for k,row in inputs.items():
        d=root[:];visible=list(range(83));seen=[];z=data[k][:h]
        for t in range(h,len(row)):
            x=visible[d[row[t]]];z.append(x)
            d=[d[i] for i in steps[t%5]]
            if x in seen:seen.remove(x)
            seen.insert(0,x)
            if len(seen)>=3:
                u,v,w=seen[0],seen[1],seen[-1]
                trans={u:v,v:w,w:u}
                visible=[trans.get(c,c) for c in visible]
        out[k]=z
    assert test(edges,admissible(out,h),5)
    return hashlib.sha256(json.dumps([steps,root,inputs]).encode()).hexdigest()
def audit_key(z,edges,data):
    if 'key' not in z:return
    h=z['h'];key=z['key']
    assert hashlib.sha256(json.dumps(key).encode()).hexdigest()==z['keyhash']
    root=key['root'];phase=key.get('phase',[0]*5)
    assert sorted(root)==list(range(83))
    swap={tuple(p):(x,y) for p,(x,y) in key['swaps']}
    assert all(x in p and y in p for p,(x,y) in swap.items())
    steps=[(1+phase[(t+1)%5]-phase[t])%83 for t in range(5)]
    for k,r in data.items():
        start=(h+phase[h%5])%83
        d=root[start:]+root[:start]
        out=[]
        for t,j in enumerate(z['pt'][k],h):
            c=d[j]
            if tuple(out) in swap:
                x,y=swap[tuple(out)]
                if c in (x,y):c=x+y-c
            out.append(c)
            s=steps[t%5];d=d[s:]+d[:s]
        want=r[h:].copy()
        if z['mode']=='mask' and k=='W1':want[85-h]=56
        assert out==want
    bad=[(u,v) for u,v,*_ in edges if z['pt'][u[0]][u[1]-h]!=z['pt'][v[0]][v[1]-h]]
    assert bad==([] if z['mode']=='mask' else [(('W1',64),('W1',94))])
    return dict(h=h,mode=z['mode'],steps=steps,table=len(swap),hash=z['keyhash'])
def main():
    data=json.loads(C.read_bytes())['full'];edges=ties(data)
    assert len(edges)==154 and sum(x[3] for x in edges)==60
    f=P.with_suffix('.json')
    reports=json.loads(f.read_bytes())['results']
    for z in reports:
        assert z['weak'] and not z['full'] and z['mask']==[56] and z['small']==[37,56]
        assert z['single_repairs']==[[['W1',64],['W1',94],'W1S',False]]
    rng=random.Random(2130)
    files=[P,Q,f,C]
    replays=[]
    for name in ('fresh_replay','fresh_phase'):
        path=P.with_name(name+'.json')
        files.extend([path,path.with_suffix('.py')])
        for z in json.loads(path.read_bytes())['records']:
            replay=audit_key(z,edges,data)
            if replay:replays.append(replay)
    assert len(replays)==4
    controls=[]
    for h in (0,1):
        for j in range(16):
            p=rng.sample(range(83),83)
            fake={k:[p[c] for c in r] for k,r in data.items()}
            assert masked(fake,h,edges,5)==[p[56]]
            controls.append([h,p[56],plant(data,edges,h,rng)])
    past=[e for e in edges if all(k!='W1' or t<=85 for k,t in e[:2])]
    rem=[masked(data,h,past,5) for h in (0,1)]
    print(replays,[len(v) for v in rem])
    Q.with_suffix('.json').write_text(json.dumps(dict(frame='Exposed raw h inclusive through end, zero based, only W1[85] changed in counterfactual mask replays. All 154 proposed ties fixed before replacements.',seed=2130,controls=controls,replays=replays,without_later_W1_ties=rem,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files}),indent=2))
if __name__=='__main__':main()

