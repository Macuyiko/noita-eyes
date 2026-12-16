"""Independent physical-list/scalar LM checker; no producer/codec/engine imports."""
import copy,hashlib,importlib.util,json,math,random,sys
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('scalar',P.parent/'homophonic_language/check.py');scalar=importlib.util.module_from_spec(spec);spec.loader.exec_module(scalar)
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-7),(a,b)
def literal(raw,C=None):
    u=raw[1];C=[u]+[v for v in range(83) if v!=u] if C is None else list(C);assert C[0]==u;D=C[:];codes=[];rs=[]
    for c in raw[2:]:
        r=D.index(c);assert r!=0;rs.append(r);codes.append(C[r]);nextD=D[:];nextD[0]=D[r];nextD[r]=D[0];D=nextD
    return codes,rs
def physical(h,C,rs):
    D=list(C);out=[h,C[0]]
    for r in rs:
        assert r!=0;out.append(D[r]);D[0],D[r]=D[r],D[0]
    return out
def strings(F,rows,model):return [''.join(model.alphabet[F[c]] for c in row) for row in rows]
def keyvalid(F):return len(F)==83 and all(isinstance(v,int) and 0<=v<26 for v in F)
def arrays(case,full):
    assert sha(P/case['input_npz'])==case['input_sha256'];body=[literal(r)[0] for r in full];rows=[literal(r[:2*len(r)//3])[0] for r in full];ns=list(map(len,rows));assert sum(ns)==670
    for raw,b,p in zip(full,body,rows):assert b[:2*len(raw)//3-2]==p
    z=np.load(P/case['input_npz']);assert set(z.files)=={'carriers','starts','lengths','grams','counts'} and z['carriers'].tolist()==[c for r in rows for c in r] and z['starts'].tolist()==[sum(ns[:i]) for i in range(9)] and z['lengths'].tolist()==ns and z['grams'].tolist()==[r[t:t+4] for r in rows for t in range(len(r)-3)] and z['counts'].tolist()==[sum(r.count(c) for r in rows) for c in range(83)];return body,rows
def inputs(s,model):
    for name,h in s['bindings'].items():assert sha(ROOT/name)==h
    assert (s['restarts'],s['proposals'],s['seconds'])==(8,250000,600) and s['coordinates']=='full[2:floor(2*n/3)); b=fullpos-2; continuous state'
    assert sha(P/'engine.py')==sha(P.parent/'pivot_swap/engine.py')
    assert (P/'worker.py').read_text()==(P.parent/'pivot_swap/worker.py').read_text().replace('173700','176700').replace('173900','176900')
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(raw.values());lengths=list(map(len,full));assert s['names']==list(raw) and s['lengths']==lengths and sum(lengths)==1036 and s['actual_full_sha256']==digest(full) and {r[1] for r in full}=={66}
    z=np.load(P/'model.npz');assert sha(P/'model.npz')==s['model']['npz_sha256'] and s['model']['alphabet']==model.alphabet and s['model']['normalized_sha256']==model.normalized_sha256 and z['mono'].shape==(26,671) and hashlib.sha256(z['quad'].astype('<f8').tobytes()+z['p1'].astype('<f8').tobytes()).hexdigest()==s['model']['model_sha256']
    for c,ch in enumerate(model.alphabet):
        close(z['p1'][c],model.p1[ch]);close(z['mono'][c,0],0)
        for n in range(1,671):close(z['mono'][c,n],-n*math.log(n/(670*model.p1[ch])))
    sourcecells=0;reserved=model.text[8*len(model.text)//10:]
    for j,p in enumerate(s['sources']):
        offset=(54000,55500)[j];text=[model.alphabet.index(ch) for ch in reserved[offset:offset+1018]];assert len(text)==1018;freq=Counter(text);groups=[2]*26
        for _ in range(30):c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(176001+j);C=rng.sample(list(range(83)),83);u=C[0];labels=[v for v in range(83) if v!=u];rng.shuffle(labels);F=[0]*83;pools=[];at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        assert p['seed']==176001+j and p['offset']==offset and p['C']==C and p['u']==u and p['groups']==groups and p['F']==F and p['pools']==pools
        at=0;plain=[]
        for m,n in enumerate(lengths):
            seq=text[at:at+n-2];at+=n-2;h=rng.randrange(83);codes=[rng.choice(pools[c]) for c in seq];rs=[C.index(c) for c in codes];row=physical(h,C,rs);assert row==p['raw'][m] and seq==p['plain_body'][m] and codes==p['carriers'][m] and rs==p['physical_selectors'][m] and literal(row,C)==(codes,rs) and literal(row)[0]==codes;plain.append(seq);sourcecells+=len(codes)
        rename=list(range(83));random.Random(176101+j).shuffle(rename);conjF=[0]*83
        for v in range(83):conjF[rename[v]]=F[v]
        key=F[:];key[u]=None;assert p['rename']==rename and p['conjugate_F']==conjF and p['conjugate_raw']==[[rename[c] for c in row] for row in p['raw']] and p['decoder_key_sha256']==digest([u,key]) and p['physical_key_sha256']==digest([C,[F[x] for x in C]]) and p['plaintext_sha256']==digest(plain)
        for original,conjugate in zip(p['raw'],p['conjugate_raw']):assert literal(conjugate)[0]==[rename[c] for c in literal(original)[0]]
    controls=json.loads((ROOT/'experiments/fixed_top_iv/inputs.json').read_text())['controls'];assert len(controls)==16 and digest(controls)==s['controls_sha256'];masks=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices'];mechanics=json.loads((ROOT/'experiments/state_field_framing/audit.json').read_text());assert mechanics['status']=='PASS_STATE_FIELD_FRAMING_MECHANICS' and mechanics['hashes']['experiments/state_field_framing/check.py']==sha(ROOT/'experiments/state_field_framing/check.py')
    for control in controls:
        assert control['admitted']
        for name,original,row in zip(s['names'],full,control['rows']):
            assert row[:2]==original[:2] and len(row)==len(original) and all(a!=b for a,b in zip(row,row[1:]));a=literal(original)[0];b=literal(row)[0];cut=2*len(row)//3
            for x,y,k in ((original,row,cut),(a,b,cut-2)):assert Counter(x[:k])==Counter(y[:k]) and Counter(x[k:])==Counter(y[k:])
            seenA={};seenB={};assert [seenA.setdefault(x,len(seenA)) for x in original]==[seenB.setdefault(x,len(seenB)) for x in row]
            for t in masks[name]:
                assert original[t]==row[t]
                if t>=2:assert a[t-2]==b[t-2]
    datasets={'target':full,**{c['name']:c['rows'] for c in controls}}
    for j,p in enumerate(s['sources']):datasets[f'plant{j}_original']=p['raw'];datasets[f'plant{j}_conjugate']=p['conjugate_raw']
    assert [c['name'] for c in s['cases']]==['plant0_original','plant0_conjugate','plant1_original','plant1_conjugate','target']+[c['name'] for c in controls]
    for case in s['cases']:arrays(case,datasets[case['name']])
    sane=model.text[7*len(model.text)//10:7*len(model.text)//10+1018];parts=[];at=0
    for n in lengths:parts.append(sane[at:at+n-2]);at+=n-2
    true=model.score(parts)['total'];constant=max(model.score([c*(n-2) for n in lengths])['total'] for c in model.alphabet);rng=np.random.RandomState(176860);noise=[''.join(model.alphabet[v] for v in rng.choice(26,n-2,p=z['p1'])) for n in lengths];randomscore=model.score(noise)['total'];close(true,s['model']['sanity_true']);close(constant,s['model']['sanity_constant']);close(randomscore,s['model']['sanity_random']);assert true>max(constant,randomscore)
    return datasets,sourcecells

# The standalone trace/fit validator below is copied from N173 with only
# domain-separated seeds. Its literal decoder above uses the new framing.
def initial(model,r):return random.Random(176700+r).choices(range(26),weights=[model.p1[ch] for ch in model.alphabet],k=83)
def trace(s,model):
    assert sha(P/'trace.npz')==s['trace_sha256'];z=np.load(P/'trace.npz');full=s['sources'][0]['raw'];rows=[literal(raw[:2*len(raw)//3])[0] for raw in full];key=initial(model,0);assert z['initial'].tolist()==key;current=model.score(strings(key,rows,model))['total'];best=current;bestkey=key[:];rng=np.random.RandomState(176850);attempts=[0]*3;outcomes=[0]*3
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
        assert rec['restart']==r and rec['seed']==176900+r and rec['initial']==initial(model,r) and sum(rec['attempts'])==sum(rec['outcomes'])==250000 and len(rec['attempts'])==len(rec['outcomes'])==3 and all(v>=0 for v in rec['attempts']+rec['outcomes']) and all(keyvalid(rec[name]) for name in ('initial','best_key','final_key'));start=model.score(strings(rec['initial'],rows,model))['total'];close(rec['best_score'],model.score(strings(rec['best_key'],rows,model))['total']);close(rec['final_score'],model.score(strings(rec['final_key'],rows,model))['total']);assert rec['best_score']+1e-7>=max(start,rec['final_score'])
    selected=max(range(len(fit['records'])),key=lambda r:(fit['records'][r]['best_score'],-r)) if fit['records'] else None;assert fit['selected_restart']==selected and fit['mapping']==(fit['records'][selected]['best_key'] if selected is not None else None);return fit['mapping']

def main():
    s=json.loads((P/'inputs.json').read_text());model=scalar.ScalarModel('en_letters');datasets,sourcecells=inputs(s,model);attempts,outcomes=trace(s,model);code={n:sha(P/n) for n in ('check.py','prepare.py','engine.py','worker.py','run.py')}
    if '--preflight' in sys.argv:
        out={'status':'PASS_STATE_FIELD_LANGUAGE_PREFLIGHT','inputs_sha256':sha(P/'inputs.json'),'code':code,'source_body_cells':sourcecells,'trace_attempts':attempts,'trace_outcomes':outcomes};(P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert report['inputs_sha256']==pre['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight_audit.json') and pre['code']==code
    byname={c['name']:c for c in s['cases']};summary=[];states=0;proposals=0;first=None
    for rec in report['records']:
        name=rec['name'];case=byname[name];raw=datasets[name];body,rows=arrays(case,raw);path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];fit=json.loads(path.read_text());assert fit['runtime']==s['runtime'];F=fit_validate(fit,case,rows,model);states+=3*len(fit['records']);proposals+=250000*len(fit['records']);ev=rec['evaluation']
        if fit['status']=='UNKNOWN':assert ev=={'status':'UNKNOWN','passed':False};summary.append({'name':name,'status':'UNKNOWN','passed':False});continue
        train=model.score(strings(F,rows,model));suffix=model.score(strings(F,[b[2*len(r)//3-2:] for r,b in zip(raw,body)],model));scalar.same_scores(ev['training_score'],train);scalar.same_scores(ev['suffix_score'],suffix);u=raw[0][1];key=F[:];key[u]=None
        assert ev['frozen_body_text']==dict(zip(s['names'],strings(F,body,model))) and ev['u']==u and ev['decoder_key_sha256']==digest([u,key]) and ev['carriers_sha256']==digest(body)
        item={'name':name,'status':'COMPLETE','training_score':train['total'],'suffix_score':suffix['total'],'u':u,'decoder_key_sha256':digest([u,key]),'fit_sha256':sha(path)}
        if name.startswith('plant'):
            source=s['sources'][int(name[5])];plain=source['plain_body'];a=sum(F[c]==p[t] for r,b,p in zip(raw,body,plain) for t,c in enumerate(b) if t<2*len(r)//3-2);b=sum(F[c]==p[t] for r,cs,p in zip(raw,body,plain) for t,c in enumerate(cs) if t>=2*len(r)//3-2);passed=a/670>=.9 and b/348>=.9;assert (a,b,passed)==(ev['train_correct'],ev['suffix_correct'],ev['passed']);item.update(train_correct=a,suffix_correct=b,passed=passed)
        summary.append(item);print(json.dumps(item),flush=True)
        if first is None:first=(fit,case,rows)
    cal=[x for x in summary if x['name'].startswith('plant')];assert len(cal) in (2,4) and (len(cal)==4)==all(x['passed'] for x in cal[:2]);gate=len(cal)==4 and all(x['passed'] for x in cal);assert report['gate_passed']==gate
    if gate:assert not report['unrun'] and report['actual_control_fits']==17 and [r['name'] for r in report['records'][4:]]==['target']+[f'joint{j}' for j in range(16)]
    else:assert report['actual_control_fits']==0 and len(report['records'])==len(cal) and report['unrun']==(['plant1_original','plant1_conjugate'] if len(cal)==2 else [])+['target']+[f'joint{j}' for j in range(16)]
    assert first is not None;fit,case,rows=first;damages=0
    for k in range(3):
        bad=copy.deepcopy(fit)
        if k==0:bad['records'][0]['best_key'][0]=26
        elif k==1:bad['records'][0]['best_score']+=1
        else:bad['selected_restart']=(bad['selected_restart']+1)%len(bad['records'])
        try:fit_validate(bad,case,rows,model)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_STATE_FIELD_LANGUAGE_AUDIT','summary':summary,'gate_passed':gate,'actual_control_fits':report['actual_control_fits'],'saved_key_states':states,'proposals_reported':proposals,'source_body_cells':sourcecells,'trace_attempts':attempts,'trace_outcomes':outcomes,'damaged_fits_rejected':damages,'raw_symbols':1036,'prefix_cells':670,'suffix_cells':348,'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'State-field hypothesis and one English mode only; no automatic plaintext/language/cipher solution or exclusion. Audits saved states and trace, not every native attempt.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summary'}))
if __name__=='__main__':main()
