import hashlib,itertools,json,random,time
import numpy as np
from scipy.optimize import linear_sum_assignment
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def code(rows,q,beta,n):return [[(q[c]-t-beta[m])%n for t,c in enumerate(row)] for m,row in enumerate(rows)]
def errors(rows,q,beta,S,n):return sum(p not in S for row in code(rows,q,beta,n) for p in row)
def make_data(rows,n):
    raw=np.array([v for row in rows for v in row],dtype=np.int64);times=np.array([t for row in rows for t in range(len(row))],dtype=np.int64);panel=np.array([m for m,row in enumerate(rows) for _ in row],dtype=np.int64);slots=np.arange(n);return raw,times,panel,slots,((raw[:,None]*n+slots).ravel()),(slots[None,:]-times[:,None])%n
def matrix(data,beta,S,n):
    raw,times,panel,slots,indices,base=data;support=np.zeros(n,dtype=bool);support[S]=True;bad=~support[(base-np.asarray(beta)[panel,None])%n];return np.bincount(indices,weights=bad.ravel(),minlength=n*n).reshape(n,n).astype(np.int64)
def q_block(data,q,beta,S,n):
    M=matrix(data,beta,S,n);a,b=linear_sum_assignment(M[1:,1:]);proposal=[0]+[0]*(n-1)
    for i,j in zip(a,b):proposal[int(i)+1]=int(j)+1
    optimum=int(M[np.arange(n),proposal].sum());current=int(M[np.arange(n),q].sum());assert optimum<=current
    return (proposal if optimum<current else q[:]),optimum
def beta_block(rows,q,beta,S,n):
    support=np.zeros(n,dtype=bool);support[S]=True;out=beta[:];profile=[]
    for m in range(1,len(rows)):
        values=(np.array(q)[rows[m]]-np.arange(len(rows[m])))%n;costs=(~support[(values[:,None]-np.arange(n)[None,:])%n]).sum(axis=0);best=int(costs.min());chosen=beta[m] if int(costs[beta[m]])==best else int(np.argmin(costs));out[m]=chosen;profile.append({'panel':m,'minimum':best,'chosen':chosen})
    return out,profile
def support_block(rows,q,beta,S,K,n):
    hist=np.bincount([p for row in code(rows,q,beta,n) for p in row],minlength=n).astype(int).tolist();old=set(S);selected=sorted(sorted(range(n),key=lambda v:(-hist[v],v not in old,v))[:K]);return selected,hist
def preflight():
    rng=random.Random(151900);cases=[]
    for k in range(32):
        n=5;rows=[[rng.randrange(n) for _ in range(7)] for _ in range(3)];q=[0]+rng.sample(list(range(1,n)),n-1);beta=[0]+[rng.randrange(n) for _ in range(2)];K=1+k%4;S=sorted(rng.sample(range(n),K));newq,cost=q_block(make_data(rows,n),q,beta,S,n);oracle=min(errors(rows,[0]+list(p),beta,S,n) for p in itertools.permutations(range(1,n)));assert cost==oracle==errors(rows,newq,beta,S,n)
        newb,profile=beta_block(rows,newq,beta,S,n)
        for m in range(1,3):assert sum((newq[c]-t-newb[m])%n not in S for t,c in enumerate(rows[m]))==min(sum((newq[c]-t-b)%n not in S for t,c in enumerate(rows[m])) for b in range(n))
        newS,hist=support_block(rows,newq,newb,S,K,n);assert errors(rows,newq,newb,newS,n)==min(errors(rows,newq,newb,list(T),n) for T in itertools.combinations(range(n),K));cases.append({'rows':rows,'q_before':q,'beta_before':beta,'S_before':S,'q_after':newq,'q_optimum':cost,'beta_after':newb,'phase_profile':profile,'S_after':newS,'histogram':hist})
    return cases
def fit(inp):
    rows=inp['prefixes'];n=inp['n'];cap=inp['cap'];rng=random.Random(inp['fit_seed']);data=make_data(rows,n);profiles=[];selected=None;started=time.perf_counter();counts={'assignments':0,'phase_blocks':0,'phase_candidates':0,'support_blocks':0,'candidate_states':0}
    def candidate(q,beta,S):return {'errors':errors(rows,q,beta,S,n),'K':len(S),'q':q[:],'beta':beta[:],'S':S[:]}
    def order(c):return (c['errors'],c['K'],c['q'],c['beta'],c['S'])
    for K in range(1,cap+1):
        for restart in range(inp['restarts']):
            q=[0]+rng.sample(list(range(1,n)),n-1);beta=[0]+[rng.randrange(n) for _ in rows[1:]];S=sorted(rng.sample(range(n),K));best=candidate(q,beta,S);initial=best.copy();stage_best=[]
            for sweep in range(inp['sweeps']):
                q_input={'S':S[:],'beta':beta[:]};q,opt=q_block(data,q,beta,S,n);q_after=q[:];counts['assignments']+=1;c=candidate(q,beta,S);counts['candidate_states']+=1
                if order(c)<order(best):best=c
                beta,phase=beta_block(rows,q,beta,S,n);counts['phase_blocks']+=len(rows)-1;counts['phase_candidates']+=(len(rows)-1)*n;c=candidate(q,beta,S);counts['candidate_states']+=1
                if order(c)<order(best):best=c
                S,hist=support_block(rows,q,beta,S,K,n);counts['support_blocks']+=1;c=candidate(q,beta,S);counts['candidate_states']+=1
                if order(c)<order(best):best=c
                stage_best.append(best['errors'])
                if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
            profiles.append({'K':K,'restart':restart,'initial':initial,'winner':best,'stage_best_errors':stage_best,'last_q_input':q_input,'last_q_after':q_after,'last_q_optimum':opt,'last_phase_profile':phase,'last_beta_after':beta,'last_S_after':S,'last_histogram':hist})
            if selected is None or order(best)<order(selected):selected=best
    return {'status':'COMPLETE_FIXED_BUDGET','profiles':profiles,'selected':selected,'counts':counts,'seconds':time.perf_counter()-started}
