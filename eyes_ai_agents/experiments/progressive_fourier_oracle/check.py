import cmath,copy,hashlib,importlib.util,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_scalar',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def histogram(rows,q,B,n):
    H=[0]*n
    for row in h.codes(rows,q,B,n):
        for p in row:H[p]+=1
    return H

def modes(rows,B,n,recorded):
    A=[[0]*n for _ in range(n)]
    for m,row in enumerate(rows):
        for t,c in enumerate(row):A[c][(t+B[m])%n]+=1
    assert len(recorded)==(n-1)//2
    for k,x in enumerate(recorded,1):
        Z=[]
        for c in range(n):Z.append(sum((cmath.rect(1,2*math.pi*k*((t+B[m])%n)/n) for m,row in enumerate(rows) for t,v in enumerate(row) if v==c),0j))
        assert x['mode']==k and all(abs(z-complex(a,b))<1e-9 for z,a,b in zip(Z,x['real'],x['imag']))
        bins=[0 if abs(z)<=1e-12 else int(round((cmath.phase(z)%(2*math.pi))/(2*math.pi)*10**12))%10**12 for z in Z];assert bins==x['phase_bins'];order=sorted(range(n),key=lambda c:(bins[c],c));q=[0]*n
        for rank,c in enumerate(order):q[c]=rank*pow(k,-1,n)%n
        offset=q[0];q=[(v-offset)%n for v in q];assert q==x['q'] and sorted(q)==list(range(n))
    return A

def preflight(pf):
    h.tiny(pf['assignment_cases']);rng=random.Random(162900);cells=0
    for p in pf['Fourier_plants']:
        q=[0]+rng.sample(list(range(1,7)),6);B=[0]+[rng.randrange(7) for _ in range(2)];assert p['q']==q and p['beta']==B;C=sorted(range(7),key=lambda c:q[c])
        for m,row in enumerate(p['raw']):
            wheel=C[B[m]:]+C[:B[m]];observed=[]
            for _ in range(14):observed.append(wheel[0]);wheel=wheel[1:]+wheel[:1];cells+=1
            assert row==observed
        assert modes(p['raw'],B,7,p['modes'])==p['A'] and all(x['q']==q for x in p['modes'])
    assert len(pf['Fourier_plants'])==16;return cells

def sources(src):
    cells=0;coverage=[]
    for j,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(162001+j);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];B=[rng.randrange(83) for _ in src['lengths']];off=B[0];B=[(v-off)%83 for v in B];S=sorted(rng.sample(range(83),[26,37,26,37][j]));assert [s['q'],s['beta'],s['S']]==[q,B,S] and s['seed']==162001+j;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[B[m]:]+C[:B[m]];row=[];codes=[];last=None
            for _ in range(length):
                p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);codes.append(p);wheel=wheel[1:]+wheel[:1]
            assert row==s['raw'][m] and codes==s['codes'][m]
        rename=list(range(83));random.Random(162100+j).shuffle(rename);conj=pair['conjugate'];Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q];assert conj['rename_seed']==162100+j and conj['rename']==rename and conj['q']==Q and conj['beta']==B and conj['S']==sorted((p-off)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in s['raw']] and conj['codes']==[[(p-off)%83 for p in row] for row in s['codes']]
        for key in (s,conj):
            assert key['key_sha256']==h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'];C=sorted(range(83),key=lambda c:key['q'][c])
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
            coverage.append(len({c for row in key['raw'] for c in row[:2*len(row)//3]}))
    return cells,coverage

def verify(f,inp,progress=False):
    assert set(inp)=={'n','cap','prefixes','beta','fit_seed','sweeps','seconds'} and (inp['n'],inp['cap'],inp['fit_seed'],inp['sweeps'],inp['seconds'])==(83,37,162,32,600) and sum(map(len,inp['prefixes']))==688 and len(inp['beta'])==9 and inp['beta'][0]==0
    assert f['status']=='COMPLETE_ORACLE_PHASE_FOURIER_ABLATION' and f['seconds']<600;rows=inp['prefixes'];B=inp['beta'];assert f['A']==modes(rows,B,83,f['Fourier_modes']);rng=random.Random(162);randoms=[[0]+rng.sample(list(range(1,83)),82) for _ in range(41)];assert f['random_orders']==randoms;certificates={}
    for arm,initials in [('Fourier',[x['q'] for x in f['Fourier_modes']]),('random',randoms)]:
        a=f['arms'][arm];assert len(a['profiles'])==1517 and a['assignments']==48544;duals=[]
        for ix,p in enumerate(a['profiles']):
            K=ix//41+1;start=ix%41;assert p['K']==K and p['initial_index']==start;q=initials[start];H=histogram(rows,q,B,83);S=sorted(sorted(range(83),key=lambda v:(-H[v],v))[:K]);assert p['initial']=={'q':q,'S':S,'errors':h.cost(rows,q,B,set(S),83)};key=p['winner'];h.state(key,rows,83);assert key['K']==K and key['beta']==B
            hist=p['history'];assert len(hist)==32 and hist[-1]==key['errors'] and all(b<=a for a,b in zip([p['initial']['errors']]+hist,hist));T=p['last_q_input_S'];assert T==sorted(set(T)) and len(T)==K
            duals.append(h.dual_certificate(h.matrix(rows,B,T,83),key['q'],p['last_q_optimum']))
            H=histogram(rows,key['q'],B,83);expected=sorted(sorted(range(83),key=lambda v:(-H[v],v not in T,v))[:K]);assert H==p['last_histogram'] and key['S']==expected and key['errors']<=p['last_q_optimum']<=([p['initial']['errors']]+hist)[-2]
            if progress and ix%400==0:print(json.dumps({'arm':arm,'audit_profile':ix,'duals':len(duals)}),flush=True)
        assert a['selected']==min((p['winner'] for p in a['profiles']),key=h.order);certificates[arm]=duals
    return certificates

def main():
    src=json.loads((P/'sources.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','engine_sha256':P/'engine.py','source_helper_sha256':P.parent/'progressive_joint_recovery/prepare.py','assignment_helper_sha256':P.parent/'progressive_assignment/engine.py','corpus_sha256':ROOT/'data/corpus.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()];plantcells=preflight(src['preflight']);cells,coverage=sources(src);summary=[];certificates={};payload=[]
    for kind in ('original','conjugate'):
        ip=P/('0_'+kind+'_input.json');fp=P/('0_'+kind+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());truth=src['sources'][0][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and inp['beta']==truth['beta'] and f['input_sha256']==sha(ip) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');certificates[kind]=verify(f,inp,True);payload.append((f,inp))
        for arm,a in f['arms'].items():
            key=a['selected'];decoded=h.codes(truth['raw'],key['q'],key['beta'],83);prefix=suffix=0
            for row,want in zip(decoded,truth['codes']):
                cut=2*len(row)//3;prefix+=sum(a==b for a,b in zip(row[:cut],want[:cut]));suffix+=sum(a==b for a,b in zip(row[cut:],want[cut:]))
            observed={p for row in h.codes(inp['prefixes'],key['q'],key['beta'],83) for p in row};pool=[{'declared_K':p['K'],'initial_index':p['initial_index']} for p in a['profiles'] if p['winner']['q']==truth['q']]
            exact=key['q']==truth['q'] and key['S']==truth['S'];summary.append({'kind':kind,'arm':arm,'prefix_errors':key['errors'],'selected_K':key['K'],'true_K':len(truth['S']),'q_coordinates_correct':sum(a==b for a,b in zip(key['q'],truth['q'])),'prefix_codes_correct':prefix,'suffix_codes_correct':suffix,'gate':exact and suffix==348,'ORACLE_beta_supplied':True,'inactive_selected_support_values':sorted(set(key['S'])-observed),'postfit_truth_q_pool_matches_NOT_selection':pool,'seconds_whole_worker':f['seconds'],'selected_key_sha256':h.digest([key['q'],key['beta'],key['S']]),'input_sha256':sha(ip),'fit_sha256':sha(fp)})
    assert not all(x['gate'] for x in summary if x['arm']=='Fourier')
    for j in range(1,4):
        for kind in ('original','conjugate'):assert not (P/(str(j)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=payload[0]
    for mode in range(3):
        bad=copy.deepcopy(f);wrong=copy.deepcopy(inp)
        if mode==0:bad['arms']['Fourier']['profiles'][0]['winner']['q'][0],bad['arms']['Fourier']['profiles'][0]['winner']['q'][1]=bad['arms']['Fourier']['profiles'][0]['winner']['q'][1],bad['arms']['Fourier']['profiles'][0]['winner']['q'][0]
        elif mode==1:bad['arms']['Fourier']['profiles'][0]['initial']['errors']+=1
        else:wrong['prefixes'][0].append(0)
        try:verify(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;(P/'dual_certificates.json').write_text(json.dumps(certificates,indent=2)+'\n')
    out={'status':'FAILED_FIRST_SUPPLIED_PHASE_FOURIER_PAIR','summaries':summary,'ORACLE_beta_supplied':True,'actual_fits':0,'remaining_workers_unrun':6,'last_chosen_assignment_duals':6068,'dual_inequalities':6068*82*82,'native_assignment_calls':194176,'source_physical_cells':cells,'prefix_label_coverage':coverage,'tiny_assignment_fixtures':32,'supplied_key_Fourier_plants':16,'plant_modes':48,'plant_physical_cells':plantcells,'damage_cases':damages,'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'checker_sha256':sha(Path(__file__)),'independent_scalar_helper_sha256':sha(P.parent/'progressive_assignment/check.py'),'dual_certificates_sha256':sha(P/'dual_certificates.json'),'scope':'Supplied-beta ordering/support component gate, same-source equal-budget initialization ablation; all final assignment optima checked, not all native calls/earlier sweeps/global model optimum or blind full-key recovery.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
