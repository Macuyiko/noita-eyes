import copy,hashlib,importlib.util,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_scalar',P.parent/'progressive_assignment/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def choices(S,n):return [(None,None,S)]+[(a,b,sorted([x for x in S if x!=a]+[b])) for a in S for b in range(n) if b not in S]

def tiny(cases):
    total=0;assert len(cases)==16
    for c in cases:
        rows=c['rows'];q=c['q'];B=c['beta'];S=c['S'];perms=[[0]+list(p) for p in itertools.permutations(range(1,5))]
        candidates=choices(S,5);assert len(c['exchange_costs'])==len(candidates)
        for (a,b,T),cost in zip(candidates,c['exchange_costs']):assert cost==min(h.cost(rows,Q,B,set(T),5) for Q in perms);total+=len(perms)
        index=c['exchange_costs'].index(min(c['exchange_costs']));a,b,T=candidates[index];best=c['exchange_best'];assert (best['remove'],best['add'],best['S'],best['cost'])==(a,b,T,min(c['exchange_costs'])) and h.cost(rows,best['q'],B,set(T),5)==best['cost']
        for b,Q in enumerate(c['phase_maps']):
            BB=B[:];BB[1]=b;minimum=min(h.cost(rows,A,BB,set(S),5) for A in perms);assert c['phase_costs'][b]==minimum==h.cost(rows,Q,BB,set(S),5);total+=len(perms)
        minimum=min(c['phase_costs']);b=B[1] if c['phase_costs'][B[1]]==minimum else c['phase_costs'].index(minimum);BB=B[:];BB[1]=b;assert BB==c['phase_beta'] and c['phase_q']==c['phase_maps'][b]
    return total

def sources(src):
    cells=0;coverage=[]
    for j,pair in enumerate(src['sources']):
        s=pair['original'];rng=random.Random(159001+j);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];B=[rng.randrange(83) for _ in src['lengths']];off=B[0];B=[(v-off)%83 for v in B];S=sorted(rng.sample(range(83),[26,37,26,37][j]));assert [s['q'],s['beta'],s['S']]==[q,B,S] and s['seed']==159001+j;C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[B[m]:]+C[:B[m]];row=[];codes=[];last=None
            for _ in range(length):
                p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);codes.append(p);wheel=wheel[1:]+wheel[:1]
            assert row==s['raw'][m] and codes==s['codes'][m]
        rename=list(range(83));random.Random(159100+j).shuffle(rename);conj=pair['conjugate'];Q=[0]*83
        for c in range(83):Q[rename[c]]=q[c]
        off=Q[0];Q=[(v-off)%83 for v in Q]
        assert conj['rename_seed']==159100+j and conj['rename']==rename and conj['q']==Q and conj['beta']==B and conj['S']==sorted((p-off)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in s['raw']] and conj['codes']==[[(p-off)%83 for p in row] for row in s['codes']]
        for key in (s,conj):
            assert key['key_sha256']==h.digest([key['q'],key['beta'],key['S']]) and [len(row) for row in key['raw']]==src['lengths'];C=sorted(range(83),key=lambda c:key['q'][c])
            for m,row in enumerate(key['raw']):
                wheel=C[key['beta'][m]:]+C[:key['beta'][m]]
                for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
                assert all(a!=b for a,b in zip(row,row[1:]))
            pre=[row[:2*len(row)//3] for row in key['raw']];assert h.cost(pre,key['q'],key['beta'],set(key['S']),83)==0;coverage.append(len({c for row in pre for c in row}))
    return cells,coverage

def verify_fit(f,inp,progress=False):
    assert set(inp)=={'n','cap','prefixes','fit_seed','restarts','cycles','seconds'} and (inp['n'],inp['cap'],inp['fit_seed'],inp['restarts'],inp['cycles'],inp['seconds'])==(83,37,159,2,4,600) and sum(map(len,inp['prefixes']))==688
    assert f['status']=='COMPLETE_FIXED_BUDGET' and f['counts']=={'assignments':523032,'phase_blocks':2368,'topK_blocks':2368,'exchange_blocks':296} and len(f['profiles'])==74 and f['seconds']<=600
    rows=inp['prefixes'];rng=random.Random(159);duals=[]
    for ix,p in enumerate(f['profiles']):
        K=ix//2+1;assert p['K']==K and p['restart']==ix%2;q=[0]+rng.sample(list(range(1,83)),82);B=[0]+[rng.randrange(83) for _ in rows[1:]];S=sorted(rng.sample(range(83),K));initial={'errors':h.cost(rows,q,B,set(S),83),'K':K,'q':q,'beta':B,'S':S};assert initial==p['initial'];prior=initial;candidates=[initial];h.state(p['winner'],rows,83);assert len(p['cycles'])==4
        for cycle in p['cycles']:
            assert [x['panel'] for x in cycle['phases']]==list(range(1,9))
            for x in cycle['phases']:
                assert x['before']==prior;m=x['panel'];before=prior;J=x['joint'];h.state(J,rows,83);costs=x['phase_costs'];assert len(costs)==83;minimum=min(costs);b=before['beta'][m] if costs[before['beta'][m]]==minimum else costs.index(minimum);BB=before['beta'][:];BB[m]=b;assert J['beta']==BB and J['S']==before['S'] and J['K']==K and J['errors']==minimum<=before['errors']
                duals.append(h.dual_certificate(h.matrix(rows,BB,J['S'],83),J['q'],minimum))
                if h.cost(rows,before['q'],BB,set(J['S']),83)==minimum:assert J['q']==before['q']
                H=[0]*83
                for row in h.codes(rows,J['q'],BB,83):
                    for v in row:H[v]+=1
                T=sorted(sorted(range(83),key=lambda v:(-H[v],v not in J['S'],v))[:K]);A=x['after'];assert x['histogram']==H and A=={'errors':h.cost(rows,J['q'],BB,set(T),83),'K':K,'q':J['q'],'beta':BB,'S':T} and A['errors']<=minimum;candidates.extend([J,A]);prior=A
            x=cycle['exchange'];assert x['before']==prior;cs=choices(prior['S'],83);costs=x['costs'];assert len(costs)==len(cs);chosen=costs.index(min(costs));a,b,T=cs[chosen];best=x['best'];A=x['after'];h.state(A,rows,83)
            assert best=={'remove':a,'add':b,'S':T,'q':A['q'],'cost':A['errors']} and A['S']==T and A['K']==K and A['beta']==prior['beta'] and A['errors']==min(costs)<=prior['errors']
            duals.append(h.dual_certificate(h.matrix(rows,A['beta'],T,83),A['q'],A['errors']))
            if h.cost(rows,prior['q'],prior['beta'],set(T),83)==A['errors']:assert A['q']==prior['q']
            prior=A;candidates.append(A)
        assert p['winner']==min(candidates,key=h.order)
        if progress and ix%10==0:print(json.dumps({'audit_profile':ix,'selected_duals':len(duals)}),flush=True)
    assert f['selected']==min((p['winner'] for p in f['profiles']),key=h.order) and len(duals)==2664
    return duals

def main():
    src=json.loads((P/'sources.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','engine_sha256':P/'engine.py','source_helper_sha256':P.parent/'progressive_joint_recovery/prepare.py','joint_helper_sha256':P.parent/'progressive_joint_recovery/engine.py','assignment_helper_sha256':P.parent/'progressive_assignment/engine.py','corpus_sha256':ROOT/'data/corpus.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()];oracles=tiny(src['preflight']);cells,coverage=sources(src);summaries=[];certificates={};payloads=[]
    for kind in ('original','conjugate'):
        ip=P/('0_'+kind+'_input.json');fp=P/('0_'+kind+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());truth=src['sources'][0][kind];assert inp['prefixes']==[row[:2*len(row)//3] for row in truth['raw']] and f['input_sha256']==sha(ip) and f['engine_sha256']==sha(P/'engine.py') and f['worker_sha256']==sha(P/'worker.py');certificates[kind]=verify_fit(f,inp,True);payloads.append((f,inp));key=f['selected'];decoded=h.codes(truth['raw'],key['q'],key['beta'],83);prefix=suffix=0
        for row,want in zip(decoded,truth['codes']):
            cut=2*len(row)//3;prefix+=sum(a==b for a,b in zip(row[:cut],want[:cut]));suffix+=sum(a==b for a,b in zip(row[cut:],want[cut:]))
        exact=all(key[k]==truth[k] for k in ('q','beta','S'));summaries.append({'kind':kind,'prefix_errors':key['errors'],'selected_K':key['K'],'true_K':len(truth['S']),'prefix_codes_correct':prefix,'suffix_codes_correct':suffix,'q_coordinates_correct':sum(a==b for a,b in zip(key['q'],truth['q'])),'beta_coordinates_correct':sum(a==b for a,b in zip(key['beta'],truth['beta'])),'exact_key':exact,'gate':exact and suffix==348,'seconds':f['seconds'],'selected_key_sha256':h.digest([key['q'],key['beta'],key['S']]),'input_sha256':sha(ip),'fit_sha256':sha(fp)})
    # This receipt covers the first-pair failure branch; a pass requires continuation.
    assert not all(s['gate'] for s in summaries)
    for j in range(1,4):
        for kind in ('original','conjugate'):assert not (P/(str(j)+'_'+kind+'_fit.json')).exists()
    damages=0;f,inp=payloads[0]
    for mode in range(3):
        bad=copy.deepcopy(f);wrong=copy.deepcopy(inp)
        if mode==0:bad['profiles'][0]['initial']['q'][0],bad['profiles'][0]['initial']['q'][1]=bad['profiles'][0]['initial']['q'][1],bad['profiles'][0]['initial']['q'][0]
        elif mode==1:bad['profiles'][0]['initial']['errors']+=1
        else:wrong['prefixes'][0].append(0)
        try:verify_fit(bad,wrong)
        except AssertionError:damages+=1
    assert damages==3;(P/'dual_certificates.json').write_text(json.dumps(certificates,indent=2)+'\n')
    out={'status':'FAILED_FIRST_FRESH_SUPPORT_RECOVERY_PAIR','summaries':summaries,'source_physical_cells':cells,'prefix_label_coverage':coverage,'tiny_assignment_oracles':oracles,'selected_assignment_duals':5328,'dual_inequalities':5328*82*82,'native_assignment_calls':1046064,'damage_cases':damages,'actual_fits':0,'remaining_fits_unrun':6,'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'checker_sha256':sha(Path(__file__)),'independent_scalar_helper_sha256':sha(P.parent/'progressive_assignment/check.py'),'dual_certificates_sha256':sha(P/'dual_certificates.json'),'scope':'All saved chosen phase/support assignments dual-certified; every intermediate selected state, histogram and selection checked. Unchosen large-instance candidate optima not independently certified. Finite solver recovery failure, not cipher exclusion/global optimum/meaning.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
