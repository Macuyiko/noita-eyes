from pathlib import Path
import json,sys,random,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/eyes_bit_wiring'))
from fit import getmaps,graph
def mul(a,b,m):
    v=0;pol={7:0x83,8:0x11b}[m]
    while b:
        if b&1:v^=a
        a<<=1
        if a>>m:a^=pol
        b>>=1
    return v
def action(x,m,k):
    a,e,b=k
    for i in range(e):x=mul(x,x,m)
    return mul(a,x,m)^b
def make(name,maps):
    group=graph(maps[:2])[0][0]
    main=set(group)
    start=next((a,b) for a,b in maps[0] if a in main and a!=b)
    out=[f'{start[0]} {start[1]}']
    for mp in maps:
        out.append(str(len(mp)));out.extend(f'{a} {b}' for a,b in mp)
    (HERE/(name+'.in')).write_text('\n'.join(out))
def main():
    m=getmaps()
    make('pair',m[:2]+[[]]);make('full',m)
    rng=random.Random(1029)
    while True:
        chart=rng.sample(range(128),83);rev={v:i for i,v in enumerate(chart)}
        keys=[(rng.randrange(1,128),rng.randrange(7),rng.randrange(128)) for _ in range(3)]
        ms=[]
        for key in keys:
            edges=[(i,rev[y]) for i,x in enumerate(chart) if (y:=action(x,7,key)) in rev]
            rng.shuffle(edges);ms.append(edges[:32])
        main=set(graph(ms[:2])[0][0])
        if len(main)>=20 and sum(a in main and b in main for a,b in ms[2])>=3:break
    make('plant',ms);(HERE/'plant.json').write_text(json.dumps(dict(chart=chart,keys=keys)))
if __name__=='__main__':main()
