import cmath,importlib.util,math,random,time
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('assignment',P.parent/'progressive_assignment/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def seeds(rows,B,n):
    A=[[0]*n for _ in range(n)]
    for m,row in enumerate(rows):
        for t,c in enumerate(row):A[c][(t+B[m])%n]+=1
    out=[]
    for k in range(1,(n+1)//2):
        coeff=[cmath.exp(2j*math.pi*k*r/n) for r in range(n)];Z=[complex(math.fsum(a*z.real for a,z in zip(row,coeff)),math.fsum(a*z.imag for a,z in zip(row,coeff))) for row in A];bins=[0 if abs(z)<=1e-12 else int(round((cmath.phase(z)%(2*math.pi))/(2*math.pi)*10**12))%10**12 for z in Z];order=sorted(range(n),key=lambda c:(bins[c],c));ranks=[0]*n
        for r,c in enumerate(order):ranks[c]=r
        q=[r*pow(k,-1,n)%n for r in ranks];off=q[0];q=[(v-off)%n for v in q];out.append({'mode':k,'real':[z.real for z in Z],'imag':[z.imag for z in Z],'phase_bins':bins,'q':q})
    return A,out

def preflight():
    pf=h.preflight();rng=random.Random(162900);plants=[]
    for j in range(16):
        n=7;q=[0]+rng.sample(list(range(1,n)),n-1);B=[0]+[rng.randrange(n) for _ in range(2)];C=sorted(range(n),key=lambda c:q[c]);rows=[[C[(t+B[m])%n] for t in range(2*n)] for m in range(3)];A,modes=seeds(rows,B,n);assert all(x['q']==q for x in modes);plants.append({'q':q,'beta':B,'raw':rows,'A':A,'modes':modes})
    return {'assignment_cases':pf,'Fourier_plants':plants}

def fit(inp,progress):
    rows=inp['prefixes'];B=inp['beta'];n=inp['n'];A,modes=seeds(rows,B,n);rng=random.Random(inp['fit_seed']);randoms=[[0]+rng.sample(list(range(1,n)),n-1) for _ in modes];data=h.make_data(rows,n);started=time.perf_counter();arms={}
    for arm,initials in [('Fourier',[x['q'] for x in modes]),('random',randoms)]:
        profiles=[];selected=None
        for K in range(1,inp['cap']+1):
            for ix,Q in enumerate(initials):
                q=Q[:];S,H=h.support_block(rows,q,B,[],K,n);initial={'q':q[:],'S':S[:],'errors':h.errors(rows,q,B,S,n)};history=[]
                for sweep in range(inp['sweeps']):
                    before=S[:];q,opt=h.q_block(data,q,B,S,n);S,H=h.support_block(rows,q,B,S,K,n);error=h.errors(rows,q,B,S,n);history.append(error)
                winner={'errors':error,'K':K,'q':q[:],'beta':B[:],'S':S[:]};profiles.append({'K':K,'initial_index':ix,'initial':initial,'history':history,'winner':winner,'last_q_input_S':before,'last_q_optimum':opt,'last_histogram':H})
                if selected is None or (error,K,q,B,S)<(selected['errors'],selected['K'],selected['q'],selected['beta'],selected['S']):selected=winner
                if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','arms':arms,'partial_arm':arm,'profiles':profiles,'seconds':time.perf_counter()-started}
            if K%5==0 or K==37:progress({'arm':arm,'K_complete':K,'seconds':time.perf_counter()-started,'best_errors':selected['errors']})
        arms[arm]={'profiles':profiles,'selected':selected,'assignments':len(profiles)*inp['sweeps']}
    return {'status':'COMPLETE_ORACLE_PHASE_FOURIER_ABLATION','A':A,'Fourier_modes':modes,'random_orders':randoms,'arms':arms,'seconds':time.perf_counter()-started}
