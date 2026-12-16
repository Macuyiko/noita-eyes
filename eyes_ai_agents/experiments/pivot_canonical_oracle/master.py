import itertools
import geometry

def canonical(chart,n):
    pairs=list(itertools.combinations(range(n),2));slots={p:i for i,p in enumerate(pairs)}
    columns=[tuple(int(s<len(pairs) and v in pairs[s]) for s in chart) for v in range(n)]
    order=sorted(range(n),key=lambda v:columns[v],reverse=True)
    rename=[order.index(v) for v in range(n)]
    return [slots[tuple(sorted(rename[v] for v in pairs[s]))] if s<len(pairs) else s for s in chart],rename

def build(rows,windows,n=13,aux=5):
    m=geometry.build(rows,windows,n,aux);oldtop=m['top'];begin=len(m['clauses'])
    def var():m['top']+=1;return m['top']
    true=var();m['clauses'].append([true])
    pivot=[var() for _ in range(n)]
    m['clauses'].append(pivot[:]);m['clauses'].extend([[-a,-b] for a,b in itertools.combinations(pivot,2)])
    for row in rows:
        if row:
            for v in range(n):m['clauses'].append([-pivot[v],-m['bits'][row[0]][v]])
    maximum={}
    for a,s,b,t,length in windows:
        maximum[a]=max(maximum.get(a,0),s);maximum[b]=max(maximum.get(b,0),t)
    previous={};events=[]
    for p,depth in sorted(maximum.items()):
        prev=pivot;history=[prev]
        for t,c in enumerate(rows[p][:depth]):
            new=[var() for _ in range(n)]
            for v,z in enumerate(new):
                b=m['bits'][c][v];normal=m['normal'][c];old=prev[v]
                m['clauses'].extend([[-b,z],[normal,-old,z],[-z,b,-normal],[-z,b,old]])
            events.append([p,t,c,new]);prev=new;history.append(prev)
        previous[p]=history
    heads=[]
    for j,(a,s,b,t,length) in enumerate(windows):
        left=[var() for _ in range(n)];right=[var() for _ in range(n)]
        for vs in (left,right):
            m['clauses'].append(vs[:]);m['clauses'].extend([[-x,-y] for x,y in itertools.combinations(vs,2)])
        for v in range(n):
            m['clauses'].extend([[-left[v],previous[a][s][v]],[-right[v],previous[b][t][v]],
                                 [-left[v],-m['bits'][rows[a][s]][v]],[-right[v],-m['bits'][rows[b][t]][v]]])
            for w in range(n):m['clauses'].append([-left[v],-m['g'][j][v][w],right[w]])
        heads.append([a,s,b,t,left,right])
    prefixes=[]
    total=len(m['q'])
    for v in range(n-1):
        equal=true
        for c in range(total):
            a=m['bits'][c][v];b=m['bits'][c][v+1];nxt=var()
            m['clauses'].extend([[-equal,a,-b],[-nxt,equal],[-nxt,-a,b],[-nxt,a,-b],
                                 [-equal,-a,-b,nxt],[-equal,a,b,nxt]])
            prefixes.append([equal,a,b,nxt]);equal=nxt
    m['extra']=dict(true=true,pivot=pivot,events=events,heads=heads,prefixes=prefixes,
                    old_top=oldtop,begin=begin,variables=m['top']-oldtop,clauses=len(m['clauses'])-begin)
    return m

def histories(rows,chart,deck,n):
    pairs=list(itertools.combinations(range(n),2));allhist=[]
    for row in rows:
        h=deck[:];history=[h[:]]
        for c in row:
            if chart[c]<len(pairs):
                i,j=sorted(h.index(v) for v in pairs[chart[c]]);assert i>0
                h[0],h[i],h[j]=h[i],h[j],h[0]
            history.append(h[:])
        allhist.append(history)
    return allhist

def assignment(m,rows,windows,chart,deck):
    n=m['n'];history=histories(rows,chart,deck,n);actions=[]
    for a,s,b,t,length in windows:
        left,right=history[a][s],history[b][t];p=[right[left.index(v)] for v in range(n)];actions.append(p)
    values=geometry.assignment(m,chart,actions);x=m['extra'];values[x['true']]=True
    for v,z in enumerate(x['pivot']):values[z]=v==deck[0]
    last={}
    for p,t,c,zs in x['events']:
        last.setdefault(p,{deck[0]})
        if chart[c]<len(m['pairs']):last[p]=set(m['pairs'][chart[c]])
        for v,z in enumerate(zs):values[z]=v in last[p]
    for a,s,b,t,left,right in x['heads']:
        for v in range(n):values[left[v]]=v==history[a][s][0];values[right[v]]=v==history[b][t][0]
    def val(lit):return values[abs(lit)]==(lit>0)
    for e,a,b,z in x['prefixes']:values[z]=val(e) and val(a)==val(b)
    return values
