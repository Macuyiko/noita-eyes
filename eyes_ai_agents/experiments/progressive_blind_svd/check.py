import cmath,copy,hashlib,importlib.util,json,math,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_scalar',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def matrix_modes(rows,n,modes):
    m=len(rows);assert len(modes)==(n-1)//2;worst=0
    for k,x in enumerate(modes,1):
        assert x['mode']==k and len(x['U'])==m and all(len(row)==m for row in x['U']) and len(x['Vh'])==m and all(len(row)==n for row in x['Vh']) and len(x['s'])==m
        U=[[complex(*v) for v in row] for row in x['U']];V=[[complex(*v) for v in row] for row in x['Vh']];s=x['s'];assert all(math.isfinite(a) and a>=0 for a in s) and all(a>=b for a,b in zip(s,s[1:]))
        Z=[[0j]*n for _ in rows]
        for a,row in enumerate(rows):
            for t,c in enumerate(row):Z[a][c]+=cmath.rect(1,2*math.pi*k*t/n)
        for a in range(m):
            for c in range(n):
                error=abs(Z[a][c]-sum(U[a][b]*s[b]*V[b][c] for b in range(m)));assert error<1e-8;worst=max(worst,error)
        for a in range(m):
            for b in range(m):
                assert abs(sum(U[c][a].conjugate()*U[c][b] for c in range(m))-(a==b))<1e-8
                assert abs(sum(V[a][c]*V[b][c].conjugate() for c in range(n))-(a==b))<1e-8
        B=[0]*m
        if abs(U[0][0])>1e-12:B=[int(round(-math.atan2((U[a][0]*U[0][0].conjugate()).imag,(U[a][0]*U[0][0].conjugate()).real)*n/(2*math.pi)))*pow(k,-1,n)%n for a in range(m)]
        bins=[0 if abs(z)<=1e-12 else int(round((math.atan2(z.imag,z.real)%(2*math.pi))/(2*math.pi)*10**12))%10**12 for z in V[0]];assert bins==x['phase_bins'];order=sorted(range(n),key=lambda c:(bins[c],c));q=[0]*n
        for rank,c in enumerate(order):q[c]=rank*pow(k,-1,n)%n
        off=q[0];q=[(v-off)%n for v in q];assert x['q']==q and x['beta']==B and sorted(q)==list(range(n)) and q[0]==B[0]==0
    return worst

def histogram(rows,q,B,n):
    out=[0]*n
    for row in h.codes(rows,q,B,n):
        for v in row:out[v]+=1
    return out

def preflight(pf):
    h.tiny(pf['assignment_cases']);rng=random.Random(164900);cells=0;residual=0
    for p in pf['SVD_plants']:
        q=[0]+rng.sample(list(range(1,7)),6);B=[0]+[rng.randrange(7) for _ in range(2)];assert p['q']==q and p['beta']==B;C=sorted(range(7),key=lambda c:q[c])
        for m,row in enumerate(p['raw']):
            wheel=C[B[m]:]+C[:B[m]];out=[]
            for _ in range(14):out.append(wheel[0]);wheel=wheel[1:]+wheel[:1];cells+=1
            assert row==out
        residual=max(residual,matrix_modes(p['raw'],7,p['modes']));assert all(x['q']==q and x['beta']==B for x in p['modes'])
    assert len(pf['SVD_plants'])==12;return cells,residual

def sources(src):
    cells=0;coverage=[]
    for j,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(164001+j);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];B=[rng.randrange(83) for _ in src['lengths']];off=B[0];B=[(v-off)%83 for v in B];S=sorted(rng.sample(range(83),[26,37,26,37][j]));assert [s['q'],s['beta'],s['S']]==[q,B,S] and s['seed']==164001+j;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[B[m]:]+C[:B[m]];row=[];codes=[];last=None
            for _ in range(length):
                p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);codes.append(p);wheel=wheel[1:]+wheel[:1]
            assert row==s['raw'][m] and codes==s['codes'][m]
        rename=list(range(83));random.Random(164100+j).shuffle(rename);conj=pair['conjugate'];Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q];assert conj['rename_seed']==164100+j and conj['rename']==rename and conj['q']==Q and conj['beta']==B and conj['S']==sorted((p-off)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in s['raw']] and conj['codes']==[[(p-off)%83 for p in row] for row in s['codes']]
        for key in (s,conj):
            assert key['key_sha256']==h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'];C=sorted(range(83),key=lambda c:key['q'][c])
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
            pre=[row[:2*len(row)//3] for row in key['raw']];assert h.cost(pre,key['q'],key['beta'],set(key['S']),83)==0;coverage.append(len({c for row in pre for c in row}))
    return cells,coverage

def verify(f,inp,progress=False):
    assert set(inp)=={'n','cap','prefixes','fit_seed','sweeps','seconds'} and (inp['n'],inp['cap'],inp['fit_seed'],inp['sweeps'],inp['seconds'])==(83,37,164,32,600) and sum(map(len,inp['prefixes']))==688
    assert f['status']=='COMPLETE_BLIND_SVD_ABLATION' and f['seconds']<600;rows=inp['prefixes'];residual=matrix_modes(rows,83,f['SVD_modes']);rng=random.Random(164);randoms=[{'q':[0]+rng.sample(list(range(1,83)),82),'beta':[0]+[rng.randrange(83) for _ in range(8)]} for _ in range(41)];assert f['random_orders']==randoms;certificates={}
    for arm,initials in [('SVD',f['SVD_modes']),('random',randoms)]:
        a=f['arms'][arm];assert len(a['profiles'])==1517 and a['assignments']==48544;duals=[]
        for ix,p in enumerate(a['profiles']):
            K=ix//41+1;start=ix%41;assert p['K']==K and p['initial_index']==start;q=initials[start]['q'];B=initials[start]['beta'];H=histogram(rows,q,B,83);S=sorted(sorted(range(83),key=lambda v:(-H[v],v))[:K]);assert p['initial']=={'q':q,'beta':B,'S':S,'errors':h.cost(rows,q,B,set(S),83)};key=p['winner'];h.state(key,rows,83);assert key['K']==K
            hist=p['history'];assert len(hist)==32 and hist[-1]==key['errors'] and all(b<=a for a,b in zip([p['initial']['errors']]+hist,hist));T=p['last_q_input_S'];before=p['last_q_input_beta'];assert T==sorted(set(T)) and len(T)==K and len(before)==9 and before[0]==0
            duals.append(h.dual_certificate(h.matrix(rows,before,T,83),key['q'],p['last_q_optimum']))
            B=before[:];phase=[]
            for m in range(1,9):
                costs=[sum((key['q'][c]-t-b)%83 not in T for t,c in enumerate(rows[m])) for b in range(83)];minimum=min(costs);chosen=before[m] if costs[before[m]]==minimum else costs.index(minimum);B[m]=chosen;phase.append({'panel':m,'minimum':minimum,'chosen':chosen})
            assert phase==p['last_phase_profile'] and B==key['beta'] and p['last_phase_cost']==h.cost(rows,key['q'],B,set(T),83)
            H=histogram(rows,key['q'],B,83);expected=sorted(sorted(range(83),key=lambda v:(-H[v],v not in T,v))[:K]);assert H==p['last_histogram'] and key['S']==expected and key['errors']<=p['last_phase_cost']<=p['last_q_optimum']<=([p['initial']['errors']]+hist)[-2]
            trim=[v for v in expected if H[v]>0];assert p['canonical']==dict(key,S=trim,K=len(trim)) and h.cost(rows,key['q'],B,set(trim),83)==key['errors']
            if progress and ix%400==0:print(json.dumps({'arm':arm,'audit_profile':ix,'duals':len(duals)}),flush=True)
        best=min((p['canonical'] for p in a['profiles']),key=h.order);assert a['selected']==best and a['profiles'][a['selected_profile_index']]['canonical']==best;certificates[arm]=duals
    return certificates,residual

def main():
    j=int(sys.argv[1]) if len(sys.argv)>1 else 0;assert 0<=j<4;src=json.loads((P/'sources.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','engine_sha256':P/'engine.py','source_helper_sha256':P.parent/'progressive_joint_recovery/prepare.py','assignment_helper_sha256':P.parent/'progressive_assignment/engine.py','corpus_sha256':ROOT/'data/corpus.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()]
    for kind in ('original','conjugate'):assert (P/(str(j)+'_'+kind+'_fit.json')).exists()
    for i in range(j):assert json.loads((P/(str(i)+'_audit.json')).read_text())['SVD_pair_gate']
    plantcells,tinyresidual=preflight(src['preflight']);cells,coverage=sources(src);summary=[];certificates={};payload=[];residuals=[]
    for kind in ('original','conjugate'):
        ip=P/(str(j)+'_'+kind+'_input.json');fp=P/(str(j)+'_'+kind+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());truth=src['sources'][j][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and f['input_sha256']==sha(ip) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');certificates[kind],residual=verify(f,inp,True);residuals.append(residual);payload.append((f,inp))
        for arm,a in f['arms'].items():
            key=a['selected'];decoded=h.codes(truth['raw'],key['q'],key['beta'],83);pre=suf=0
            for row,want in zip(decoded,truth['codes']):
                cut=2*len(row)//3;pre+=sum(a==b for a,b in zip(row[:cut],want[:cut]));suf+=sum(a==b for a,b in zip(row[cut:],want[cut:]))
            exact=all(key[k]==truth[k] for k in ('q','beta','S'));summary.append({'kind':kind,'arm':arm,'prefix_errors':key['errors'],'selected_K':key['K'],'true_K':len(truth['S']),'q_correct':sum(a==b for a,b in zip(key['q'],truth['q'])),'beta_correct_including_anchor':sum(a==b for a,b in zip(key['beta'],truth['beta'])),'prefix_codes_correct':pre,'suffix_codes_correct':suf,'gate':exact and suf==348,'ORACLE_information_supplied':False,'seconds_whole_worker':f['seconds'],'selected_key_sha256':h.digest([key['q'],key['beta'],key['S']]),'input_sha256':sha(ip),'fit_sha256':sha(fp)})
    passed=all(s['gate'] for s in summary if s['arm']=='SVD')
    if not passed:
        for i in range(j+1,4):
            for kind in ('original','conjugate'):assert not (P/(str(i)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=payload[0]
    for mode in range(3):
        bad=copy.deepcopy(f);wrong=copy.deepcopy(inp)
        if mode==0:bad['SVD_modes'][0]['U'][0][0][0]+=0.5
        elif mode==1:bad['arms']['SVD']['profiles'][0]['last_phase_profile'][0]['minimum']+=1
        else:wrong['prefixes'][0].append(0)
        try:verify(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;dp=P/(str(j)+'_dual_certificates.json');dp.write_text(json.dumps(certificates,indent=2)+'\n')
    out={'status':'PASS_BLIND_SVD_PAIR' if passed else 'FAILED_BLIND_SVD_PAIR','pair_index':j,'SVD_pair_gate':passed,'summaries':summary,'ORACLE_information_supplied':False,'actual_fits':0,'remaining_workers_unrun':2*(3-j),'last_assignment_duals':6068,'dual_inequalities':6068*82*82,'native_assignments':194176,'audited_last_phase_profiles':6068,'audited_last_phase_values':6068*8*83,'source_physical_cells':cells,'prefix_label_coverage':coverage,'native_tiny_fixtures':32,'SVD_complete_period_plants':12,'SVD_plant_physical_cells':plantcells,'maximum_actual_SVD_residuals':residuals,'maximum_tiny_SVD_residual':tinyresidual,'damage_cases':damages,'sources_sha256':sha(P/'sources.json'),'checker_sha256':sha(Path(__file__)),'independent_scalar_helper_sha256':sha(P.parent/'progressive_assignment/check.py'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'dual_certificates_sha256':sha(dp),'scope':'Blind synthetic whole-key gate; equal-budget random ablation and equivalent relabelling, not actual Eyes evidence/statistical independent replications. Numerical SVD identity and all saved last assignment/phase/support optima checked, not earlier sweeps or global optimum.'};(P/(str(j)+'_audit.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
