import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def codes(rows,q,beta,n):return [[(q[c]-i-beta[m])%n for i,c in enumerate(row)] for m,row in enumerate(rows)]
def cost(rows,q,beta,S,n):return sum(p not in S for row in codes(rows,q,beta,n) for p in row)
def matrix(rows,beta,S,n):
    M=[[0]*n for _ in range(n)];S=set(S)
    for m,row in enumerate(rows):
        for t,c in enumerate(row):
            for v in range(n):M[c][v]+=(v-t-beta[m])%n not in S
    return M
def dual_certificate(M,q,expected):
    n=len(q);pot=[0]*n;assert sorted(q)==list(range(n)) and q[0]==0
    for _ in range(n):
        changed=False
        for r in range(1,n):
            base=pot[q[r]]-M[r][q[r]]
            for v in range(1,n):
                if pot[v]>base+M[r][v]:pot[v]=base+M[r][v];changed=True
        if not changed:break
    assert not changed;u=[0]+[M[r][q[r]]-pot[q[r]] for r in range(1,n)]
    assert all(u[r]+pot[v]<=M[r][v] for r in range(1,n) for v in range(1,n));primal=M[0][0]+sum(M[r][q[r]] for r in range(1,n));dual=M[0][0]+sum(u[1:])+sum(pot[1:]);assert primal==dual==expected
    return {'u':u,'v':pot,'objective':primal}
def state(c,rows,n):
    assert sorted(c['q'])==list(range(n)) and c['q'][0]==c['beta'][0]==0 and len(c['beta'])==len(rows) and all(0<=b<n for b in c['beta']);assert c['S']==sorted(set(c['S'])) and len(c['S'])==c['K'] and all(0<=p<n for p in c['S']);assert c['errors']==cost(rows,c['q'],c['beta'],set(c['S']),n)
def order(c):return (c['errors'],c['K'],c['q'],c['beta'],c['S'])
def verify_fit(fit,inp):
    assert set(inp)=={'n','cap','prefixes','fit_seed','restarts','sweeps','seconds'} and inp['n']==83 and inp['cap']==37 and inp['fit_seed']==151 and inp['restarts']==8 and inp['sweeps']==32 and inp['seconds']==300 and sum(map(len,inp['prefixes']))==688
    rows=inp['prefixes'];n=inp['n'];assert fit['status']=='COMPLETE_FIXED_BUDGET' and fit['counts']=={'assignments':9472,'phase_blocks':75776,'phase_candidates':6289408,'support_blocks':9472,'candidate_states':28416} and len(fit['profiles'])==296 and fit['seconds']<300;rng=random.Random(151);certificates=[]
    for ix,p in enumerate(fit['profiles']):
        K=ix//8+1;restart=ix%8;assert p['K']==K and p['restart']==restart;q=[0]+rng.sample(list(range(1,n)),n-1);beta=[0]+[rng.randrange(n) for _ in rows[1:]];S=sorted(rng.sample(range(n),K));assert p['initial']=={'errors':cost(rows,q,beta,set(S),n),'K':K,'q':q,'beta':beta,'S':S};state(p['winner'],rows,n)
        assert len(p['stage_best_errors'])==32 and all(b<=a for a,b in zip([p['initial']['errors']]+p['stage_best_errors'],p['stage_best_errors'])) and p['stage_best_errors'][-1]==p['winner']['errors']
        qi=p['last_q_input'];assert len(qi['S'])==K and qi['S']==sorted(set(qi['S']));M=matrix(rows,qi['beta'],qi['S'],n);certificates.append(dual_certificate(M,p['last_q_after'],p['last_q_optimum']));q=p['last_q_after'];beta=p['last_beta_after'];assert beta[0]==0 and len(p['last_phase_profile'])==8
        for m,phase in enumerate(p['last_phase_profile'],1):
            costs=[sum((q[c]-t-b)%n not in qi['S'] for t,c in enumerate(rows[m])) for b in range(n)];best=min(costs);chosen=qi['beta'][m] if costs[qi['beta'][m]]==best else costs.index(best);assert phase=={'panel':m,'minimum':best,'chosen':chosen} and beta[m]==chosen
        hist=[0]*n
        for row in codes(rows,q,beta,n):
            for v in row:hist[v]+=1
        expected=sorted(sorted(range(n),key=lambda v:(-hist[v],v not in qi['S'],v))[:K]);assert p['last_histogram']==hist and p['last_S_after']==expected and p['winner']=={'errors':cost(rows,q,beta,set(expected),n),'K':K,'q':q,'beta':beta,'S':expected}
    assert fit['selected']==min((p['winner'] for p in fit['profiles']),key=order);return certificates
def verify_sources(src):
    lengths=src['lengths'];cells=0;prefixes=0
    for i,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(151001+i);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];beta=[rng.randrange(83) for _ in lengths];off=beta[0];beta=[(b-off)%83 for b in beta];S=sorted(rng.sample(range(83),[26,37,26,37][i]));assert [s['q'],s['beta'],s['S']]==[q,beta,S]
        initial=sorted(range(83),key=lambda c:q[c])
        for m,n in enumerate(lengths):
            b=beta[m];wheel=initial[b:]+initial[:b];last=None;plain=[];raw=[]
            for t in range(n):
                allowed=[v for v in S if wheel[v]!=last];v=rng.choice(allowed);plain.append(v);last=wheel[v];raw.append(last);wheel=wheel[1:]+wheel[:1]
            assert plain==s['codes'][m] and raw==s['raw'][m]
        control=pair['conjugate'];rename=list(range(83));random.Random(151100+i).shuffle(rename);qnew=[0]*83
        for c in range(83):qnew[rename[c]]=q[c]
        off=qnew[0];qnew=[(v-off)%83 for v in qnew];assert control['rename']==rename and control['q']==qnew and control['beta']==beta and control['S']==sorted((v-off)%83 for v in S) and control['raw']==[[rename[c] for c in row] for row in s['raw']] and control['codes']==[[(v-off)%83 for v in row] for row in s['codes']]
        for case in (s,control):
            assert case['key_sha256']==digest([case['q'],case['beta'],case['S']]) and len(case['raw'])==9 and [len(row) for row in case['raw']]==lengths and sum(map(len,case['raw']))==1036 and case['q'][0]==case['beta'][0]==0;C=sorted(range(83),key=lambda c:case['q'][c])
            for m,row in enumerate(case['raw']):
                wheel=C[case['beta'][m]:]+C[:case['beta'][m]]
                for t,c in enumerate(row):assert wheel[case['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
            pre=[row[:2*len(row)//3] for row in case['raw']];assert cost(pre,case['q'],case['beta'],set(case['S']),83)==0;prefixes+=sum(map(len,pre))
    return cells,prefixes
def tiny(cases):
    assert len(cases)==32
    for c in cases:
        rows=c['rows'];q=c['q_after'];S=c['S_before'];beta=c['beta_before'];minimum=min(cost(rows,[0]+list(p),beta,set(S),5) for p in itertools.permutations(range(1,5)));assert minimum==c['q_optimum']==cost(rows,q,beta,set(S),5)
        for m,p in enumerate(c['phase_profile'],1):
            values=[sum((q[x]-t-b)%5 not in S for t,x in enumerate(rows[m])) for b in range(5)];best=min(values);chosen=beta[m] if values[beta[m]]==best else values.index(best);assert p=={'panel':m,'minimum':best,'chosen':chosen} and c['beta_after'][m]==chosen
        B=c['beta_after'];K=len(S);assert cost(rows,q,B,set(c['S_after']),5)==min(cost(rows,q,B,set(T),5) for T in itertools.combinations(range(5),K));assert cost(rows,q,B,set(c['S_after']),5)<=cost(rows,q,B,set(S),5)<=minimum<=cost(rows,c['q_before'],beta,set(S),5)
def main():
    src=json.loads((P/'sources.json').read_text());assert src['engine_sha256']==sha(P/'engine.py') and src['prepare_sha256']==sha(P/'prepare.py') and src['protocol_sha256']==sha(P/'PROTOCOL.md') and src['corpus_sha256']==sha(ROOT/'data/corpus.json');actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert list(actual)==src['names'] and [len(row) for row in actual.values()]==src['lengths'];tiny(src['preflight']);source_cells,source_prefix=verify_sources(src);summaries=[];certificate_artifact={};fit_payloads=[]
    for kind in ('original','conjugate'):
        input_path=P/('0_'+kind+'_input.json');fit_path=P/('0_'+kind+'_fit.json');inp=json.loads(input_path.read_text());f=json.loads(fit_path.read_text());s=src['sources'][0][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in s['raw']] and f['input_sha256']==sha(input_path) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');certificates=verify_fit(f,inp);certificate_artifact[kind]=certificates;fit_payloads.append((f,inp));selected=f['selected'];decoded=codes(s['raw'],selected['q'],selected['beta'],83);correct=0;prefix_correct=0
        for row,truth in zip(decoded,s['codes']):
            cut=2*len(row)//3;correct+=sum(a==b for a,b in zip(row[cut:],truth[cut:]));prefix_correct+=sum(a==b for a,b in zip(row[:cut],truth[:cut]))
        exact=selected['q']==s['q'] and selected['beta']==s['beta'] and selected['S']==s['S'];passed=exact and correct==348;assert selected['errors']>0 and cost(inp['prefixes'],s['q'],s['beta'],set(s['S']),83)==0
        winners=[p for p in f['profiles'] if p['winner']==selected];assert winners and all(p['last_q_input']['S']==selected['S'] and p['last_q_input']['beta']==selected['beta'] and p['last_q_after']==selected['q'] for p in winners)
        summaries.append({'kind':kind,'prefix_errors':selected['errors'],'selected_K':selected['K'],'true_K':len(s['S']),'q_coordinates_correct':sum(a==b for a,b in zip(selected['q'],s['q'])),'beta_coordinates_correct':sum(a==b for a,b in zip(selected['beta'],s['beta'])),'prefix_codes_correct':prefix_correct,'suffix_codes_correct':correct,'exact_key':exact,'gate':passed,'selected_conditional_block_fixed_point':True,'seconds':f['seconds'],'selected_key_sha256':digest([selected['q'],selected['beta'],selected['S']]),'input_sha256':sha(input_path),'fit_sha256':sha(fit_path)})
    assert not any(s['gate'] for s in summaries)
    for i in range(1,4):
        for kind in ('original','conjugate'):assert not (P/(str(i)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=fit_payloads[0]
    for mode in range(3):
        bad=copy.deepcopy(f);wrong=copy.deepcopy(inp)
        if mode==0:bad['profiles'][0]['winner']['q'][0],bad['profiles'][0]['winner']['q'][1]=bad['profiles'][0]['winner']['q'][1],bad['profiles'][0]['winner']['q'][0]
        elif mode==1:bad['profiles'][0]['last_q_optimum']+=1
        else:wrong['prefixes'][0].append(0)
        try:verify_fit(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;(P/'assignment_dual_certificates.json').write_text(json.dumps(certificate_artifact,indent=2)+'\n');out={'status':'FAILED_FIRST_FRESH_PAIR_RECOVERY_GATE','summaries':summaries,'actual_fits':0,'remaining_fits_unrun':6,'saved_restart_profiles':592,'final_assignment_dual_certificates':592,'dual_inequalities':592*82*82,'total_assignments':18944,'total_phase_blocks':151552,'total_phase_candidates':12578816,'total_support_blocks':18944,'source_physical_cells':source_cells,'source_prefix_membership_cells':source_prefix,'tiny_block_oracles':32,'damage_cases':damages,'producer_engine_sha256':sha(P/'engine.py'),'checker_sha256':sha(Path(__file__)),'sources_sha256':sha(P/'sources.json'),'dual_certificates_sha256':sha(P/'assignment_dual_certificates.json'),'scope':'Two complete fresh synthetic fits, same conditional-block budgets. Independently audit all saved restart winners/final q assignment duals; not all intermediate calls or joint global optimum. No actual fit, language/key/meaning or cipher exclusion.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
