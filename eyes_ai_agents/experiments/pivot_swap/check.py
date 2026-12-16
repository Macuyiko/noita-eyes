"""Independent physical-deck and scalar-LM audit; no producer/codec/engine imports."""
import copy,hashlib,importlib.util,itertools,json,math,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('scalar',P.parent/'homophonic_language/check.py');scalar=importlib.util.module_from_spec(spec);spec.loader.exec_module(scalar)
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-7),(a,b)
def emit_slots(C,p,rs):
    D=tuple(C);raw=[D[p]]
    for r in rs:
        if r==p:raise ValueError('PIVOT')
        value=D[r];D=tuple(D[p] if j==r else D[r] if j==p else D[j] for j in range(len(C)));raw.append(value)
    return raw
def literal(full,C=None):
    C=list(range(83)) if C is None else list(C);D=C[:];p=C.index(full[0]);codes=[];positions=[]
    for c in full[1:]:
        r=D.index(c)
        if r==p:raise ValueError('PIVOT_OUTPUT')
        codes.append(C[r]);positions.append(r);nextD=D[:];nextD[p]=D[r];nextD[r]=D[p];D=nextD
    return codes,positions
def strings(F,rows,model):return [''.join(model.alphabet[F[c]] for c in row) for row in rows]
def keyvalid(F):return len(F)==83 and all(isinstance(v,int) and 0<=v<26 for v in F)
def mechanics(s):
    receipt=json.loads((P/'mechanics_receipt.json').read_text());assert receipt['inputs_sha256']==sha(P/'inputs.json') and receipt['codec_sha256']==sha(P/'codec.py') and receipt['producer_sha256']==sha(P/'mechanics_receipt.py');roll=hashlib.sha256();words=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for p in range(n):
                for rs in itertools.product([r for r in range(n) if r!=p],repeat=4):
                    raw=emit_slots(C,p,rs);codes=[C[r] for r in rs];back=emit_slots(range(n),C[p],codes);assert back==raw and literal(raw,C)==(codes,list(rs)) and all(a!=b for a,b in zip(raw,raw[1:]));roll.update((json.dumps([n,list(C),p,list(rs),raw,codes,back],separators=(',',':'))+'\n').encode());words+=1
    assert words==receipt['words']==s['mechanics']['tiny_words']==161668 and 4*words==receipt['body_cells']==s['mechanics']['tiny_body_cells']==646672 and roll.hexdigest()==receipt['rolling_sha256'];assert s['mechanics']['forbidden_cases']==2
    try:literal([0,0],range(3));assert False
    except ValueError:pass
    try:emit_slots(range(3),1,[1]);assert False
    except ValueError:pass
    cells=0
    for j,k in enumerate(s['mechanics']['known']):
        rng=random.Random(173300+j);C=rng.sample(list(range(83)),83);globalmap=rng.sample(list(range(83)),83);assert k['seed']==173300+j and k['C']==C and k['global_map']==globalmap
        for m,n in enumerate(s['lengths']):
            h=rng.randrange(83);p=C.index(h);rs=[rng.choice([r for r in range(83) if r!=p]) for _ in range(n-1)];raw=emit_slots(C,p,rs);codes=[C[r] for r in rs];assert k['rows'][m]==raw and k['physical_selectors'][m]==rs and literal(raw,C)==(codes,rs);others=[v for v in range(83) if v!=h];images=rng.sample(others,len(others));perm=list(range(83))
            for a,b in zip(others,images):perm[a]=b
            assert k['per_panel_maps'][m]==perm and literal([globalmap[v] for v in raw])[0]==[globalmap[v] for v in codes] and literal([perm[v] for v in raw])[0]==[perm[v] for v in codes];cells+=3*(n-1)
    return words,cells
def arrays(case,full):
    assert sha(P/case['input_npz'])==case['input_sha256'];C=random.Random(173777).sample(list(range(83)),83);codes=[literal(row,C)[0] for row in full];rows=[]
    for raw,row in zip(full,codes):
        cut=2*len(raw)//3;before=literal(raw[:cut],C)[0];assert before==row[:cut-1];rows.append(before)
    ns=list(map(len,rows));z=np.load(P/case['input_npz']);assert set(z.files)=={'carriers','starts','lengths','grams','counts'} and z['carriers'].tolist()==[v for row in rows for v in row] and z['starts'].tolist()==[sum(ns[:m]) for m in range(9)] and z['lengths'].tolist()==ns and z['grams'].tolist()==[row[t:t+4] for row in rows for t in range(len(row)-3)] and z['counts'].tolist()==[sum(row.count(v) for row in rows) for v in range(83)] and sum(ns)==679;return codes,rows
def inputs(s,model):
    for name,h in s['bindings'].items():assert sha(ROOT/name)==h
    assert s['coordinates']=='full[1:floor(2*n/3)); carrier body b=fullpos-1; state continuous at suffix' and (s['restarts'],s['proposals'],s['seconds'])==(8,250000,600);actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(actual.values());lengths=list(map(len,full));assert s['names']==list(actual) and s['lengths']==lengths and sum(lengths)==1036 and s['actual_full_sha256']==digest(full);codes=[literal(row)[0] for row in full];assert codes==s['actual_carriers']
    z=np.load(P/'model.npz');assert sha(P/'model.npz')==s['model']['npz_sha256'] and s['model']['normalized_sha256']==model.normalized_sha256 and s['model']['alphabet']==model.alphabet and z['mono'].shape==(26,680) and hashlib.sha256(z['quad'].astype('<f8').tobytes()+z['p1'].astype('<f8').tobytes()).hexdigest()==s['model']['model_sha256']
    for c,ch in enumerate(model.alphabet):
        close(z['p1'][c],model.p1[ch]);close(z['mono'][c,0],0)
        for n in range(1,680):close(z['mono'][c,n],-n*math.log(n/(679*model.p1[ch])))
    physical=0;reserved=model.text[8*len(model.text)//10:]
    for j,p in enumerate(s['sources']):
        plain=[model.alphabet.index(ch) for ch in reserved[(42000,43500)[j]:(42000,43500)[j]+1027]];assert len(plain)==1027;freq=Counter(plain);groups=[2]*26
        for _ in range(31):c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(173001+j);labels=list(range(83));rng.shuffle(labels);pools=[];F=[-1]*83;at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        C=rng.sample(list(range(83)),83);H=[F[c] for c in C];assert p['seed']==173001+j and p['offset']==(42000,43500)[j] and p['groups']==groups and p['pools']==pools and p['F']==F and p['C']==C and p['H']==H;at=0;texts=[]
        for m,n in enumerate(lengths):
            seq=plain[at:at+n-1];at+=n-1;h=rng.randrange(83);pivot=C.index(h);xs=[rng.choice([x for x in pools[c] if x!=h]) for c in seq];rs=[C.index(x) for x in xs];raw=emit_slots(C,pivot,rs);assert p['plain_body'][m]==seq and p['raw'][m]==raw and p['carriers'][m]==xs and p['physical_selectors'][m]==rs and literal(raw,C)==(xs,rs) and all(H[r]==c for r,c in zip(rs,seq)) and all(a!=b for a,b in zip(raw,raw[1:]));texts.append(seq);physical+=n-1
        rename=list(range(83));random.Random(173101+j).shuffle(rename);conjF=[-1]*83
        for v in range(83):conjF[rename[v]]=F[v]
        assert p['rename']==rename and p['conjugate_F']==conjF and p['conjugate_raw']==[[rename[v] for v in row] for row in p['raw']] and p['normalized_key_sha256']==digest(F) and p['physical_key_sha256']==digest([C,H]) and p['plain_body_sha256']==digest(texts)
    masks=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices'];assert sha(ROOT/'results/conditional_gap.json')=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';seen={digest(full)};assert len(s['controls'])==16
    for j,ctrl in enumerate(s['controls']):
        seed=int.from_bytes(hashlib.sha256(f'N173|joint|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);rows=[];perms={};common={};conflict=False
        for (name,row),stream in zip(actual.items(),codes):
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);U=Counter(stream[:cut-1]);V=Counter(stream[cut-1:]);fixed={row[0]}|{row[t] for t in masks[name]}|{stream[t-1] for t in masks[name] if t>0};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(A[v],B[v],U[v],V[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,b in zip(members,rng.sample(members,len(members))):perm[a]=b
            out=[perm[v] for v in row];new=literal(out)[0];assert sorted(perm)==list(range(83)) and out[0]==row[0] and Counter(out[:cut])==A and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B and Counter(new[:cut-1])==U and Counter(new[cut-1:])==V and new==[perm[v] for v in stream] and all(out[t]==row[t] for t in masks[name]) and all(new[t-1]==stream[t-1] for t in masks[name] if t>0) and all(a!=b for a,b in zip(out,out[1:]))
            for a,b in zip(row,out):
                if a in common and common[a]!=b:conflict=True
                common[a]=b
            rows.append(out);perms[name]=perm
        changed=sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out));h=digest(rows);glob=not conflict and len(set(common.values()))==len(common);reason='IDENTITY' if changed==0 else ('DUPLICATE' if h in seen else ('GLOBAL_EQUIVALENCE' if glob else None));seen.add(h);assert ctrl=={'name':'joint'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':changed,'raw_sha256':h,'admitted':reason is None,'skip_reason':reason}
    expectednames=[f'plant{j}_{kind}' for j in range(2) for kind in ('original','conjugate')]+['target']+[c['name'] for c in s['controls'] if c['admitted']];assert [c['name'] for c in s['cases']]==expectednames
    for case in s['cases']:
        name=case['name']
        if name.startswith('plant'):p=s['sources'][int(name[5])];raw=p['conjugate_raw'] if name.endswith('conjugate') else p['raw']
        elif name=='target':raw=full
        else:raw=next(c['rows'] for c in s['controls'] if c['name']==name)
        arrays(case,raw)
    sanity=model.text[7*len(model.text)//10:7*len(model.text)//10+1027];parts=[];at=0
    for n in lengths:parts.append(sanity[at:at+n-1]);at+=n-1
    value=model.score(parts)['total'];constants=[model.score([ch*(n-1) for n in lengths])['total'] for ch in model.alphabet];close(value,s['model']['sanity_true']);close(max(constants),s['model']['sanity_best_constant']);rng=np.random.RandomState(173860);randomtext=[''.join(model.alphabet[v] for v in rng.choice(26,n-1,p=z['p1'])) for n in lengths];assert value>max(constants+[model.score(randomtext)['total']])
    return physical
def initial(model,r):return random.Random(173700+r).choices(range(26),weights=[model.p1[ch] for ch in model.alphabet],k=83)
def trace(s,model):
    assert sha(P/'trace.npz')==s['trace_sha256'];z=np.load(P/'trace.npz');full=s['sources'][0]['raw'];rows=[literal(raw[:2*len(raw)//3])[0] for raw in full];key=initial(model,0);assert z['initial'].tolist()==key;current=model.score(strings(key,rows,model))['total'];best=current;bestkey=key[:];rng=np.random.RandomState(173850);attempts=[0]*3;outcomes=[0]*3
    for step in range(256):
        u=rng.random_sample();kind=0 if u<.6 else (1 if u<.8 else 2);attempts[kind]+=1;trial=key[:]
        if kind<2:
            a=int(rng.randint(83));old=key[a]
            if kind==0:new=int(rng.randint(26));trial[a]=new
            else:b=(a+1+int(rng.randint(82)))%83;new=key[b];trial[a]=new;trial[b]=old
            noop=old==new
        else:old=int(rng.randint(26));new=(old+1+int(rng.randint(25)))%26;trial=[new if c==old else old if c==new else c for c in key];noop=trial==key
        assert trial==z['trials'][step].tolist() and kind==z['flags'][step,0];temp=15*math.exp(math.log(.5/15)*step/255);close(temp,z['values'][step,0]);u=float(z['values'][step,2])
        if noop:outcome=0;assert math.isnan(z['values'][step,1])
        else:
            value=model.score(strings(trial,rows,model))['total'];close(value,z['values'][step,1]);close(value-current,z['values'][step,3]);delta=float(z['values'][step,3])
            if delta<0:close(u,rng.random_sample())
            else:assert u==-1
            outcome=2 if delta>=0 or u<math.exp(delta/temp) else 1
            if outcome==2:
                key=trial;current=value
                if current>best+1e-9:best=current;bestkey=key[:]
        assert outcome==z['flags'][step,1];outcomes[outcome]+=1;assert key==z['states'][step].tolist()
    assert attempts==z['attempts'].tolist() and outcomes==z['outcomes'].tolist() and key==z['final_key'].tolist() and bestkey==z['best_key'].tolist();close(best,z['best_score']);close(current,z['final_score']);return attempts,outcomes
def fit_validate(fit,case,rows,model):
    assert fit['name']==case['name'] and fit['status'] in ('COMPLETE','UNKNOWN')
    if fit['status']=='COMPLETE':assert len(fit['records'])==8
    else:assert len(fit['records'])<8 and fit['seconds']>=600
    path=P/(case['name']+'_job.json');job=json.loads(path.read_text());assert fit['job_sha256']==sha(path) and fit['worker_sha256']==sha(P/'worker.py') and fit['engine_sha256']==sha(P/'engine.py') and fit['input_sha256']==case['input_sha256'] and job['input_sha256']==case['input_sha256'] and job['model_sha256']==sha(P/'model.npz') and job['bindings']=={name:sha(P/name) for name in ('engine.py','worker.py')}
    for r,rec in enumerate(fit['records']):
        assert rec['restart']==r and rec['seed']==173900+r and rec['initial']==initial(model,r) and sum(rec['attempts'])==sum(rec['outcomes'])==250000 and len(rec['attempts'])==len(rec['outcomes'])==3 and all(v>=0 for v in rec['attempts']+rec['outcomes']) and all(keyvalid(rec[name]) for name in ('initial','best_key','final_key'));start=model.score(strings(rec['initial'],rows,model))['total'];close(rec['best_score'],model.score(strings(rec['best_key'],rows,model))['total']);close(rec['final_score'],model.score(strings(rec['final_key'],rows,model))['total']);assert rec['best_score']+1e-7>=max(start,rec['final_score'])
    selected=max(range(len(fit['records'])),key=lambda r:(fit['records'][r]['best_score'],-r)) if fit['records'] else None;assert fit['selected_restart']==selected and fit['mapping']==(fit['records'][selected]['best_key'] if selected is not None else None);return fit['mapping']
def main():
    s=json.loads((P/'inputs.json').read_text());model=scalar.ScalarModel('en_letters');physical=inputs(s,model);words,knowncells=mechanics(s);attempts,outcomes=trace(s,model);code={name:sha(P/name) for name in ('check.py','codec.py','engine.py','worker.py','run.py','mechanics_receipt.py')}
    if '--preflight' in sys.argv:
        out={'status':'PASS_PIVOT_PREFLIGHT','inputs_sha256':sha(P/'inputs.json'),'mechanics_receipt_sha256':sha(P/'mechanics_receipt.json'),'code':code,'tiny_words':words,'tiny_body_cells':4*words,'known_mechanics_body_cells':knowncells,'source_body_cells':physical,'trace_attempts':attempts,'trace_outcomes':outcomes};(P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert report['inputs_sha256']==pre['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight_audit.json') and pre['code']==code and pre['mechanics_receipt_sha256']==sha(P/'mechanics_receipt.json');datasets={'target':list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values()),**{c['name']:c['rows'] for c in s['controls']}};byname={c['name']:c for c in s['cases']};summary=[];first=None;states=0;proposals=0
    for rec in report['records']:
        name=rec['name'];case=byname[name];truth=None;p=None
        if name.startswith('plant'):idx=int(name[5]);p=s['sources'][idx];full=p['conjugate_raw'] if name.endswith('conjugate') else p['raw'];truth=p['conjugate_F'] if name.endswith('conjugate') else p['F']
        else:full=datasets[name]
        codes,rows=arrays(case,full);path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];fit=json.loads(path.read_text());assert fit['runtime']==s['runtime'];F=fit_validate(fit,case,rows,model);states+=3*len(fit['records']);proposals+=250000*len(fit['records']);ev=rec['evaluation']
        if fit['status']=='UNKNOWN':assert ev=={'status':'UNKNOWN','passed':False};summary.append({'name':name,'status':'UNKNOWN','passed':False});continue
        train=model.score(strings(F,rows,model));suffix=model.score(strings(F,[row[2*len(raw)//3-1:] for raw,row in zip(full,codes)],model));scalar.same_scores(ev['training_score'],train);scalar.same_scores(ev['suffix_score'],suffix);assert ev['frozen_body_text']==dict(zip(s['names'],strings(F,codes,model))) and ev['headers']==[row[0] for row in full] and ev['decoder_key_sha256']==digest(F) and ev['full_carriers_sha256']==digest(codes) and ev['prefix_carrier_coverage']==len({v for row in rows for v in row}) and ev['full_carrier_coverage']==len({v for row in codes for v in row});item={'name':name,'status':'COMPLETE','training_score':train['total'],'suffix_score':suffix['total'],'decoder_key_sha256':digest(F),'prefix_carrier_coverage':ev['prefix_carrier_coverage'],'full_carrier_coverage':ev['full_carrier_coverage'],'fit_sha256':sha(path)}
        if truth is not None:
            a=sum(F[v]==p['plain_body'][m][t] for m,(raw,row) in enumerate(zip(full,codes)) for t,v in enumerate(row) if t<2*len(raw)//3-1);b=sum(F[v]==p['plain_body'][m][t] for m,(raw,row) in enumerate(zip(full,codes)) for t,v in enumerate(row) if t>=2*len(raw)//3-1);assert (a,b)==(ev['train_correct'],ev['suffix_correct']);passed=a/679>=.9 and b/348>=.9;assert ev['passed']==passed;oracle=model.score([''.join(model.alphabet[c] for c in text[:2*len(raw)//3-1]) for raw,text in zip(full,p['plain_body'])]);scalar.same_scores(ev['oracle_training_score'],oracle);item.update(train_correct=a,suffix_correct=b,map_entries_matching=sum(x==y for x,y in zip(F,truth)),true_minus_selected_training_score=oracle['total']-train['total'],passed=passed)
        summary.append(item);print(json.dumps(item),flush=True)
        if first is None:first=(fit,case,rows)
    cal=[rec for rec in report['records'] if rec['name'].startswith('plant')];assert len(cal) in (2,4) and (len(cal)==4)==all(c['evaluation']['passed'] for c in cal[:2]);gate=len(cal)==4 and all(c['evaluation']['passed'] for c in cal);assert report['gate_passed']==gate;admitted=[c for c in s['controls'] if c['admitted']];assert report['admitted_control_count']==len(admitted) and report['unadmitted_controls']==[{'name':c['name'],'reason':c['skip_reason']} for c in s['controls'] if not c['admitted']]
    if gate:assert not report['unrun'] and report['actual_control_fits']==1+len(admitted) and [r['name'] for r in report['records'][4:]]==['target']+[c['name'] for c in admitted]
    else:assert report['actual_control_fits']==0 and len(report['records'])==len(cal) and report['unrun']==(['plant1_original','plant1_conjugate'] if len(cal)==2 else [])+['target']+[c['name'] for c in admitted]
    assert first is not None;fit,case,rows=first;damages=0
    for mode in range(3):
        bad=copy.deepcopy(fit)
        if mode==0:bad['records'][0]['best_key'][0]=26
        elif mode==1:bad['records'][0]['best_score']+=1
        else:bad['selected_restart']=(bad['selected_restart']+1)%len(bad['records'])
        try:fit_validate(bad,case,rows,model)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_PIVOT_SWAP_AUDIT','summary':summary,'gate_passed':gate,'actual_control_fits':report['actual_control_fits'],'admitted_controls':len(admitted),'saved_key_states_checked':states,'proposals_reported':proposals,'tiny_words':words,'tiny_body_cells':4*words,'known_mechanics_body_cells':knowncells,'source_body_cells':physical,'trace_attempts':attempts,'trace_outcomes':outcomes,'damage_cases':damages,'actual_full_symbols_loaded':1036,'body_prefix_cells':679,'suffix_cells':348,'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Stated variable-pivot absolute-slot model only. Initial order gauge not recovered. All recorded tiny codec outputs and saved fits/trace checked, not all compiled proposals. Replay is compatibility only; no automatic mechanism/key/language/meaning or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summary'}),flush=True)
if __name__=='__main__':main()
