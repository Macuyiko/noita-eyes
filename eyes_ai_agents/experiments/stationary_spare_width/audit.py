from ties import spec,components
from check import HERE,ROOT,encode,load_corpus
from collections import defaultdict
from itertools import combinations
import random,json,hashlib
def literal_tokens(rows,h):
    labels=[v for v in range(83) if v!=h];streams={}
    for name,row in rows.items():
        deck=labels[:];spare=h;out=[]
        for c in row:
            i=deck.index(c);out.append(labels[i]);deck[i],spare=spare,c
        streams[name]=out
    return streams
def edges(words,chosen,begin,trim):
    return [(words[b][j+t-begin],words[a][i+t-begin],j-i,(label,t)) for label,a,i,b,j,n in chosen for t in range(trim,n)]
def conflict(E):
    adj=defaultdict(list)
    for x,y,d,cell in E:
        adj[x].append((y,d,cell));adj[y].append((x,-d,cell))
    for start in adj:
        cur=[(start,0,[])];reached={0:start}
        for _ in range(6):
            nxt=[]
            for x,pos,path in cur:
                for y,d,cell in adj[x]:
                    z=pos+d;new=path+[(x,y,d,*cell)]
                    if z in reached:
                        if reached[z]!=y:
                            old=paths[z] if z else []
                            assert sum(v[2] for v in old)==sum(v[2] for v in new)
                            return [start,old,new]
                    else:
                        if not path and len(reached)==1:paths={}
                        reached[z]=y;paths[z]=new;nxt.append((y,z,new))
            cur=nxt
    return None
def run():
    ties=json.loads((HERE/'ties.json').read_text());certs={};lengths={}
    for begin in (0,1):
        rows={k:r[begin:] for k,r in load_corpus().items()}
        for h in range(83):
            if h in [r[0] for r in rows.values()]:continue
            words=literal_tokens(rows,h)
            for trim in (0,1):
                for size in (1,2):
                    for chosen in combinations(spec,size):
                        tag=f'{begin}/{trim}/'+' '.join(p[0] for p in chosen)
                        if h in ties[tag]:continue
                        E=edges(words,chosen,begin,trim);w=conflict(E)
                        certs[f'{tag}/{h}']=w
                        if w:
                            for route in w[1:]:
                                at=w[0]
                                for x,y,d,label,t in route:
                                    assert x==at and ((x,y,d,(label,t)) in E or (y,x,-d,(label,t)) in E)
                                    at=y
                            assert (w[1][-1][1] if w[1] else w[0])!=w[2][-1][1]
                            lengths[tag]=max(lengths.get(tag,0),sum(map(len,w[1:])))
    print('certificates',len(certs),'missing',sum(w is None for w in certs.values()),lengths)
    rng=random.Random(1038)
    for trial in range(30):
        key=list(range(83));rng.shuffle(key)
        reserve=list(range(1,83));rng.shuffle(reserve);shuffle=[0,*reserve]
        word=[rng.randrange(1,38) for _ in range(115)]
        rows={}
        for i,off in enumerate((0,3,5,35)):
            rows[str(i)]=encode([rng.randrange(1,38) for _ in range(off)]+word,key,shuffle)
        words=literal_tokens(rows,key[0]);E=[]
        for i,off in enumerate((3,5,35),1):
            E.extend((words[str(i)][off+t],words['0'][t],off,('test',t)) for t in range(115))
        assert conflict(E) is None and all(lens for _,_,lens in components([x[:3] for x in E],82))
    (HERE/'certificates.json').write_text(json.dumps(certs,separators=(',',':')))
if __name__=='__main__':run()
