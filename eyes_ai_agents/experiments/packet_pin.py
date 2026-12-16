from column_orbit import *
import subprocess,math
V=Path(__file__);J=V.with_name('late_verify.json')
B=V.parents[1]/'tmp/packet_pin.exe'
ev={'W2':[9],'E2':[67],'W1':[25,60],'W3':[6],'E4':[7],'W4':[7]}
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
    assert shuffle[0] not in H and shuffle[67]==34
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
WEAK="--weak" in sys.argv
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
                p=[(order.index(i)-order.index(67)+34)%83 for i in range(83)]
                if p[0] not in key[2]:break
            rows=replay(key,p)
            jobs+=build(rows,p)[0]
            plants.append(sha(json.dumps([rows,p]).encode()))
target,n=build(D)
print('reached',n,flush=True)
def run(jobs):
    out=subprocess.run([B],input=jobs,text=True,capture_output=True,check=True)
    print(out.stdout,flush=True)
    rows=[list(map(int,l.split())) for l in out.stdout.splitlines() if not l.startswith("candidate")]
    survivors.extend([list(map(int,l.split()[1:])) for l in out.stdout.splitlines() if l.startswith("candidate")])
    assert rows[0][1]==math.comb(83,4)*96 and rows[1][1]==math.comb(83,5)*8
    return rows
survivors=[]
res=run(jobs+target)
V.with_name('packet_weak.json' if WEAK else 'packet_pin.json').write_text(json.dumps(dict(weak=WEAK,survivors=sorted(survivors),hashes={x.name:sha(x.read_bytes()) for x in (C,J,V,V.with_suffix('.cpp'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'),B)},seed=2181,controls=plants,coordinates='raw zero-based header inclusive [0,end)',ends=ends,triggers=ev,reached=n,result=res))+'\n')
