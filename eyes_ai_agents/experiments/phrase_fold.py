from pathlib import Path
import json,random,hashlib,itertools
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
def words(edit=16):
    A=tuple(range(24));X=tuple(range(24,28));Y=tuple(range(28,37));B=tuple(range(37,42));p=tuple(range(42,65));c=(65,66,67);end=tuple(range(68,80))
    words={'W1':A+X+B+p+X+c+p+X+end,'E2':A+Y+B+p+Y+c+p+Y+end}
    if edit is not None:
        z=(80,81,82,83);t=(84,85)
        q=p[:edit]+(86,)+p[edit+1:]
        words['E1']=A+z+B+q+t+c+q+t+end
    return words
def fold(W,rows,n=83,classes=None,unique=False):
    # Nodes represent slots occupied by card c at a given moment.
    parent=[];arcs=[];size=[];pos={};actions={};todo=[]
    def node():
        i=len(parent);parent.append(i);arcs.append({});size.append(1);return i
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def connect(x,a,y):
        for u,v,b in ((x,y,a),(y,x,~a)):
            if b in arcs[u]:todo.append((v,arcs[u][b]))
            else:arcs[u][b]=v
    root=[node() for _ in range(n)]
    for k,w in W.items():
        state=root
        assert len(w)==len(rows[k])
        for i,(h,c) in enumerate(zip(w,rows[k])):
            pos[k,i]=state;todo.append((state[c],actions.setdefault(h,state[c])))
            nxt=[node() for _ in range(n)]
            for a,b in zip(state,nxt):connect(a,h if classes is None else classes[h],b)
            state=nxt
        pos[k,len(w)]=state
    while todo:
        a,b=todo.pop();a=find(a);b=find(b)
        if a==b:continue
        if size[a]<size[b]:a,b=b,a
        parent[b]=a;size[a]+=size[b]
        for x,y in arcs[b].items():
            if x in arcs[a]:todo.append((y,arcs[a][x]))
            else:arcs[a][x]=y
    labels={h:find(a)for h,a in actions.items()}
    for key,v in pos.items():
        line=list(map(find,v))
        if len(set(line))<n:
            x=next(x for x in line if line.count(x)>1)
            return dict(collision=(key,[j for j,y in enumerate(line)if y==x]))
    if unique and len(set(labels.values()))<len(labels):return dict(collision='input')
    return dict(collision=None,labels=labels,positions={k:list(map(find,v))for k,v in pos.items()},arcs={i:{x:find(y)for x,y in a.items()}for i,a in enumerate(arcs) if find(i)==i})
if __name__=='__main__':
    rng=random.Random(2213)
    for i in range(25):
        n=13;rows={};W={};moves=[rng.sample(range(n),n)for _ in range(3)]
        for k in range(3):
            st=list(range(n));rows[k]=[];W[k]=rng.choices(range(n),k=30)
            for h in W[k]:
                rows[k].append(st[h]);st=[st[x]for x in moves[h%3]]
        assert not fold(W,rows,n,[h%3 for h in range(n)],True)['collision']
    for e in [None]+list(range(7,17)):
        w=words(e);o=fold(w,{k:D[k][1:]for k in w})
        print(e,o['collision'],len(o.get('arcs',[])),len(set(o.get('labels',{}).values())))
