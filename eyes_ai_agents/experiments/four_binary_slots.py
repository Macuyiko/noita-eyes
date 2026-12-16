from four_binary_feed import *
from flip_cuts import setup
from collections import defaultdict,Counter
P=Path(__file__)
R=list(range(83));old=v['roots']['E2'];base=v['perm']
events=set(map(tuple,v['events']))|{('E1',30)}
def rows_for(end):
    return {k:range(25,n) for k,n in [('W1',103),('E2',118),('E1',end)]}
def build(end):
    groups=defaultdict(list);graph=defaultdict(list);stages=[]
    for k,times in rows_for(end).items():
        s=0;lo=25
        for t in times:
            groups[data[k][t]].append((s,t-lo,(k,t) in events))
            if (k,t) in events:
                stages.append((s,t-lo));s=len(stages);lo=t+1
    links=[]
    for a,b in setup(data)[0].values():
        if a[0] in ('E2','W1'):
            i,j=data[a[0]][a[1]],data[b[0]][b[1]]
            l=groups[i][list((k,t) for k,times in rows_for(end).items() for t in times if data[k][t]==i).index(a)]
            r=groups[j][list((k,t) for k,times in rows_for(end).items() for t in times if data[k][t]==j).index(b)]
            graph[i].append((j,l,r));graph[j].append((i,r,l));links.append((a,b))
    assert len(links)==47
    return groups,graph,stages,links
def fit(model,p,limit):
    groups,graph,stages,links=model
    decks=[R];ranks=[R]
    for s,delta in stages:
        z=[decks[s][(i+delta)%83] for i in p];decks.append(z)
        ranks.append(sorted(R,key=z.__getitem__))
    q=p.index(0);seen=set();opts=[]
    def read(pos,l):return (ranks[l[0]][pos]-l[1])%83
    def trial(c,pos):
        nonlocal occ,h
        if c in done:return done[c]==pos
        if occ>>pos&1:return False
        done[c]=pos;occ|=1<<pos
        for l in groups[c]:
            a=read(pos,l)
            if (a==0)!=l[2] or a==q:return False
            h|=1<<a
        if h&(h>>1):return False
        return all(trial(j,decks[r[0]][(read(pos,l)+r[1])%83]) for j,l,r in graph[c])
    for c in sorted(groups,key=lambda c:(-sum(x[2] for x in groups[c]),-len(graph[c]),-len(groups[c]))):
        if c in seen:continue
        poss=[]
        for i in [old.index(c)]+[i for i in R if old[i]!=c]:
            done={};occ=h=0
            if trial(c,i):poss.append((occ,h,done))
        if not poss:return 'component',0
        seen.update(poss[0][2]);opts.append(poss)
    n=0
    def dfs(rest,used,h):
        nonlocal n
        n+=1
        if n>limit:raise TimeoutError
        if not rest:return {}
        best=84
        for i in rest:
            choices=[z for z in opts[i] if not z[0]&used and not z[1]&((h<<1)|(h>>1)) and (z[1]|h).bit_count()<=37]
            if not choices:return
            if len(choices)<best:best=len(choices);idx=i;pick=choices
            if best==1:break
        for m,g,d in pick:
            sub=dfs(rest-{idx},used|m,h|g)
            if sub is not None:return sub|d
    try:ans=dfs(set(range(len(opts))),0,0)
    except TimeoutError:return 'unknown',n
    if ans is None:return 'packing',n
    free=iter(sorted(set(R)-set(ans.values())))
    for c in R:
        if c not in ans:ans[c]=next(free)
    return sorted(R,key=ans.get),n
def replay(root,p,end):
    hh={}
    for k,times in rows_for(end).items():
        z=root
        for t in times:
            h=z.index(data[k][t]);hh[k,t]=h
            assert (h==0)==((k,t) in events)
            z=z[1:]+z[:1] if h else [z[i] for i in p]
    assert all(hh[a]==hh[b] for a,b in setup(data)[0].values() if a in hh)
    used=set(hh.values());assert len(used)<=37 and all((i-1 if i else p.index(0)) not in used for i in used)
    out=dict(deck=root,perm=p,used=sorted(used),changed=sum(hh[k]!=a for k,a in heads.items()),hash=sha256(json.dumps([root,p]).encode()).hexdigest())
    for i in range(end,len(data['E1'])):
        h=z.index(data['E1'][i])
        if not legal(h,used) or p.index(0)==h:
            out['fail']=[i,data['E1'][i],h];break
        used.add(h);z=z[1:]+z[:1] if h else [z[j] for j in p]
    return out
if __name__=='__main__':
    ctrl,n=fit(build(25),base,5000)
    assert isinstance(ctrl,list)
    replay(ctrl,base,25)
    print('control',n,flush=True)
    m=build(50);cnt=Counter();keys=[];pending=[]
    for i,j in [(0,0)]+list(combinations(R,2)):
        p=base.copy();p[i],p[j]=p[j],p[i]
        a,n=fit(m,p,300)
        if isinstance(a,list):
            cnt['sat']+=1;keys.append(replay(a,p,50)|dict(swap=[i,j]))
            if len(keys)==1:print(keys[0]['swap'],keys[0]['changed'],keys[0].get('fail'),flush=True)
        else:
            cnt[a]+=1
            if a=='unknown':pending.append([i,j])
        if i==j:print('original',cnt,flush=True)
    print(cnt,flush=True)
    files=[P,src,keyfile,P.with_name('four_binary_feed.py'),P.with_name('rotation_lower.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(counts=cnt,keys=keys,pending=pending,control=ctrl,coordinates='raw zero-based header inclusive. shared at 25, E1 end 50 exclusive',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files})))
