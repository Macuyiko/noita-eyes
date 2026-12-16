"""Exact anonymous-pool binary flow, with no plaintext equality assumptions."""
import numpy as np
from scipy.sparse import coo_matrix

def topology(rows,p):
    children=[{}]; edges=[]
    for row in rows:
        node=0
        for c in row:
            if c not in children[node]:
                child=len(children); children[node][c]=child; children.append({}); edges.append((node,c,child))
            node=children[node][c]
    live=[set() for _ in children]
    for node in reversed(range(len(children))):
        for c,child in children[node].items(): live[node].add(c); live[node]|=live[child]
    live[0]=set(range(p))
    return children,edges,[sorted(s) for s in live]

def layout(rows,param):
    p,d,s,k=param; children,edges,live=topology(rows,p); nextvar=0; x=[]; z=[]; groups=[]
    for labels in live:
        state={}
        for a in labels+[p]: state[a]=list(range(nextvar,nextvar+p)); nextvar+=p
        x.append(state)
    xcount=nextvar
    for node,c,child in edges:
        gs=[a for a in live[child] if a!=c]+[p]; flow={}
        for a in gs: flow[a]=list(range(nextvar,nextvar+k)); nextvar+=k
        groups.append(gs); z.append(flow)
    return dict(children=children,edges=edges,live=live,x=x,z=z,groups=groups,
                xcount=xcount,variables=nextvar,nodes=len(children),parameter=param)

def model(rows,param):
    p,d,s,k=param; out=layout(rows,param); live,x,z=out['live'],out['x'],out['z']; n=out['variables']
    bounds=np.column_stack([np.zeros(n),np.ones(n)])
    er=[]; ec=[]; ev=[]; b=[]; ur=[]; uc=[]; uv=[]; bu=[]
    def eq(terms,rhs=0):
        row=len(b); b.append(rhs)
        for col,coef in terms: er.append(row); ec.append(col); ev.append(coef)
    def le(terms,rhs=0):
        row=len(bu); bu.append(rhs)
        for col,coef in terms: ur.append(row); uc.append(col); uv.append(coef)
    for node in range(out['nodes']):
        for a in live[node]: eq([(v,1) for v in x[node][a]],1)
        eq([(v,1) for v in x[node][p]],p-len(live[node]))
        for j in range(p): eq([(x[node][a][j],1) for a in live[node]+[p]],1)
    for e,(node,c,child) in enumerate(out['edges']):
        assert c in live[node] and set(live[child])<=set(live[node])
        dropped=sorted(set(live[node])-set(live[child])-{c})
        for i in range(k,p): bounds[x[node][c][i],1]=0
        for h in range(k):
            partner=(h+d)%p
            eq([(z[e][a][h],1) for a in out['groups'][e]]+[(x[node][c][h],-1)])
            for a in out['groups'][e]:
                if a==p: le([(z[e][p][h],1),(x[node][p][partner],-1)]+[(x[node][a][partner],-1) for a in dropped])
                else: le([(z[e][a][h],1),(x[node][a][partner],-1)])
        for a in live[child]:
            for j in range(p):
                terms=[(x[child][a][(j+s)%p],1)]
                if a==c: terms.append((x[node][a][(j-d)%p],-1))
                else:
                    terms.append((x[node][a][j],-1))
                    if j<k: terms.append((z[e][a][j],-1))
                    h=(j-d)%p
                    if h<k: terms.append((z[e][a][h],1))
                eq(terms)
    out.update(eq=coo_matrix((ev,(er,ec)),shape=(len(b),n)).tocsr(),b=np.array(b),
               ub=coo_matrix((uv,(ur,uc)),shape=(len(bu),n)).tocsr(),bub=np.array(bu),bounds=bounds)
    return out

def physical_value(rows,key,info,param):
    p,d,s,k=param; values=np.zeros(info['variables']); states=[None]*info['nodes']; states[0]=list(key)
    for e,(node,c,child) in enumerate(info['edges']):
        deck=states[node][:]; head=deck.index(c); assert head<k; partner=deck[(head+d)%p]
        group=partner if partner in info['groups'][e] and partner!=p else p
        values[info['z'][e][group][head]]=1
        j=(head+d)%p; deck[head],deck[j]=deck[j],deck[head]; states[child]=deck[-s:]+deck[:-s] if s else deck
    for node,deck in enumerate(states):
        for j,a in enumerate(deck):
            group=a if a in info['live'][node] else p; values[info['x'][node][group][j]]=1
    return values

def replay_valid(rows,key,param):
    p,d,s,k=param
    for row in rows:
        deck=list(key)
        for c in row:
            h=deck.index(c)
            if h>=k:return False
            j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s] if s else deck
    return True
