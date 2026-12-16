import itertools

def sign(p):return sum(p[a]>p[b] for a in range(len(p)) for b in range(a+1,len(p)))%2
def slots(n):return [t for a,b,c in itertools.combinations(range(n),3) for t in ((a,b,c),(a,c,b))]
def rotate(t):
    i=t.index(min(t));return tuple(t[i:]+t[:i])
def action(p,t,mode=0):
    out=tuple(p[v] for v in t)
    if mode and sign(p):out=(out[0],out[2],out[1])
    return rotate(out)

def build(n,labels,maps,last):
    ss=slots(n);total=len(ss);top=0;clauses=[];counters=[];chains=[]
    def fresh(k=1):
        nonlocal top
        out=list(range(top+1,top+k+1));top+=k;return out
    def exactly(vs,required=True):
        if required:clauses.append(vs[:])
        if len(vs)<2:return
        prefix=fresh(len(vs)-1)
        counters.extend((z,vs[:i+1]) for i,z in enumerate(prefix))
        clauses.append([-vs[0],prefix[0]])
        for i in range(1,len(vs)-1):clauses.extend([[-vs[i],prefix[i]],[-prefix[i-1],prefix[i]],[-vs[i],-prefix[i-1]]])
        clauses.append([-vs[-1],-prefix[-1]])
    def xor(vs,guard=None):
        for bits in itertools.product((0,1),repeat=len(vs)):
            if sum(bits)%2:clauses.append(([-guard] if guard else [])+[(-v if b else v) for v,b in zip(vs,bits)])
    q={c:fresh(total) for c in labels};members={c:fresh(n) for c in labels};orientation={c:fresh()[0] for c in labels}
    types=list(itertools.combinations(range(n),3));typesvars={c:fresh(len(types)) for c in labels}
    mode=fresh()[0];matrices=[];inversions=[];parities=[];twists=[];cardpairs=list(itertools.combinations(range(n),2))
    for c in labels:exactly(q[c])
    for s in range(total):exactly([q[c][s] for c in labels],False)
    for c in labels:
        for v in range(n):
            support=[q[c][s] for s,t in enumerate(ss) if v in t]
            clauses.append([-members[c][v]]+support)
            for z in support:clauses.append([-z,members[c][v]])
        for i in range(len(types)):
            a,b=q[c][2*i:2*i+2];z=typesvars[c][i]
            clauses.extend([[-a,z],[-b,z],[-z,a,b],[-a,-orientation[c]],[-b,orientation[c]]])
    for _ in maps[:-1]:
        g=[fresh(n) for _ in range(n)]
        for row in g:exactly(row)
        for row in zip(*g):exactly(list(row))
        inv=fresh(len(cardpairs));matrices.append(g);inversions.append(inv)
        for z,(a,b) in zip(inv,cardpairs):
            for u in range(n):
                for v in range(n):clauses.append([-g[a][u],-g[b][v],z if u>v else -z])
        previous=inv[0]
        for z in inv[1:]:
            out=fresh()[0];xor([previous,z,out]);chains.append([out,previous,z]);previous=out
        parities.append(previous);twist=fresh()[0];twists.append(twist)
        clauses.extend([[-twist,mode],[-twist,previous],[-mode,-previous,twist]])
    index={t:i for i,t in enumerate(ss)};pairindex={p:i for i,p in enumerate(cardpairs)}
    for j,m in enumerate(maps):
        if j==len(maps)-1:
            for c,d in m.items():
                for s,t in enumerate(ss):clauses.append([-q[c][s],q[d][index[action(last,t)]]])
            continue
        g=matrices[j];inv=inversions[j]
        for c,d in m.items():
            for a in range(n):
                for b in range(n):clauses.extend([[-g[a][b],-members[c][a],members[d][b]],[-g[a][b],members[c][a],-members[d][b]]])
            for i,(a,b,c0) in enumerate(types):
                xor([orientation[c],orientation[d],inv[pairindex[a,b]],inv[pairindex[a,c0]],inv[pairindex[b,c0]],twists[j]],typesvars[c][i])
    return dict(n=n,labels=labels,maps=maps,last=last,slots=ss,types=types,top=top,clauses=clauses,
                q=q,members=members,orientation=orientation,typevars=typesvars,mode=mode,
                matrices=matrices,inversions=inversions,parities=parities,twists=twists,
                chains=chains,counters=counters)

def assignment(m,chart,ps,mode):
    values=[False]*(m['top']+1);values[m['mode']]=bool(mode)
    index={tuple(t):i for i,t in enumerate(m['slots'])};pairlist=list(itertools.combinations(range(m['n']),2))
    for c,t in chart.items():
        s=index[tuple(t)];values[m['q'][c][s]]=True;values[m['orientation'][c]]=bool(s%2)
        values[m['typevars'][c][s//2]]=True
        for v in t:values[m['members'][c][v]]=True
    for j,p in enumerate(ps[:-1]):
        for a,b in enumerate(p):values[m['matrices'][j][a][b]]=True
        for z,(a,b) in zip(m['inversions'][j],pairlist):values[z]=p[a]>p[b]
        values[m['twists'][j]]=bool(mode and sign(p))
    for z,a,b in m['chains']:values[z]=values[a]!=values[b]
    for z,prefix in m['counters']:values[z]=any(values[x] for x in prefix)
    return values

def dimacs(m):
    return ('p cnf '+str(m['top'])+' '+str(len(m['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in m['clauses'])).encode()
