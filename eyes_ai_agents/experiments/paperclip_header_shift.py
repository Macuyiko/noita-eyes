"""A header-triggered input rotation with a jointly fitted common paperclip ring."""
import hashlib
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import ties, CORPUS

HERE=Path(__file__).parent
def run(data,edges,branch,rate,delta,names,log,cap=8):
    panelset={k for name in names for e in edges[name] for k,t in e}
    r0=data[branch][0]
    phase=lambda k,t:((t-1)*rate+int(t>1 and data[k][0]==r0)*delta)%83
    def mask(x):return 1<<(x%83)
    allbits=(1<<83)-1
    d=[allbits for _ in range(83)]
    d[66]=mask(1)
    d[r0]=mask(0)
    for k in panelset:
        end=max(t for name in names for e in edges[name] for j,t in e if j==k)
        for t in range(2,end):
            o=phase(k,t)
            # Sufficient avoidance of read index zero, stronger than necessary.
            d[data[k][t]]&=~(mask(o)|mask(o+1))
    physical={}
    for name in names:
        for (k,t),(j,u) in edges[name]:
            a,b=data[k][t],data[j][u]
            v=(phase(j,u)-phase(k,t))%83
            physical[a,b,v]=True
    def rotate(v,n):
        n%=83
        return (v<<n)&allbits | (v>>(83-n))
    changed=True
    while changed:
        changed=False
        for a,b,v in physical:
            for x,y,z in [(a,b,v),(b,a,-v)]:
                w=rotate(d[x],z)
                new=d[y]&(w|rotate(w,1)|rotate(w,-1))
                if new!=d[y]:changed=True;d[y]=new
        if not all(d):return {'status':'empty rank domain'}
    m=cp_model.CpModel()
    rs=[m.new_int_var_from_domain(cp_model.Domain.from_values([i for i in range(83) if v>>i&1]),'rank') for v in d]
    m.add_all_different(rs)
    cells={}
    for name in names:
        for l,r in edges[name]:
            for k,t in (l,r):
                if (k,t) in cells:continue
                o=phase(k,t)
                def slot(c):
                    x=m.new_int_var(0,82,'slot')
                    m.add(x==rs[c]-o+83*m.new_bool_var('wrap'))
                    return x
                cur=slot(data[k][t]);prev=slot(data[k][t-1])
                skip=m.new_bool_var('skip')
                m.add(prev<cur).only_enforce_if(skip)
                m.add(prev>=cur).only_enforce_if(~skip)
                cells[k,t]=cur-skip
            m.add(cells[l]==cells[r])
    sol=cp_model.CpSolver()
    sol.parameters.max_time_in_seconds=cap
    sol.parameters.num_search_workers=16
    sol.parameters.random_seed=2071
    sol.parameters.log_search_progress=True
    sol.parameters.log_to_stdout=False
    sol.log_callback=lambda msg:log.write(msg+'\n')
    st=sol.solve(m)
    result=dict(status=sol.status_name(st),seconds=sol.wall_time,branches=sol.num_branches,conflicts=sol.num_conflicts)
    if st not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return result
    ranks=list(map(sol.value,rs))
    ring=sorted(range(83),key=ranks.__getitem__)
    heads={};origins={};hits={}
    for k,row in data.items():
        o=0;previous=row[0]
        for t,c in enumerate(row[1:],1):
            visible=ring[o:]+ring[:o]
            visible.remove(previous)
            h=visible.index(c)
            previous=ring[(o+h+int(h>=(ranks[previous]-o)%83))%83]
            assert previous==c
            heads[k,t]=h;origins[k,t]=o
            o=(o+rate+(delta if h==0 else 0))%83
    for name,pairs in edges.items():
        hits[name]=sum(heads[l]==heads[r] for l,r in pairs)
        if name in names:
            assert hits[name]==len(pairs)
            assert all(origins[k,t]==phase(k,t) for e in pairs for k,t in e)
    changes=sum((origins[j,u]-origins[k,t]-(u-t)*rate)%83!=0 for pairs in edges.values() for (k,t),(j,u) in pairs)
    result.update(ranks=ranks,hits=hits,changed_phase_pairs=changes,inputs=len(set(heads.values())),body_cells=len(heads))
    return result

def plant(data,edges):
    rand=random.Random(2071)
    ring=[data['E2'][0],66]
    ring+=rand.sample(sorted(set(range(83))-set(ring)),81)
    link={}
    def root(cell):
        while cell in link:cell=link[cell]
        return cell
    for pairs in edges.values():
        for l,r in pairs:
            a,b=root(l),root(r)
            if a!=b:link[a]=b
    values={};out={}
    for k,row in data.items():
        out[k]=[row[0]];o=0
        for t in range(1,len(row)):
            vis=ring[o:]+ring[:o];vis.remove(out[k][-1])
            h=vis.index(66) if t==1 else values.setdefault(root((k,t)),rand.randrange(2,37))
            out[k].append(vis[h])
            o=(o+22+int(h==0))%83
    return out,ring

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    sim,ring=plant(data,e)
    result={}
    trials=[('plant',sim,'E2',22,1,list(e))]
    for s in (22,13,35):
        for delta in (1,-1):
            for branch in ('E2','W1','E4','W4'):
                trials.append(('target',data,branch,s,delta,[k for k in e if k!='H6']))
                trials.append(('target',data,branch,s,delta,list(e)))
    path=Path(__file__)
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for kind,ds,b,s,delta,names in trials:
            key=f'{kind}-{b}-{s}-{delta}-{len(names)}'
            log.write('\nTEST '+key+'\n')
            w=run(ds,e,b,s,delta,names,log)
            result[key]=w
            print(key,w['status'],w.get('hits'),flush=True)
            out=dict(coordinates='raw zero-based header-inclusive',results=result,plant_ring=ring,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,CORPUS,HERE/'paperclip_hidden_predecessor.py',HERE/'paperclip_three_distances.py')})
            path.with_suffix('.json').write_text(json.dumps(out,indent=1))
            if kind=='plant' and 'ranks' not in w:break
            if kind=='target' and len(names)==5 and 'ranks' in w:break

if __name__=='__main__':main()
