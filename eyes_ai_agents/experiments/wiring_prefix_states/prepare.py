from pathlib import Path
import hashlib,itertools,json,random,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=HERE.parent/'eyes_bit_wiring'
sys.path.insert(0,str(OLD))
from fit import getmaps,specs,action,inverse
def setup():
    a,b,chart=[list(map(int,r.split())) for r in (OLD/'full_witness.txt').read_text().splitlines()]
    maps=getmaps()[:2];pinned=sorted({x for m in maps for edge in m for x in edge})
    group=[tuple(range(8))];ids={group[0]:0}
    for p in group:
        for q in (a,b):
            w=tuple(q[i] for i in p)
            if w not in ids:ids[w]=len(group);group.append(w)
    M=[[ids[tuple(p[i] for i in q)] for q in group] for p in group]
    I=[ids[tuple(inverse(list(p)))] for p in group]
    assert [[i for i,p in enumerate(group) if all(action(p,chart[x])==chart[y] for x,y in m)] for m in maps]==[[1],[2]]
    return chart,pinned,group,M,I
def main():
    chart,pinned,group,M,I=setup();rest=sorted(set(range(83))-set(pinned))
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][k] for k in data['names']]
    switches=[]
    for weight in [0,2,4]:
        fixed={x for x in pinned if chart[x].bit_count()==weight}
        num=sum(chart[x].bit_count()==weight for x in rest)
        for choice in itertools.combinations(rest,num):
            cls=fixed|set(choice);switches.append([int(x in cls) for x in range(83)])
    assert len(switches)==2625
    # Positive control: change all free slots by a seeded permutation; preserve given 58.
    rng=random.Random(102300);chart2=chart.copy();filler=rng.sample(rest,len(rest))
    for i,x in enumerate(rest):chart2[x]=chart[filler[i]]
    codebook=[chart2.index(0)]+rng.sample([x for x in range(83) if chart2[x]],36)
    select=[int(v.bit_count()==4) for v in chart2]
    cls_id=switches.index(select)
    by=[[x for x in codebook if select[x]==s] for s in [0,1]];assert all(by)
    # Grow exact-length prefix paths; choose a predecessor independently at every depth.
    history=[{0:None}]
    for t in range(71):
        layer={};paths=[(M[z][move],z,move-1) for z in history[-1] for move in [1,2]];rng.shuffle(paths)
        for end,prev,cl in paths:layer[end]=(prev,cl)
        history.append(layer)
    ws=[rng.choices(codebook,k=len(r)) for r in rows]
    for k,(left,s,right,t,L) in enumerate(specs[:2]):
        i,j=data['names'].index(left),data['names'].index(right)
        u=rng.choice([v for v in history[s] if M[k+1][v] in history[t]])
        for n,ln,state in [(i,s,u),(j,t,M[k+1][u])]:
            for x in range(ln,0,-1):
                prev,cl=history[x][state];ws[n][x-1]=rng.choice(by[cl]);state=prev
            assert state==0
        ws[j][t:t+L]=ws[i][s:s+L]
    control=[]
    for word in ws:
        st=0;out=[]
        for x in word:
            out.append(chart2.index(action(group[st],chart2[x])));st=M[st][1+select[x]]
        control.append(out)
    for k,(left,s,right,t,L) in enumerate(specs[:2]):
        i,j=data['names'].index(left),data['names'].index(right)
        assert all(action(group[k+1],chart2[x])==chart2[y] for x,y in zip(control[i][s:s+L],control[j][t:t+L]))
    (HERE/'control.json').write_text(json.dumps(dict(chart=chart2,codebook=codebook,switch=cls_id,words=ws,rows=control),separators=(',',':')))
    (HERE/'switches.json').write_text(json.dumps(switches,separators=(',',':')))
    for name,pages in [('actual',rows),('plant',control)]:
        with (HERE/(name+'.in')).open('w') as f:
            for r in pages:print(len(r),*r,file=f)
            for spec in specs[:2]:print(data['names'].index(spec[0]),spec[1],data['names'].index(spec[2]),spec[3],file=f)
            for r in M:print(*r,file=f)
            print(*I,file=f);print(len(switches),file=f)
            for r in switches:print(''.join(map(str,r)),file=f)
            for p in group:print(*(chart.index(action(p,chart[x])) if x in pinned else -1 for x in range(83)),file=f)
if __name__=='__main__':main()
