"""Complete the frozen three-copy paperclip circle with a two-rotation table."""
from hashlib import sha256
import json
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import CORPUS,ties

HERE=Path(__file__).parent
KEY=HERE/'paperclip_three_copy_lock.json'

def head(r,row,t,o):
    x=(r[row[t]]-o)%83
    return x-int((r[row[t-1]]-o)%83<x)

def solve(data,w,s,log,anchors,cap=20,alphabet_cap=None,score=True):
    r=w['ranks'];word=w['replay'];locked=set(word['heads'])
    model=cp_model.CpModel()
    active=[model.new_bool_var('shift') for _ in range(82)]
    for h in locked:model.add(active[h]==0)
    # Domains bounded forward/backward by each fixed origin, even without the table.
    allowed=[model.new_bool_var('used') for _ in range(82)] if alphabet_cap is not None else []
    if allowed:
        model.add(sum(allowed)<=alphabet_cap)
        for h in locked:model.add(allowed[h]==1)
    starts=[]
    for panel,fix in anchors.items():
        end=max(fix);row=data[panel]
        domains=[set(range(83)) for _ in range(end+1)]
        for t,o in fix.items():domains[t]={o}
        for t in range(end-1,0,-1):
            after=domains[t+1]
            domains[t]&={o for o in domains[t] if o in after or ((o+s)%83 in after and head(r,row,t,o) not in locked)}
        for t in range(1,end):
            reach=domains[t]|{(o+s)%83 for o in domains[t] if head(r,row,t,o) not in locked}
            domains[t+1]&=reach
        if not all(domains[1:]):return dict(status='empty phase domain')
        phase=[None]+[model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(v)),'origin') for v in domains[1:]]
        starts.append(phase[1])
        for t in range(1,end):
            for o in domains[t]:
                when=model.new_bool_var('current')
                model.add(phase[t]==o).only_enforce_if(when)
                model.add(phase[t]!=o).only_enforce_if(~when)
                h=head(r,row,t,o)
                if allowed:model.add(allowed[h]==1).only_enforce_if(when)
                model.add(phase[t+1]==o).only_enforce_if([when,~active[h]])
                model.add(phase[t+1]==(o+s)%83).only_enforce_if([when,active[h]])
    for p in starts[1:]:model.add(p==starts[0])
    model.minimize(sum(active))
    sol=cp_model.CpSolver()
    sol.parameters.max_time_in_seconds=cap;sol.parameters.num_search_workers=16
    sol.parameters.log_search_progress=True;sol.parameters.log_to_stdout=False
    sol.log_callback=lambda msg:log.write(msg+'\n')
    st=sol.solve(model)
    result=dict(status=sol.status_name(st),seconds=sol.wall_time,branches=sol.num_branches,lower=sol.best_objective_bound)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        extra=[i for i in range(82) if sol.value(active[i])]
        start=sol.value(starts[0])
        ring=sorted(range(83),key=r.__getitem__)
        heads={};origins={}
        for panel,row in data.items():
            o=start
            for t in range(1,len(row)):
                origins[panel,t]=o
                v=ring[o:]+ring[:o];v.remove(row[t-1])
                h=v.index(row[t]);heads[panel,t]=h
                assert ring[(o+h+int(h>=(r[row[t-1]]-o)%83))%83]==row[t]
                o=(o+s*(h in extra))%83
        assert all(origins[k,t]==o for k,fix in anchors.items() for t,o in fix.items())
        if set(anchors)=={'W1','E2'} and 32 in anchors['W1']:
            assert all([heads[k,i+t] for t in range(25)]==word['heads'] for k,i in [('W1',32),('W1',62),('E2',72)])
        result.update(extra=extra,start=start,distinct_inputs=len(set(heads.values())),
                      hits={n:sum(heads[a]==heads[b] for a,b in es) for n,es in (ties(data) if score else {}).items()})
    return result

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    w=json.loads(KEY.read_bytes())['results']['Wa/Eb/Wb']
    o=w['replay']['origins'][0]
    oa,ob,oc=[(o+d)%83 for d in w['offsets']]
    assert set(w['replay']['table'].values())=={0}
    steps=[(n,(oc-oa)*pow(n,-1,83)%83) for n in range(1,6)]
    path=Path(__file__);out={}
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        # Known 21-index positive control on all real panel lengths.
        sim={}
        word=w['replay']['heads']
        ring=sorted(range(83),key=w['ranks'].__getitem__)
        for k,row in data.items():
            origin=oa;seq=[row[0]]
            for t in range(1,len(row)):
                h=word[t%len(word)]
                if k=='E2' and t<=23 or k=='W1' and 57<=t<61:h=12
                for panel,start in [('W1',32),('W1',62),('E2',72)]:
                    if k==panel and start<=t<start+25:h=word[t-start]
                v=ring[origin:]+ring[:origin];v.remove(seq[-1]);seq.append(v[h])
                origin=(origin+34*int(h==12))%83
            sim[k]=seq
        log.write('\nTEST known sparse control\n')
        out['plant']=solve(sim,w,34,log,{'W1':{32:oa,57:oa,62:oc},'E2':{72:ob}},alphabet_cap=21,score=False)
        assert out['plant']['status']=='OPTIMAL' and len(out['plant']['extra'])==1
        for name,anchors in [('reset37',{'W1':{32:oa,57:oa,62:oc},'E2':{72:ob}}),('gap',{'W1':{57:oa,62:oc}}),('reset',{'W1':{32:oa,57:oa,62:oc},'E2':{72:ob}})]:
            out[name]={}
            for n,s in steps:
                log.write('\nTEST '+str((name,s))+'\n')
                v=solve(data,w,s,log,anchors,alphabet_cap=37 if name=='reset37' else None)
                out[name][s]=v
                print(name,n,s,v['status'],v.get('extra'),v.get('hits'),flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,steps=steps,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,KEY,CORPUS,HERE/'paperclip_hidden_predecessor.py')}),indent=1))

if __name__=='__main__':main()


