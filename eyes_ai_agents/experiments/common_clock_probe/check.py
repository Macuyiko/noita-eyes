import copy,hashlib,importlib.util,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_canonical',P.parent/'progressive_canonical_selection/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);s=h.h.h

def controls(src,actual):
    mask=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices'];old=json.loads((ROOT/'results/joint_reserve_language.json').read_text())['raw_control_metadata'];windows=json.loads((ROOT/'data/relations.json').read_text())['windows'];changes=[]
    assert len(src['controls'])==16
    for j,c in enumerate(src['controls']):
        assert c['index']==j;seed=int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);raw={};perms={};changed=0;forward={};reverse={};global_ok=True
        for name,row in actual.items():
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);frozen={row[t] for t in mask[name]};classes=defaultdict(list)
            for value in range(83):
                if value not in frozen:classes[(A[value],B[value])].append(value)
            mapping=list(range(83))
            for key in sorted(classes):
                values=classes[key];images=rng.sample(values,len(values))
                for i,v in enumerate(values):mapping[v]=images[i]
            perms[name]=mapping;out=[mapping[v] for v in row];raw[name]=out;assert Counter(out[:cut])==A and Counter(out[cut:])==B and all(a!=b for a,b in zip(out,out[1:])) and all(row[t]==out[t] for t in mask[name]);changed+=sum(a!=b for a,b in zip(row,out))
            for a,b in zip(row,out):
                if (a in forward and forward[a]!=b) or (b in reverse and reverse[b]!=a):global_ok=False
                forward[a]=b;reverse[b]=a
        assert not global_ok and changed==old[j]['changed_cells'] and raw==c['raw'] and perms==c['permutations'] and s.digest(raw)==c['raw_sha256']==old[j]['raw_sha256'] and s.digest(perms)==old[j]['permutations_sha256']
        for a,t,b,u,L in windows:assert raw[a][t:t+L]==actual[a][t:t+L] and raw[b][u:u+L]==actual[b][u:u+L]
        changes.append(changed)
    return changes

def inputs(src):
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','native_helper_sha256':P.parent/'progressive_fourier_oracle/engine.py','selection_helper_sha256':P.parent/'progressive_canonical_selection/engine.py','corpus_sha256':ROOT/'data/corpus.json','mask_sha256':ROOT/'results/conditional_gap.json','n44_report_sha256':ROOT/'results/joint_reserve_language.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()] and sum(src['lengths'])==1036;changes=controls(src,actual)
    original=src['calibration']['original'];rng=random.Random(165001);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];S=sorted(rng.sample(range(83),26));assert original['q']==q and original['S']==S and original['beta']==[0]*9;C=sorted(range(83),key=lambda c:q[c])
    for m,length in enumerate(src['lengths']):
        wheel=C[:];row=[];plain=[];last=None
        for _ in range(length):p=rng.choice([v for v in S if wheel[v]!=last]);last=wheel[p];row.append(last);plain.append(p);wheel=wheel[1:]+wheel[:1]
        assert row==original['raw'][m] and plain==original['codes'][m]
    rename=list(range(83));random.Random(165100).shuffle(rename);conj=src['calibration']['conjugate'];Q=[0]*83
    for c in range(83):Q[rename[c]]=q[c]
    offset=Q[0];Q=[(v-offset)%83 for v in Q];assert src['calibration']['rename']==rename and conj['q']==Q and conj['beta']==[0]*9 and conj['S']==sorted((p-offset)%83 for p in S) and conj['raw']==[[rename[c] for c in row] for row in original['raw']] and conj['codes']==[[(p-offset)%83 for p in row] for row in original['codes']]
    cells=0
    for key in (original,conj):
        assert key['key_sha256']==s.digest([key['q'],[0]*9,key['S']]);C=sorted(range(83),key=lambda c:key['q'][c])
        for m,row in enumerate(key['raw']):
            wheel=C[:]
            for t,c in enumerate(row):assert wheel[key['codes'][m][t]]==c;wheel=wheel[1:]+wheel[:1];cells+=1
    return actual,changes,cells

def dataset(name,rows,src):
    ip=P/(name+'_input.json');fp=P/(name+'_fit.json');inp=json.loads(ip.read_text());f=json.loads(fp.read_text());assert inp['prefixes']==[row[:2*len(row)//3] for row in rows] and inp['beta']==[0]*9 and f['input_sha256']==sha(ip) and f['worker_sha256']==sha(P/'worker.py') and f['native_helper_sha256']==src['native_helper_sha256'] and f['selection_helper_sha256']==src['selection_helper_sha256'];duals=h.h.verify(f,inp,True);h.canonical(f,inp)
    best=min((v['selected'] for v in f['canonical_selection'].values()),key=s.order);histo=[0]*83;supported=0;failures=[];npre=nsuf=0
    for panel,row in zip(src['names'],rows):
        cut=2*len(row)//3
        for t,c in enumerate(row):
            p=(best['q'][c]-t)%83;histo[p]+=1
            if t<cut:npre+=1;continue
            nsuf+=1;supported+=p in best['S']
            if p not in best['S']:failures.append({'panel':panel,'full_position':t,'raw':c,'decoded_code':p})
    assert (npre,nsuf)==(688,348);summary={'dataset':name,'prefix_errors':best['errors'],'effective_K':best['K'],'suffix_supported':supported,'suffix_total':348,'first_unsupported_suffix':failures[0] if failures else None,'selected_key_sha256':s.digest([best['q'],best['beta'],best['S']]),'input_sha256':sha(ip),'fit_sha256':sha(fp),'seconds':f['seconds'],'full1036_histogram':histo,'model':'Common phase0 is hypothesis, not a supplied established target key.'}
    return f,inp,duals,best,summary

def main():
    stage=sys.argv[1];src=json.loads((P/'inputs.json').read_text());actual,changes,cells=inputs(src);fixturepath=P.parent/'progressive_canonical_selection/sources.json';fixture=json.loads(fixturepath.read_text())['preflight'];plantcells,canonicalcases=h.preflight(fixture);summaries=[];certificates={};gates=[];payload=[]
    if stage=='calibration':
        for kind in ('original','conjugate'):assert (P/('cal_'+kind+'_fit.json')).exists()
        for kind in ('original','conjugate'):
            truth=src['calibration'][kind];f,inp,duals,key,summary=dataset('cal_'+kind,truth['raw'],src);certificates[kind]=duals;payload.append((f,inp));decoded=s.codes(truth['raw'],key['q'],[0]*9,83);correct=0
            for row,want in zip(decoded,truth['codes']):cut=2*len(row)//3;correct+=sum(a==b for a,b in zip(row[cut:],want[cut:]))
            summary.update({'exact_q':key['q']==truth['q'],'exact_S':key['S']==truth['S'],'suffix_codes_correct':correct});gate=summary['exact_q'] and summary['exact_S'] and correct==348;summary['gate']=gate;gates.append(gate);summaries.append(summary)
        status='PASS_LIMITED_COMMON_CLOCK_CALIBRATION' if all(gates) else 'FAILED_LIMITED_COMMON_CLOCK_CALIBRATION'
    else:
        cal=json.loads((P/'calibration_audit.json').read_text());assert cal['checker_sha256']==sha(Path(__file__)) and cal['inputs_sha256']==sha(P/'inputs.json')
        if stage=='target':rows=list(actual.values());name='target'
        else:
            assert stage.startswith('control_');j=int(stage.split('_')[1]);ta=json.loads((P/'target_audit.json').read_text());assert ta['summaries'][0]['prefix_errors']==0;rows=list(src['controls'][j]['raw'].values());name=stage
        f,inp,duals,key,summary=dataset(name,rows,src);certificates[name]=duals;summaries.append(summary);payload.append((f,inp));status='EXPLORATORY_ZERO_PREFIX_KEY' if key['errors']==0 else 'INCONCLUSIVE_NO_ZERO_PREFIX_KEY_FOUND'
    damages=0
    if stage=='target':
        f,inp=payload[0]
        for mode in range(3):
            bad=copy.deepcopy(f);wrong=copy.deepcopy(inp);changed=copy.deepcopy(src)
            if mode==0:bad['canonical_selection']['Fourier']['selected']['q'][0],bad['canonical_selection']['Fourier']['selected']['q'][1]=bad['canonical_selection']['Fourier']['selected']['q'][1],bad['canonical_selection']['Fourier']['selected']['q'][0]
            elif mode==1:wrong['prefixes'][0].append(0)
            else:changed['controls'][0]['permutations'][src['names'][0]][0],changed['controls'][0]['permutations'][src['names'][0]][1]=changed['controls'][0]['permutations'][src['names'][0]][1],changed['controls'][0]['permutations'][src['names'][0]][0]
            try:
                if mode==2:controls(changed,actual)
                else:assert sum(map(len,wrong['prefixes']))==688;h.canonical(bad,wrong)
            except AssertionError:damages+=1
        assert damages==3
        if summaries[0]['prefix_errors']:
            for j in range(16):assert not (P/('control_'+str(j)+'_fit.json')).exists()
    dp=P/(stage+'_dual_certificates.json');dp.write_text(json.dumps(certificates,indent=2)+'\n');out={'status':status,'stage':stage,'summaries':summaries,'calibration_gate':all(gates) if gates else None,'control_changed_counts':changes,'control_all12_registered_windows_fixed':True,'full_actual_symbols':1036,'fresh_calibration_physical_cells':cells,'reused_native_tiny_cases':32,'reused_canonical_cases':canonicalcases,'reused_plant_cells':plantcells,'damage_cases':damages,'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(Path(__file__)),'worker_sha256':sha(P/'worker.py'),'independent_native_helper_sha256':sha(P.parent/'progressive_canonical_selection/check.py'),'reused_fixture_sha256':sha(fixturepath),'dual_certificates_sha256':sha(dp),'last_assignment_duals':3034*len(payload),'dual_inequalities':3034*len(payload)*82*82,'scope':'Exploratory common-clock hypothesis, limitedK26 calibration not validation of allS<=37. Fit failure inconclusive, no family exclusion or historical key/meaning. Suffix membership is retrospective frozen-key check; controls prepared, no ranks unless all run.'};(P/(stage+'_audit.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
