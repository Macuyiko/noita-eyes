import cmath,importlib.util,math,random,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('assignment',P.parent/'progressive_assignment/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def pairs(a):return np.stack((a.real,a.imag),axis=-1).tolist()
def seeds(rows,n):
    out=[]
    for k in range(1,(n+1)//2):
        Z=np.zeros((len(rows),n),dtype=np.complex128)
        for m,row in enumerate(rows):
            for t,c in enumerate(row):Z[m,c]+=cmath.exp(2j*math.pi*k*t/n)
        U,s,Vh=np.linalg.svd(Z,full_matrices=False);B=[0]*len(rows)
        if abs(U[0,0])>1e-12:B=[int(round(-cmath.phase(z*U[0,0].conjugate())*n/(2*math.pi)))*pow(k,-1,n)%n for z in U[:,0]]
        bins=[0 if abs(z)<=1e-12 else int(round((cmath.phase(z)%(2*math.pi))/(2*math.pi)*10**12))%10**12 for z in Vh[0]];order=sorted(range(n),key=lambda c:(bins[c],c));q=[0]*n
        for r,c in enumerate(order):q[c]=r*pow(k,-1,n)%n
        off=q[0];q=[(v-off)%n for v in q];out.append({'mode':k,'U':pairs(U),'s':s.tolist(),'Vh':pairs(Vh),'phase_bins':bins,'q':q,'beta':B})
    return out
def preflight():
    pf=h.preflight();rng=random.Random(164900);plants=[]
    for j in range(12):
        n=7;q=[0]+rng.sample(list(range(1,n)),n-1);B=[0]+[rng.randrange(n) for _ in range(2)];C=sorted(range(n),key=lambda c:q[c]);rows=[[C[(t+B[m])%n] for t in range(2*n)] for m in range(3)];modes=seeds(rows,n);assert all(x['q']==q and x['beta']==B for x in modes);plants.append({'q':q,'beta':B,'raw':rows,'modes':modes})
    return {'assignment_cases':pf,'SVD_plants':plants}
def fit(inp,progress):
    rows=inp['prefixes'];n=inp['n'];initials=seeds(rows,n);rng=random.Random(inp['fit_seed']);randoms=[{'q':[0]+rng.sample(list(range(1,n)),n-1),'beta':[0]+[rng.randrange(n) for _ in rows[1:]]} for _ in initials];data=h.make_data(rows,n);started=time.perf_counter();arms={}
    for arm,starts in [('SVD',initials),('random',randoms)]:
        profiles=[];selected=None;selected_index=None
        for K in range(1,inp['cap']+1):
            for ix,Q in enumerate(starts):
                q=Q['q'][:];B=Q['beta'][:];S,H=h.support_block(rows,q,B,[],K,n);initial={'q':q[:],'beta':B[:],'S':S[:],'errors':h.errors(rows,q,B,S,n)};history=[]
                for sweep in range(inp['sweeps']):
                    beforeS=S[:];beforeB=B[:];q,opt=h.q_block(data,q,B,S,n);B,phase=h.beta_block(rows,q,B,S,n);phasecost=h.errors(rows,q,B,S,n);S,H=h.support_block(rows,q,B,S,K,n);error=h.errors(rows,q,B,S,n);history.append(error)
                winner={'errors':error,'K':K,'q':q[:],'beta':B[:],'S':S[:]};used={p for row in h.code(rows,q,B,n) for p in row};trim=[v for v in S if v in used];canonical=dict(winner,S=trim,K=len(trim));profiles.append({'K':K,'initial_index':ix,'initial':initial,'history':history,'winner':winner,'canonical':canonical,'last_q_input_S':beforeS,'last_q_input_beta':beforeB,'last_q_optimum':opt,'last_phase_profile':phase,'last_phase_cost':phasecost,'last_histogram':H})
                if selected is None or (error,canonical['K'],q,B,trim)<(selected['errors'],selected['K'],selected['q'],selected['beta'],selected['S']):selected=canonical;selected_index=len(profiles)-1
                if time.perf_counter()-started>inp['seconds']:return {'status':'UNKNOWN_INCOMPLETE','arms':arms,'partial_arm':arm,'profiles':profiles,'seconds':time.perf_counter()-started}
            if K%5==0 or K==37:progress({'arm':arm,'K_complete':K,'seconds':time.perf_counter()-started,'best_errors':selected['errors']})
        arms[arm]={'profiles':profiles,'selected':selected,'selected_profile_index':selected_index,'assignments':len(profiles)*inp['sweeps']}
    return {'status':'COMPLETE_BLIND_SVD_ABLATION','SVD_modes':initials,'random_orders':randoms,'arms':arms,'seconds':time.perf_counter()-started}
