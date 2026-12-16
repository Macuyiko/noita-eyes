import array,gzip,os,subprocess,tempfile
from run import A,G,N,ALL,D,FILE,census,emit,random,json,hashlib,Path
H=lambda b:hashlib.sha256(b).hexdigest()

def literal(rows,left,w,e):
    dom=[set(range(N)) for _ in range(N)];frames=[]
    for row,mask,first in zip(rows,(w,e),(left[0][0],left[1][0])):
        f=list(range(N))
        for t,c in enumerate(row):
            z=(mask>>t)&1;dom[c].intersection_update(f[:1] if z else f[1:37]);f=[f[j] for j in (G if z else A)]
        dom[first].intersection_update(f[:37]);frames.append(f)
    if not all(dom):return False
    singles=[next(iter(s)) for s in dom if len(s)==1];occupied=set(singles)
    if len(occupied)!=len(singles):return False
    for s in dom:
        if len(s)>1:s.difference_update(occupied)
    h=dict(zip(frames[1],frames[0]));inv={v:k for k,v in h.items()};edges=list(set(zip(left[1],left[0])));remain=set(x for edge in edges for x in edge)
    while remain:
        c=min(remain);todo=[c];group={c}
        while todo:
            u=todo.pop()
            for x,y in edges:
                if u in (x,y):
                    for v in (x,y):
                        if v not in group:group.add(v);todo.append(v)
        for s in dom[c]:
            assigned={c:s}
            for _ in group:
                for x,y in edges:
                    if x in assigned:assigned.setdefault(y,h[assigned[x]])
                    if y in assigned:assigned.setdefault(x,inv[assigned[y]])
            if len(set(assigned.values()))==len(group) and all(v in dom[k] for k,v in assigned.items()) and all(assigned[y]==h[assigned[x]] for x,y in edges if x in group):break
        else:return False
        remain-=group
    return True

def main():
    raw=FILE.read_bytes();p=json.loads(raw)['full'];assert sum(map(len,p.values()))==1036;rows=[p['W4'][21:34],p['E5'][21:33]];left=[p['W4'][34:67],p['E5'][33:66]];rng=random.Random(118890);rho=rng.sample(range(N),N);sets=[('Eyes',rows,left,None),('rename',[[rho[c] for c in r] for r in rows],[[rho[c] for c in r] for r in left],None)];r2=random.Random(118891)
    for i in range(2):
        deck=rng.sample(range(N),N);hs=[[0 if rng.random()<.2 else rng.randrange(1,37) for _ in r] for r in rows];shared=[0 if r2.random()<.2 else r2.randrange(1,37) for _ in range(33)];ct=[emit(deck,h+shared) for h in hs];sets.append((f'plant{i}',[v[:len(h)] for v,h in zip(ct,hs)],[v[len(h):] for v,h in zip(ct,hs)],[sum((x==0)<<j for j,x in enumerate(h)) for h in hs]))
    res={'hashes':{f.name:H(f.read_bytes()) for f in [FILE,D/'transport.cpp',Path(__file__),D/'TRANSPORT_PLAN.md',D/'run.py']},'cases':{}}
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        d=Path(tmp);(d/'s.cpp').write_bytes((D/'transport.cpp').read_bytes())
        def run(*args):return subprocess.check_output(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',args[0],'sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06',*args[1:]],text=True,timeout=190)
        run('g++','-O3','-std=c++17','s.cpp','-o','scan')
        for name,rs,ls,truth in sets:
            job=[]
            for row,lf in zip(rs,ls):
                masks=census(row);job+= [len(row),*row,lf[0],len(masks),*masks]
            job += [v for edge in zip(ls[1],ls[0]) for v in edge];(d/'in').write_text(' '.join(map(str,job)));total,unary,passed=map(int,run('timeout','180','./scan').split());buf=(d/'pairs').read_bytes();arr=array.array('I');arr.frombytes(buf);assert len(arr)==passed and (truth is None or ((truth[0]<<12)|truth[1]) in arr)
            samples=[list(map(int,l.split())) for l in (d/'sample').read_text().splitlines()];assert all(literal(rs,ls,w,e)==bool(y) for w,e,y in samples)
            if arr:assert literal(rs,ls,arr[0]>>12,arr[0]&4095)
            if name=='Eyes':(D/'candidate_masks.u32.gz').write_bytes(gzip.compress(buf,mtime=0))
            res['cases'][name]=dict(total=total,unary=unary,passed=passed,mask_sha=H(buf),sample_checks=len(samples),first_masks=[arr[0]>>12,arr[0]&4095] if arr else None);print(name,res['cases'][name],flush=True)
    assert res['cases']['Eyes']==res['cases']['rename'];(D/'transport.json').write_text(json.dumps(res,indent=2))

if __name__=='__main__':main()
