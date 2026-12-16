from branch_extend import *
from collections import defaultdict
F=Path(__file__)
J=F.with_name('branch_swap.json')
cases=[frozenset(map(tuple,e)) for e in json.loads(J.read_bytes())['kept']]
rows={k:D[k][25:]for k in ('E1','W1','E2')}
def tokens():
    g={(k,t):{(k,t)}for k,r in rows.items()for t in range(25,len(r)+25)}
    for a,b in trim():
        if a not in g:continue
        s=g[a]|g[b]
        for x in s:g[x]=s
    return {x:min(v)for x,v in g.items()}
T=tokens()
def graph(e,rs):
    links=defaultdict(list);edges=set();heads=[];land=[]
    for k,r in rs.items():
        past=()
        for t,c in enumerate(r):
            h=T[k,t+25];node=(past,c)
            links[node].append((h,t));links[h].append((node,-t))
            b=(k,t+25)in e
            heads.append((h,b))
            if b:
                after=past+(t,)
                for label in range(83):edges.add(((past,label),(after,label),t))
                past=after
            land.append(((past,c),t+1))
    pos={};n=0
    for v in list(links)+sorted({x for a,b,t in edges for x in (a,b)}):
        if v in pos:continue
        pos[v]=(n,0);stack=[v]
        while stack:
            a=stack.pop()
            for b,d in links[a]:
                val=(n,(pos[a][1]+d)%83)
                if b in pos:
                    if pos[b]!=val:return 'phase'
                else:pos[b]=val;stack.append(b)
        n+=1
    slots=[(v[0],x)for v,x in pos.items()if isinstance(v[0],tuple)]
    if len(set(slots))!=len(slots):return 'collision'
    a,b=({pos[h] for h,z in heads if z==j}for j in range(2))
    if a&b:return 'flag'
    if any((pos[h][0],(pos[h][1]+t)%83)in a|b for h,t in land):return 'guard'
    E=[]
    for x,y,t in sorted(edges):
        i,p=pos[x];j,q=pos[y];E.append((i,j,(p+t)%83,(q+t)%83))
    return n,E
def offset(g,pair=(0,0,0)):
    n,edges=g
    E=sorted(set((i,j,(p-q)%83)for i,j,p,q in edges))
    return f'{n} {len(E)} {pair[1]} {pair[2]} {pair[0]}\n'+'\n'.join(' '.join(map(str,x))for x in E)
def physical(g,pairs):
    n,E=g
    return '\n'.join([f'{n} {len(E)} {len(pairs)}']+[' '.join(map(str,x))for x in E]+[' '.join(pair.split(',')[1:]) for pair in pairs])
def batch(seq,exe='offset'):
    if not seq:return []
    out=subprocess.check_output(['tmp/phrase_'+exe+'.exe'],input=(str(len(seq))+'\n'+'\n'.join(seq)+'\n').encode()).decode().splitlines()
    assert len(out)==len(seq)
    return [x.split()for x in out]
if __name__=='__main__':
    G=[graph(e,rows) for e in cases]
    print(Counter(x if isinstance(x,str)else 'ok' for x in G),flush=True)
    ok=[i for i,g in enumerate(G) if not isinstance(g,str)]
    out=batch([offset(G[i])for i in ok])
    print(len(out),sum(map(len,out)),sum(map(bool,out)),flush=True)
    res={i:p for i,p in zip(ok,out) if p}
    F.with_suffix('.json').write_text(json.dumps(res))
