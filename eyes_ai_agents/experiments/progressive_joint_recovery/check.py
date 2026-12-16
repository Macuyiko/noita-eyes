import copy,hashlib,importlib.util,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_scalar',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def histogram(rows,q,beta,n):
    H=[0]*n
    for row in h.codes(rows,q,beta,n):
        for v in row:H[v]+=1
    return H
def block(x,rows,K,all_maps=None):
    n=83;m=x['panel'];q=x['q_before'];beta=x['beta_before'];S=x['S_before'];assert sorted(q)==list(range(n)) and q[0]==beta[0]==0 and S==sorted(set(S)) and len(S)==K;costs=x['phase_costs'];assert len(costs)==83;minimum=min(costs);chosen=beta[m] if costs[beta[m]]==minimum else costs.index(minimum);B=beta[:];B[m]=chosen;Q=x['q_after'];assert B==x['beta_after'];M=h.matrix(rows,B,S,n);certificate=h.dual_certificate(M,Q,x['joint_cost']);assert x['joint_cost']==minimum<=h.cost(rows,q,beta,set(S),n)
    if h.cost(rows,q,B,set(S),n)==minimum:assert Q==q
    H=histogram(rows,Q,B,n);expected=sorted(sorted(range(n),key=lambda v:(-H[v],v not in S,v))[:K]);assert x['histogram']==H and x['S_after']==expected and x['support_cost']==h.cost(rows,Q,B,set(expected),n)<=minimum;alternatives=[]
    if all_maps is not None:
        assert all_maps['panel']==m and len(all_maps['q_maps'])==83 and all_maps['q_maps'][chosen]==Q
        for b,A in enumerate(all_maps['q_maps']):C=beta[:];C[m]=b;alternatives.append(h.dual_certificate(h.matrix(rows,C,S,n),A,costs[b]))
    return certificate,alternatives
def verify_fit(fit,inp):
    assert set(inp)=={'n','cap','prefixes','fit_seed','restarts','cycles','seconds'} and inp['n']==83 and inp['cap']==37 and inp['fit_seed']==153 and inp['restarts']==2 and inp['cycles']==4 and inp['seconds']==600 and sum(map(len,inp['prefixes']))==688
    assert fit['status']=='COMPLETE_FIXED_BUDGET' and fit['counts']=={'joint_blocks':2368,'assignments':196544,'phase_candidates':196544,'support_blocks':2368,'candidate_states':4736} and len(fit['profiles'])==74 and fit['seconds']<600;rows=inp['prefixes'];rng=random.Random(153);duals=[];alternative_duals=[]
    for ix,p in enumerate(fit['profiles']):
        K=ix//2+1;restart=ix%2;q=[0]+rng.sample(list(range(1,83)),82);beta=[0]+[rng.randrange(83) for _ in rows[1:]];S=sorted(rng.sample(range(83),K));assert p['K']==K and p['restart']==restart and p['initial']=={'errors':h.cost(rows,q,beta,set(S),83),'K':K,'q':q,'beta':beta,'S':S};h.state(p['winner'],rows,83);assert len(p['cycle_best_errors'])==4 and all(b<=a for a,b in zip([p['initial']['errors']]+p['cycle_best_errors'],p['cycle_best_errors'])) and p['cycle_best_errors'][-1]==p['winner']['errors'];assert [x['panel'] for x in p['last_cycle']]==list(range(1,9));prior=None
        for j,x in enumerate(p['last_cycle']):
            if prior:assert x['q_before']==prior['q_after'] and x['beta_before']==prior['beta_after'] and x['S_before']==prior['S_after']
            all_maps=fit['selected_last_cycle_all_q_maps'][j] if ix==fit['selected_profile_index'] else None;certificate,alts=block(x,rows,K,all_maps);duals.append(certificate);alternative_duals+=alts;prior=x
        assert p['winner']=={'errors':prior['support_cost'],'K':K,'q':prior['q_after'],'beta':prior['beta_after'],'S':prior['S_after']}
    selected=min((p['winner'] for p in fit['profiles']),key=h.order);assert fit['selected']==selected and fit['profiles'][fit['selected_profile_index']]['winner']==selected and len(alternative_duals)==664
    return duals,alternative_duals
def tiny(cases):
    assert len(cases)==32
    for c in cases:
        rows=c['rows'];S=c['S'];m=c['panel'];assert len(c['costs'])==len(c['maps'])==5
        for b,Q in enumerate(c['maps']):
            B=c['beta'][:];B[m]=b;minimum=min(h.cost(rows,[0]+list(p),B,set(S),5) for p in itertools.permutations(range(1,5)));assert c['costs'][b]==minimum==h.cost(rows,Q,B,set(S),5)
        minimum=min(c['costs']);chosen=c['beta'][m] if c['costs'][c['beta'][m]]==minimum else c['costs'].index(minimum);B=c['beta'][:];B[m]=chosen;assert c['beta_after']==B and c['q_after']==c['maps'][chosen];H=histogram(rows,c['q_after'],B,5);expected=sorted(sorted(range(5),key=lambda v:(-H[v],v not in S,v))[:len(S)]);assert c['S_after']==expected and c['histogram']==H
def sources(src):
    cells=0;coverage=[]
    for i,pair in enumerate(src['sources']):
        original=pair['original'];rng=random.Random(153001+i);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];beta=[rng.randrange(83) for _ in src['lengths']];off=beta[0];beta=[(v-off)%83 for v in beta];S=sorted(rng.sample(range(83),[26,37,26,37][i]));assert original['q']==q and original['beta']==beta and original['S']==S and original['seed']==153001+i;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[beta[m]:]+C[:beta[m]];raw=[];plain=[];last=None
            for _ in range(length):
                available=[p for p in S if wheel[p]!=last];p=rng.choice(available);last=wheel[p];plain.append(p);raw.append(last);wheel=wheel[1:]+wheel[:1]
            assert raw==original['raw'][m] and plain==original['codes'][m]
        renamed=pair['conjugate'];rename=list(range(83));random.Random(153100+i).shuffle(rename);Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q];assert renamed['rename']==rename and renamed['q']==Q and renamed['beta']==beta and renamed['S']==sorted((v-off)%83 for v in S) and renamed['codes']==[[(v-off)%83 for v in row] for row in original['codes']] and renamed['raw']==[[rename[c] for c in row] for row in original['raw']]
        for key in (original,renamed):
            assert key['key_sha256']==h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'] and sum(map(len,key['raw']))==1036;C=sorted(range(83),key=lambda c:key['q'][c]);pre=[]
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]));pre.append(row[:2*len(row)//3])
            assert h.cost(pre,key['q'],key['beta'],set(key['S']),83)==0;coverage.append(len({c for row in pre for c in row}))
    return cells,coverage
def main():
    src=json.loads((P/'sources.json').read_text());assert src['engine_sha256']==sha(P/'engine.py') and src['prepare_sha256']==sha(P/'prepare.py') and src['scalar_helper_sha256']==sha(P.parent/'progressive_assignment/engine.py') and src['protocol_sha256']==sha(P/'PROTOCOL.md') and src['corpus_sha256']==sha(ROOT/'data/corpus.json');actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()];tiny(src['preflight']);cells,coverage=sources(src);certificates={};summary=[];payloads=[]
    for kind in ('original','conjugate'):
        ip=P/('0_'+kind+'_input.json');fp=P/('0_'+kind+'_fit.json');inp=json.loads(ip.read_text());fit=json.loads(fp.read_text());truth=src['sources'][0][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and fit['input_sha256']==sha(ip) and fit['engine_sha256']==sha(P/'engine.py') and fit['worker_sha256']==sha(P/'worker.py');duals,alternatives=verify_fit(fit,inp);certificates[kind]={'selected_block_duals':duals,'winner_alternative_duals':alternatives};payloads.append((fit,inp));key=fit['selected'];decoded=h.codes(truth['raw'],key['q'],key['beta'],83);correct=0
        for row,expected in zip(decoded,truth['codes']):
            cut=2*len(row)//3;correct+=sum(a==b for a,b in zip(row[cut:],expected[cut:]))
        profile=fit['profiles'][fit['selected_profile_index']];fixed=all(x['q_before']==key['q'] and x['beta_before']==key['beta'] and x['S_before']==key['S'] and x['q_after']==key['q'] and x['beta_after']==key['beta'] and x['S_after']==key['S'] for x in profile['last_cycle']);assert fixed
        exact=key['q']==truth['q'] and key['beta']==truth['beta'] and key['S']==truth['S'];summary.append({'kind':kind,'prefix_errors':key['errors'],'selected_K':key['K'],'true_K':len(truth['S']),'q_coordinates_correct':sum(a==b for a,b in zip(key['q'],truth['q'])),'beta_coordinates_correct':sum(a==b for a,b in zip(key['beta'],truth['beta'])),'suffix_codes_correct':correct,'exact_key':exact,'gate':exact and correct==348,'selected_joint_block_fixed_point':fixed,'selected_cycle_errors':profile['cycle_best_errors'],'seconds':fit['seconds'],'selected_key_sha256':h.digest([key['q'],key['beta'],key['S']]),'fit_sha256':sha(fp),'input_sha256':sha(ip)})
    assert not all(x['gate'] for x in summary)
    for i in range(1,4):
        for kind in ('original','conjugate'):assert not (P/(str(i)+'_'+kind+'_fit.json')).exists()
    damages=0;fit,inp=payloads[0]
    for mode in range(3):
        bad=copy.deepcopy(fit);wrong=copy.deepcopy(inp)
        if mode==0:bad['profiles'][0]['winner']['q'][0],bad['profiles'][0]['winner']['q'][1]=bad['profiles'][0]['winner']['q'][1],bad['profiles'][0]['winner']['q'][0]
        elif mode==1:bad['profiles'][0]['last_cycle'][0]['joint_cost']+=1
        else:wrong['prefixes'][0].append(0)
        try:verify_fit(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;(P/'dual_certificates.json').write_text(json.dumps(certificates,indent=2)+'\n');out={'status':'FAILED_FIRST_FRESH_JOINT_RECOVERY_PAIR','summary':summary,'actual_fits':0,'remaining_fits_unrun':6,'saved_restart_profiles':148,'last_cycle_selected_block_duals':1184,'winning_restart_alternative_duals':1328,'dual_inequalities':2512*82*82,'total_native_assignments':393088,'total_joint_blocks':4736,'total_support_blocks':4736,'source_physical_cells':cells,'source_prefix_label_coverage':coverage,'tiny_joint_q_phase_oracles':3840,'damage_cases':damages,'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'checker_sha256':sha(Path(__file__)),'independent_scalar_checker_sha256':sha(P.parent/'progressive_assignment/check.py'),'dual_certificates_sha256':sha(P/'dual_certificates.json'),'scope':'Fresh synthetic joint-block recovery gate; all saved winners/selected final blocks and all alternative optima on each selected final cycle audited, not every native call or joint global optimum. No actual fit/cipher exclusion/meaning.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
