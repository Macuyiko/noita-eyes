"""Construct finite commuting actions from the two-dimensional position equations."""
from pathlib import Path
import hashlib
import itertools
import json
from anonymous_guarded_overlap import make

HERE=Path(__file__).resolve().parent
LATTICES=sorted((a*c,a,b,c) for a in range(1,84) for c in range(1,84//a+1) if a*c<=83 for b in range(a))


def reduce(v,lattice):
    _,a,b,c=lattice;x,y=v
    return (x-b*(y//c))%a*c+y%c


def pieces(args):
    ct,starts,ends,classes,tokens=args
    graph={}
    for p,(start,stop) in enumerate(zip(starts,ends)):
        x=y=0
        for t in range(start,stop):
            g=int(classes[t]);h=int(tokens[t])
            for u,v,dx,dy in [(('c',p,int(ct[t])),('h',h),x,y),(('h',h),('r',h),1-g,g)]:
                graph.setdefault(u,[]).append((v,dx,dy))
                graph.setdefault(v,[]).append((u,-dx,-dy))
            x+=1-g;y+=g
    seen={}
    out=[]
    for root in graph:
        if root in seen:continue
        pos={root:(0,0)};rel=set();stack=[root]
        while stack:
            u=stack.pop();x,y=pos[u]
            for v,dx,dy in graph[u]:
                target=x+dx,y+dy
                if v not in pos:pos[v]=target;stack.append(v)
                elif pos[v]!=target:rel.add((target[0]-pos[v][0],target[1]-pos[v][1]))
        seen.update(pos)
        neq=[]
        for u,v in itertools.combinations(pos,2):
            if (u[:2]==v[:2] and u[0]=='c') or {u[0],v[0]}=={'h','r'} or (u[0]==v[0]=='h' and 46 in (u[1],v[1])):
                neq.append((pos[u][0]-pos[v][0],pos[u][1]-pos[v][1]))
        out.append((pos,rel,set(neq)))
    return out


def layouts(args):
    out=[]
    for pos,rel,neq in pieces(args):
        possible=next((lat for lat in LATTICES if all(reduce(v,lat)==0 for v in rel) and all(reduce(v,lat)!=0 for v in neq)),None)
        if possible is None:return [],None
        out.append((pos,possible))
    return out,sum(lat[0] for _,lat in out)


def replay(args,parts):
    ct,starts,ends,classes,tokens=args
    rows=[list(range(83)),list(range(83))]
    pos={};base=0
    for nodes,lat in parts:
        size,a,b,c=lat
        for i in range(size):
            x,y=divmod(i,c)
            rows[0][base+i]=base+reduce((x+1,y),lat)
            rows[1][base+i]=base+reduce((x,y+1),lat)
        pos.update({u:base+reduce(v,lat) for u,v in nodes.items()});base+=size
    roots=[];heads={u[1]:x for u,x in pos.items() if u[0]=='h'}
    assert all(rows[int(i==46)][h] not in heads.values() for i,h in heads.items())
    assert all(rows[0][rows[1][i]]==rows[1][rows[0][i]] for i in range(83))
    for p,(start,end) in enumerate(zip(starts,ends)):
        deck=[None]*83
        for u,h in pos.items():
            if u[:2]==('c',p):deck[h]=u[2]
        it=iter(sorted(set(range(83))-set(deck)))
        deck=[next(it) if x is None else x for x in deck]
        assert sorted(deck)==list(range(83))
        roots.append(deck.copy())
        for t in range(start,end):
            h=heads[int(tokens[t])];assert deck[h]==ct[t]
            nxt=deck.copy()
            for i,j in enumerate(rows[int(classes[t])]):nxt[j]=deck[i]
            deck=nxt
    return dict(rows=rows,roots=roots,heads=heads,orbitSizes=[lat[0] for _,lat in parts])


def main():
    src=HERE.parent/'data/corpus.json';data=json.loads(src.read_bytes())['full']
    rows=[data[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    previous=HERE/'overlap_three_step.json'
    audit=[];witness=None;replayed=0
    for result in json.loads(previous.read_bytes())['results']:
        if result['budget']!=2:continue
        later=result['later']
        for chosen in result['survivors']:
            args=make(rows,[(10,0),(later,2)],True)
            for i in chosen:
                m=args[-1]==i;args[-1][m]=46;args[-2][m]=1
            parts,size=layouts(args)
            audit.append((later,chosen,size))
            if size is not None and size<=83:
                key=replay(args,parts)
                replayed+=1
                if witness is None:
                    next_cells=[]
                    for p,(name,end) in enumerate([('E4',102),('W4',105),('E5',103)]):
                        deck=key['roots'][p].copy()
                        for t in range(args[1][p],args[2][p]):
                            g=args[4][t]==46
                            nxt=deck.copy()
                            for i,j in enumerate(key['rows'][int(g)]):nxt[j]=deck[i]
                            deck=nxt
                        label=data[name][end]
                        next_cells.append(dict(panel=name,raw=end,ct=label,slot=deck.index(label),readable=deck.index(label) in key['heads'].values()))
                    witness=dict(later=later,chosen=chosen,key=key,nextCells=next_cells,keyHash=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
    print('finite',audit,'witness',bool(witness))
    files=(src,previous,Path(__file__))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(audit=audit,replayed=replayed,witness=witness,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
