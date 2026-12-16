"""Common periodic substitutions, arbitrary tables, observed-only no doubles."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import CORPUS,ties

def build(data,edges,p,K):
    keys={(t%p,c) for row in data.values() for t,c in enumerate(row[1:])}
    parent={v:v for v in keys}
    def root(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]];v=parent[v]
        return v
    def cell(site):
        k,t=site
        return (t-1)%p,data[k][t]
    for a,b in edges:parent[root(cell(a))]=root(cell(b))
    groups=defaultdict(list)
    for v in sorted(keys):groups[root(v)].append(v)
    byphase=[[root(z) for z in sorted(keys) if z[0]==t] for t in range(p)]
    if any(len(set(g))<len(g) for g in byphase):return None,'same-phase collision'
    if max(map(len,byphase))>K:return None,'phase alphabet exceeds cap'
    return (groups,byphase,lambda a:root(cell(a))),None

def solve(data,edges,p,K,log,query=None):
    prep,reason=build(data,edges,p,K)
    if reason:return dict(status=reason)
    groups,phases,component=prep
    # Single-phase, unqueried groups can be filled independently after coloring.
    core={v for v,ks in groups.items() if len(ks)>1}
    if query:
        for a,b in query[0]:core.update((component(a),component(b)))
    m=cp_model.CpModel()
    color={v:m.new_int_var(0,K-1,'input') for v in sorted(core)}
    for vs in phases:m.add_all_different([color[v] for v in vs if v in color])
    anchor=max(([v for v in vs if v in color] for vs in phases),key=len)
    for i,v in enumerate(anchor):m.add(color[v]==i)
    if query:
        indicators=[]
        for a,b in query[0]:
            v=m.new_bool_var('equal')
            x=color[component(a)];y=color[component(b)]
            m.add(x==y).only_enforce_if(v);m.add(x!=y).only_enforce_if(~v)
            indicators.append(v)
        m.minimize(sum(indicators)*query[1])
    s=cp_model.CpSolver();s.parameters.num_search_workers=16;s.parameters.max_time_in_seconds=10
    s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False
    s.log_callback=lambda msg:log.write(msg+'\n')
    st=s.solve(m);out=dict(status=s.status_name(st),seconds=s.wall_time,branches=s.num_branches,conflicts=s.num_conflicts)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        values={v:s.value(z) for v,z in color.items()}
        for vs in phases:
            free=iter(sorted(set(range(K))-{values[v] for v in vs if v in values}))
            for v in vs:
                if v not in values:values[v]=next(free)
        tabs=[{} for _ in phases]
        for v,ks in groups.items():
            for i,c in ks:tabs[i][values[v]]=c
        decoded={}
        for k,row in data.items():
            for t,c in enumerate(row[1:],1):
                val=values[component((k,t))]
                assert tabs[(t-1)%p][val]==c
                decoded[k,t]=val
        assert all(decoded[a]==decoded[b] for a,b in edges)
        out['tables']=tabs
        if query:out['hits']=sum(decoded[a]==decoded[b] for a,b in query[0])
    return out

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data);edges=[edge for es in e.values() for edge in es]
    pth=Path(__file__);out={};projection={}
    with pth.with_suffix('.log').open('w',encoding='utf8') as log:
        plant={'x':[8,4,0,3,7,5,0],'y':[9,3,0,4,7,3,6]}
        assert solve(plant,[(('x',1),('y',6))],2,5,log)['status']=='OPTIMAL'
        assert solve(plant,[(('x',1),('y',1))],2,5,log)['status']=='same-phase collision'
        for K in (26,37,60):
            trials={}
            for p in range(1,138):
                log.write('\nTEST '+str((p,K))+'\n')
                trials[p]=solve(data,edges,p,K,log)
                if 'tables' in trials[p]:break
            out[K]=trials;print(K,p,trials[p]['status'],flush=True)
            if K==37:
                others=[edge for name,es in e.items() if name!='H3' for edge in es]
                for sign,name in [(1,'minimum'),(-1,'maximum')]:
                    projection[name]=solve(data,others,p,K,log,(e['H3'],sign))
                    print(name,projection[name].get('hits'),flush=True)
    pth.with_suffix('.json').write_text(json.dumps(dict(results=out,h3=projection,coordinates='raw zero-based header-inclusive; raw1 starts phase zero',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (pth,CORPUS,pth.with_name('paperclip_hidden_predecessor.py'),pth.with_name('paperclip_three_distances.py'))}),indent=1))

if __name__=='__main__':main()
