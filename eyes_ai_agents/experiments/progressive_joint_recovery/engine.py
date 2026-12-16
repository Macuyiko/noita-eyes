import importlib.util,itertools,random,time
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('scalar_blocks',P.parent/'progressive_assignment/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def joint(rows,data,q,beta,S,m,n):
    costs=[];maps=[]
    for b in range(n):
        B=beta[:];B[m]=b;Q,cost=h.q_block(data,q,B,S,n);costs.append(cost);maps.append(Q)
    minimum=min(costs);chosen=beta[m] if costs[beta[m]]==minimum else costs.index(minimum);B=beta[:];B[m]=chosen
    return maps[chosen],B,costs,maps
def preflight():
    rng=random.Random(153900);out=[]
    for i in range(32):
        n=5;rows=[[rng.randrange(n) for _ in range(7)] for _ in range(3)];q=[0]+rng.sample(list(range(1,n)),4);beta=[0]+[rng.randrange(n) for _ in range(2)];S=sorted(rng.sample(range(n),2+i%2));m=1+i%2;Q,B,costs,maps=joint(rows,h.make_data(rows,n),q,beta,S,m,n);minimum=min(h.errors(rows,[0]+list(p),[beta[j] if j!=m else b for j in range(3)],S,n) for b in range(n) for p in itertools.permutations(range(1,n)));assert minimum==min(costs)==h.errors(rows,Q,B,S,n);T,hist=h.support_block(rows,Q,B,S,len(S),n);assert h.errors(rows,Q,B,T,n)==min(h.errors(rows,Q,B,list(t),n) for t in itertools.combinations(range(n),len(S)));out.append({'rows':rows,'q':q,'beta':beta,'S':S,'panel':m,'costs':costs,'maps':maps,'q_after':Q,'beta_after':B,'S_after':T,'histogram':hist})
    return out
def fit(inp,progress=None):
    rows=inp['prefixes'];n=inp['n'];data=h.make_data(rows,n);rng=random.Random(inp['fit_seed']);started=time.perf_counter();profiles=[];selected=None;selected_full=None;selected_index=None;counts={'joint_blocks':0,'assignments':0,'phase_candidates':0,'support_blocks':0,'candidate_states':0}
    def state(q,beta,S):return {'errors':h.errors(rows,q,beta,S,n),'K':len(S),'q':q[:],'beta':beta[:],'S':S[:]}
    def order(c):return (c['errors'],c['K'],c['q'],c['beta'],c['S'])
    for K in range(1,inp['cap']+1):
        for restart in range(inp['restarts']):
            q=[0]+rng.sample(list(range(1,n)),n-1);beta=[0]+[rng.randrange(n) for _ in rows[1:]];S=sorted(rng.sample(range(n),K));initial=state(q,beta,S);best=initial;cycle_best=[]
            for cycle in range(inp['cycles']):
                last_cycle=[];full_maps=[]
                for m in range(1,len(rows)):
                    before={'panel':m,'q_before':q[:],'beta_before':beta[:],'S_before':S[:]};q,beta,costs,maps=joint(rows,data,q,beta,S,m,n);counts['joint_blocks']+=1;counts['assignments']+=n;counts['phase_candidates']+=n;c=state(q,beta,S);assert c['errors']==min(costs);counts['candidate_states']+=1
                    if order(c)<order(best):best=c
                    before.update({'phase_costs':costs,'q_after':q[:],'beta_after':beta[:],'joint_cost':c['errors']});S,hist=h.support_block(rows,q,beta,S,K,n);counts['support_blocks']+=1;c=state(q,beta,S);counts['candidate_states']+=1
                    if order(c)<order(best):best=c
                    before.update({'S_after':S[:],'histogram':hist,'support_cost':c['errors']});last_cycle.append(before);full_maps.append({'panel':m,'q_maps':maps})
                    if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
                cycle_best.append(best['errors'])
            profiles.append({'K':K,'restart':restart,'initial':initial,'winner':best,'cycle_best_errors':cycle_best,'last_cycle':last_cycle})
            if selected is None or order(best)<order(selected):selected=best;selected_full=full_maps;selected_index=len(profiles)-1
        if progress:progress({'K_complete':K,'elapsed_seconds':time.perf_counter()-started,'best_errors':selected['errors'],'assignments':counts['assignments']})
    return {'status':'COMPLETE_FIXED_BUDGET','profiles':profiles,'selected':selected,'selected_profile_index':selected_index,'selected_last_cycle_all_q_maps':selected_full,'counts':counts,'seconds':time.perf_counter()-started}
