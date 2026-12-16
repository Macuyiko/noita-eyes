"""N738 geometry plus necessary entry-pivot carriers; no full state hints."""
import itertools
import geometry
import replay

def build(rows,windows,n=13,aux=5):
    m=geometry.build(rows,windows,n,aux);begin=len(m['clauses']);before=m['top']
    def var():m['top']+=1;return m['top']
    true=var();m['clauses'].append([true])
    maximum={}
    for a,s,b,t,length in windows:
        maximum[a]=max(maximum.get(a,0),s);maximum[b]=max(maximum.get(b,0),t)
    previous={};events=[]
    for panel,depth in sorted(maximum.items()):
        prev=[true if v==0 else -true for v in range(n)];history=[prev]
        for t,c in enumerate(rows[panel][:depth]):
            new=[var() for _ in range(n)];normal=m['normal'][c]
            for v,z in enumerate(new):
                bit=m['bits'][c][v];old=prev[v]
                m['clauses'].extend([[-bit,z],[normal,-old,z],[-z,bit,-normal],[-z,bit,old]])
            events.append([panel,t,c,new]);history.append(new);prev=new
        previous[panel]=history
    pivots=[]
    for j,(a,s,b,t,length) in enumerate(windows):
        left=[var() for _ in range(n)];right=[var() for _ in range(n)]
        for group in (left,right):
            m['clauses'].append(group[:])
            m['clauses'].extend([[-x,-y] for x,y in itertools.combinations(group,2)])
        for v in range(n):
            m['clauses'].extend([[-left[v],previous[a][s][v]],[-right[v],previous[b][t][v]],
                                 [-left[v],-m['bits'][rows[a][s]][v]],[-right[v],-m['bits'][rows[b][t]][v]]])
            for w in range(n):m['clauses'].append([-left[v],-m['g'][j][v][w],right[w]])
        pivots.append([a,s,b,t,left,right])
    m['entry']=dict(begin=begin,old_top=before,true=true,events=events,pivots=pivots,
                    variables=m['top']-before,clauses=len(m['clauses'])-begin)
    m['rows']=rows;m['windows']=windows
    return m

def assignment(m,chart,actions):
    values=geometry.assignment(m,chart,actions);entry=m['entry'];values[entry['true']]=True
    last={p:{0} for p,t,c,zs in entry['events']}
    for p,t,c,zs in entry['events']:
        slot=chart[c]
        if slot<len(m['pairs']):last[p]=set(m['pairs'][slot])
        for v,z in enumerate(zs):values[z]=v in last[p]
    histories=replay.check(m['rows'],chart,m['windows'],m['n'])['histories']
    for a,s,b,t,left,right in entry['pivots']:
        for v in range(m['n']):
            values[left[v]]=v==histories[a][s][0];values[right[v]]=v==histories[b][t][0]
    return values

def dimacs(m):return geometry.dimacs(m)
