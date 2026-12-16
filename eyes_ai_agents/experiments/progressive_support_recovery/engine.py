import importlib.util,itertools,random,time
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('joint_phase',P.parent/'progressive_joint_recovery/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def exchange(data,q,beta,S,n):
    candidates=[(None,None,S[:])]+[(a,b,sorted([x for x in S if x!=a]+[b])) for a in S for b in range(n) if b not in S]
    costs=[];best=None
    for a,b,T in candidates:
        Q,cost=h.h.q_block(data,q,beta,T,n);costs.append(cost)
        if best is None or cost<best['cost']:best={'remove':a,'add':b,'S':T,'q':Q,'cost':cost}
    return best,costs

def preflight():
    rng=random.Random(159900);out=[]
    for j in range(16):
        rows=[[rng.randrange(5) for _ in range(7)] for _ in range(3)];q=[0]+rng.sample(list(range(1,5)),4);beta=[0]+[rng.randrange(5) for _ in range(2)];S=sorted(rng.sample(range(5),1+j%4));data=h.h.make_data(rows,5)
        best,costs=exchange(data,q,beta,S,5);choices=[S]+[sorted([x for x in S if x!=a]+[b]) for a in S for b in range(5) if b not in S]
        for T,cost in zip(choices,costs):assert cost==min(h.h.errors(rows,[0]+list(p),beta,T,5) for p in itertools.permutations(range(1,5)))
        Q,B,phase,maps=h.joint(rows,data,q,beta,S,1,5)
        for b,cost in enumerate(phase):
            BB=beta[:];BB[1]=b;assert cost==min(h.h.errors(rows,[0]+list(p),BB,S,5) for p in itertools.permutations(range(1,5)))
        out.append({'rows':rows,'q':q,'beta':beta,'S':S,'exchange_costs':costs,'exchange_best':best,'phase_costs':phase,'phase_q':Q,'phase_beta':B,'phase_maps':maps})
    return out

def fit(inp,progress):
    rows=inp['prefixes'];n=inp['n'];data=h.h.make_data(rows,n);rng=random.Random(inp['fit_seed']);started=time.perf_counter();profiles=[];selected=None
    counts={'assignments':0,'phase_blocks':0,'topK_blocks':0,'exchange_blocks':0}
    def state(q,B,S):return {'errors':h.h.errors(rows,q,B,S,n),'K':len(S),'q':q[:],'beta':B[:],'S':S[:]}
    order=lambda c:(c['errors'],c['K'],c['q'],c['beta'],c['S'])
    for K in range(1,inp['cap']+1):
        for restart in range(inp['restarts']):
            q=[0]+rng.sample(list(range(1,n)),n-1);B=[0]+[rng.randrange(n) for _ in rows[1:]];S=sorted(rng.sample(range(n),K));initial=state(q,B,S);winner=initial;cycles=[]
            for cycle in range(inp['cycles']):
                phases=[]
                for m in range(1,len(rows)):
                    before=state(q,B,S);q,B,costs,_=h.joint(rows,data,q,B,S,m,n);joint=state(q,B,S);assert joint['errors']==min(costs)
                    S,H=h.h.support_block(rows,q,B,S,K,n);after=state(q,B,S)
                    for c in (joint,after):
                        if order(c)<order(winner):winner=c
                    phases.append({'panel':m,'before':before,'joint':joint,'phase_costs':costs,'histogram':H,'after':after});counts['assignments']+=n;counts['phase_blocks']+=1;counts['topK_blocks']+=1
                    if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
                before=state(q,B,S);best,costs=exchange(data,q,B,S,n);q=best['q'];S=best['S'];after=state(q,B,S)
                assert after['errors']==min(costs)<=before['errors']
                if order(after)<order(winner):winner=after
                cycles.append({'phases':phases,'exchange':{'before':before,'best':best,'costs':costs,'after':after}});counts['assignments']+=len(costs);counts['exchange_blocks']+=1
                if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
            profiles.append({'K':K,'restart':restart,'initial':initial,'winner':winner,'cycles':cycles})
            if selected is None or order(winner)<order(selected):selected=winner
        progress({'K_complete':K,'seconds':time.perf_counter()-started,'errors':selected['errors'],'assignments':counts['assignments']})
    return {'status':'COMPLETE_FIXED_BUDGET','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
