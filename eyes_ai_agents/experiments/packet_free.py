from column_orbit import *
import subprocess,math
V=Path(__file__);J=V.with_name('late_verify.json')
B=V.parents[1]/'tmp/packet_free.exe'
ev={'E2':[67],'W1':[25,60],'W3':[6],'E4':[7],'W4':[7]}
ends={k:len(D[k]) if k in ('E2','W1') else 25 for k in ev}
def build(rows,p=None):
    pos={}
    for k,ts in ev.items():
        for i in range(ends[k]):
            ticks=[-1]+[t for t in ts if t<i]+[i]
            ds=[b-a-1 for a,b in zip(ticks,ticks[1:])]
            pos[k,i]=[rows[k][i]]+ds+[-1]*(3-len(ds))
    edges=[([-1]*4,pos[k,i]) for k,ts in ev.items() for i in ts]
    reached={v[0] for _,v in edges}
    todo=[(pos[u],pos[v]) for u,v,d in fixed]
    if not WEAK:todo+=[(pos[g[0]],pos[v]) for g in cells.values() for v in g[1:]]
    while True:
        for i,(a,b) in enumerate(todo):
            if a[0] in reached or b[0] in reached:
                todo.pop(i)
                if a[0] not in reached:a,b=b,a
                reached.add(b[0]);edges.append((a,b));break
        else:break
    obs=[v for (k,i),v in pos.items() if i not in ev[k]]
    line=[int(p is None),len(edges),len(obs)]+sum((a+b for a,b in edges),[])+sum(obs,[])+(p or [])
    return ' '.join(map(str,line))+'\n',len(reached)
def replay(key,shuffle):
    deck,p,H=key;out={}
    assert shuffle[0] not in H
    for k,ts in ev.items():
        a=deck.copy();b=deck.copy();out[k]=[]
        for t,c in enumerate(D[k][:ends[k]]):
            h=a.index(c);assert (h==0)==(t in ts) and h in H
            out[k].append(b[h])
            if h:a=a[1:]+a[:1];b=b[1:]+b[:1]
            else:
                a=[a[p.index(i)] for i in range(83)]
                b=[b[shuffle.index(i)] for i in range(83)]
    return out
import sys
WEAK=True
rng=random.Random(2181)
keys=[x['key'] for x in json.loads(J.read_bytes())['results'][-3:]]
jobs='';plants=[]
for key in keys:
    assert replay(key,key[1])=={k:D[k][:ends[k]] for k in ev}
    jobs+=build(D,key[1])[0]
    for k in [4,5]:
        for _ in range(8):
            while True:
                cuts=sorted(rng.sample(range(83),k))
                parts=[[i%83 for i in range(a,b)] for a,b in zip(cuts,cuts[1:]+[83+cuts[0]])]
                rng.shuffle(parts)
                if k==4:
                    for part in parts:
                        if rng.randrange(2):part.reverse()
                order=sum(parts,[])
                shift=rng.randrange(83)
                p=[(order.index(i)-order.index(67)+shift)%83 for i in range(83)]
                if p[0] not in key[2]:break
            rows=replay(key,p)
            jobs+=build(rows,p)[0]
            plants.append(sha(json.dumps([rows,p]).encode()))
target,n=build(D)
print('reached',n,flush=True)
def run(jobs):
    out=subprocess.run([B],input=jobs,text=True,capture_output=True,check=True)
    print([l for l in out.stdout.splitlines() if not l.startswith('candidate')],flush=True)
    rows=[list(map(int,l.split())) for l in out.stdout.splitlines() if not l.startswith("candidate")]
    survivors.extend([list(map(int,l.split()[1:])) for l in out.stdout.splitlines() if l.startswith("candidate")])
    assert rows[0][1]==math.comb(83,4)*96*83 and rows[1][1]==math.comb(83,5)*8*83
    return rows
survivors=[]
import sys
if '--gen' in sys.argv:
    vals=list(map(int,target.split()))
    nedge,nobs=vals[1:3]
    obs=[vals[i:i+4] for i in range(3+nedge*8,len(vals),4)]
    def f(v):
        c,a,b,d=v
        z=f'm(r{c}-{a})'
        for t in (b,d):
            if t>=0:z=f'm(p[{z}]+cut-{t})'
        return z
    def g(h,v):
        c,a,b,d=v
        for t in (d,b):
            if t>=0:h=f'q[m({h}+{t}-cut)]'
        return f'm({h}+{a})'
    code=['int zero=m(p[0]+cut); if(!zero)return false;','mask H=1,U=0;']
    reached=set()
    for i in range(nedge):
        a=vals[3+i*8:7+i*8];b=vals[7+i*8:11+i*8]
        c=b[0]
        z=g('0' if a[0]<0 else f(a),b)
        if c in reached:code.append(f'if(r{c}!={z})return false;')
        else:
            reached.add(c)
            code.append(f'int r{c}={z};if(U>>r{c}&1)return false;U|=mask(1)<<r{c};')
            for v in obs:
                if v[0]==c:code.append('{int h='+f(v)+';if(!h||h==zero)return false;H|=mask(1)<<h;}')
            code.append('if(H&(H>>1))return false;')
    code.append('return __builtin_popcountll(H)+__builtin_popcountll(H>>64)<=37;')
    V.with_suffix('.inc').write_text(chr(10).join(code))
    sys.exit(0)
res=run(jobs+target)
V.with_name('packet_free.json').write_text(json.dumps(dict(weak=WEAK,survivors=sorted(survivors),hashes={x.name:sha(x.read_bytes()) for x in (C,J,V,V.with_suffix('.cpp'),V.with_suffix('.inc'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'),B)},seed=2181,controls=plants,coordinates='raw zero-based header inclusive [0,end)',ends=ends,triggers=ev,reached=n,result=res))+'\n')
