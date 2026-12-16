"""No engine/worker/producer imports: scalar LM, literal bag and trace audit."""
import copy,hashlib,importlib.util,json,math,random,sys
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
scalar=module('scalar',P.parent/'homophonic_language/check.py');bag=module('bag',P.parent/'bag_partition/check.py')
def decode(key,rows,model):return [''.join(model.alphabet[key[v]] for v in row) for row in rows]
def valid(key,rows):return len(key)==83 and all(isinstance(v,int) and 0<=v<26 for v in key) and all(not pool or all(bag.phase_sets(rows,set(pool))) for pool in ([v for v in range(83) if key[v]==c] for c in range(26)))
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-7),(a,b)
def initialize(pools,r):
    letters=list(range(26));random.Random(170700+r).shuffle(letters);key=[-1]*83
    for pool,c in zip(pools,letters):
        for v in pool:key[v]=c
    assert -1 not in key;return key
def trace(s,model):
    assert sha(P/'trace.npz')==s['trace_sha256'];z=np.load(P/'trace.npz');rows=[row[1:2*len(row)//3] for row in s['sources'][0]['raw']];key=initialize(s['cases'][0]['partition']['pools'],0);assert z['initial'].tolist()==key;current=model.score(decode(key,rows,model))['total'];best=current;bestkey=key[:];rng=np.random.RandomState(170850);attempts=[0]*3;outcomes=[0]*4
    for step in range(256):
        u=rng.random_sample();kind=0 if u<.6 else (1 if u<.8 else 2);attempts[kind]+=1;trial=key[:]
        if kind<2:
            a=int(rng.randint(83));old=key[a]
            if kind==0:new=int(rng.randint(26));trial[a]=new
            else:b=(a+1+int(rng.randint(82)))%83;new=key[b];trial[a]=new;trial[b]=old
            noop=old==new
        else:
            old=int(rng.randint(26));new=(old+1+int(rng.randint(25)))%26;trial=[new if c==old else old if c==new else c for c in key];noop=trial==key
        assert trial==z['trials'][step].tolist() and kind==z['flags'][step,0];temp=15*math.exp(math.log(.5/15)*step/255);close(temp,z['values'][step,0]);recorded_u=float(z['values'][step,2])
        if noop:outcome=0;assert math.isnan(z['values'][step,1])
        elif not valid(trial,rows):outcome=1;assert math.isnan(z['values'][step,1])
        else:
            score=model.score(decode(trial,rows,model))['total'];close(score,z['values'][step,1]);delta=score-current;close(delta,z['values'][step,3]);native_delta=float(z['values'][step,3])
            if native_delta<0:close(recorded_u,rng.random_sample())
            else:assert recorded_u==-1
            outcome=3 if native_delta>=0 or recorded_u<math.exp(native_delta/temp) else 2
            if outcome==3:
                key=trial;current=score
                if current>best+1e-9:best=current;bestkey=key[:]
        assert outcome==z['flags'][step,1];outcomes[outcome]+=1;assert key==z['states'][step].tolist()
    assert attempts==z['attempts'].tolist() and outcomes==z['outcomes'].tolist() and bestkey==z['best_key'].tolist() and key==z['final_key'].tolist();close(best,z['best_score']);close(current,z['final_score']);return attempts,outcomes
def fit_validate(fit,case,rows,model):
    assert fit['status'] in ('COMPLETE','UNKNOWN') and fit['name']==case['name']
    if fit['status']=='COMPLETE':assert len(fit['records'])==8
    else:assert len(fit['records'])<8 and fit['seconds']>=600
    jobpath=P/(case['name']+'_job.json');job=json.loads(jobpath.read_text());assert fit['job_sha256']==sha(jobpath) and fit['worker_sha256']==sha(P/'worker.py') and fit['engine_sha256']==sha(P/'engine.py') and fit['input_sha256']==case['input_sha256'] and job['input_sha256']==case['input_sha256'] and job['pools']==case['partition']['pools'] and job['model_sha256']==sha(P/'model.npz') and job['bindings']=={name:sha(P/name) for name in ('engine.py','worker.py')}
    for r,rec in enumerate(fit['records']):
        assert rec['restart']==r and rec['seed']==170900+r and rec['initial']==initialize(case['partition']['pools'],r) and sum(rec['attempts'])==sum(rec['outcomes'])==250000 and len(rec['attempts'])==3 and len(rec['outcomes'])==4 and all(v>=0 for v in rec['attempts']+rec['outcomes'])
        assert all(valid(rec[name],rows) for name in ('initial','best_key','final_key'));initial=model.score(decode(rec['initial'],rows,model))['total'];close(rec['best_score'],model.score(decode(rec['best_key'],rows,model))['total']);close(rec['final_score'],model.score(decode(rec['final_key'],rows,model))['total']);assert rec['best_score']+1e-7>=max(initial,rec['final_score'])
    selected=max(range(len(fit['records'])),key=lambda r:(fit['records'][r]['best_score'],-r)) if fit['records'] else None
    assert fit['selected_restart']==selected and fit['mapping']==(fit['records'][selected]['best_key'] if selected is not None else None);return fit['mapping']

def prefix(full):
    return [[v for t,v in enumerate(row) if 1<=t<2*len(row)//3] for row in full]
def arrays(case,full):
    assert sha(P/case['input_npz'])==case['input_sha256'];rows=prefix(full);ns=list(map(len,rows));z=np.load(P/case['input_npz']);assert set(z.files)=={'raw','starts','lengths','grams','counts'} and z['raw'].tolist()==[v for row in rows for v in row] and z['starts'].tolist()==[sum(ns[:m]) for m in range(9)] and z['lengths'].tolist()==ns and z['grams'].tolist()==[row[t:t+4] for row in rows for t in range(len(row)-3)] and z['counts'].tolist()==[sum(row.count(v) for row in rows) for v in range(83)] and sum(ns)==679;bag.validate(case['partition'],rows,83,26,not case['partition']['nodes']);return rows
def inputs(s,model):
    from collections import defaultdict
    assert sha(P/'engine.py')==sha(P.parent/'bag_text_recovery/engine.py') and sha(P/'worker.py')==sha(P.parent/'bag_text_recovery/worker.py')
    for name,h in s['bindings'].items():assert sha(ROOT/name)==h
    assert s['coordinates']=='full[1:floor(2*n/3)); body b=fullpos-1' and s['restarts']==8 and s['proposals']==250000 and s['seconds']==600 and s['model']['normalized_sha256']==model.normalized_sha256 and s['model']['alphabet']==model.alphabet and sha(P/'model.npz')==s['model']['npz_sha256'];z=np.load(P/'model.npz');assert set(z.files)=={'quad','p1','mono'} and z['mono'].shape==(26,680) and hashlib.sha256(z['quad'].astype('<f8').tobytes()+z['p1'].astype('<f8').tobytes()).hexdigest()==s['model']['model_sha256']
    for c,ch in enumerate(model.alphabet):
        close(z['p1'][c],model.p1[ch]);close(z['mono'][c,0],0)
        for n in range(1,680):close(z['mono'][c,n],-n*math.log(n/(679*model.p1[ch])))
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(actual.values());lengths=list(map(len,full));assert s['names']==list(actual) and s['lengths']==lengths and sum(lengths)==1036 and s['actual_full_sha256']==digest(full) and sum(n-1 for n in lengths)==1027 and sum(map(len,prefix(full)))==679
    correct=[2*n//3-1 for n in lengths];wrong=[2*(n-1)//3 for n in lengths];assert correct!=wrong and s['coordinate_checks']=={'correct_prefix_lengths':correct,'wrong_bodycut_lengths':wrong,'header_mutation_invariant':True};mutant=[[(row[0]+1)%83]+row[1:] for row in full];assert prefix(mutant)==prefix(full)
    # Explicit wrong-cut negative, preserving original full coordinates.
    badrows=[row[1:1+2*(len(row)-1)//3] for row in full];assert badrows!=prefix(full) and list(map(len,badrows))!=correct
    reserved=model.text[8*len(model.text)//10:];physical=0
    for j,p in enumerate(s['sources']):
        text=reserved[(36000,37500)[j]:(36000,37500)[j]+1027];plain=[model.alphabet.index(ch) for ch in text];assert len(plain)==1027;freq=Counter(plain);groups=[1]*26
        for _ in range(57):c=max(range(26),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        rng=random.Random(172001+j);labels=list(range(83));rng.shuffle(labels);pools=[];F=[-1]*83;at=0
        for c,L in enumerate(groups):
            pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
            for v in pool:F[v]=c
        assert p['seed']==172001+j and p['offset']==(36000,37500)[j] and p['groups']==groups and p['pools']==pools and p['F']==F;at=0;texts=[]
        for m,n in enumerate(lengths):
            seq=plain[at:at+n-1];at+=n-1;row=[rng.randrange(83)];queues=[];ts=[]
            for pool in pools:perm=rng.sample(pool,len(pool));t=rng.randrange(len(pool));queues.append(perm[:t]);ts.append(t)
            for c in seq:
                if not queues[c]:queues[c]=rng.sample(pools[c],len(pools[c]))
                v=queues[c][0];queues[c]=queues[c][1:];assert F[v]==c;row.append(v);physical+=1
            assert row==p['raw'][m] and seq==p['plain_body'][m] and ts==p['phases'][m];texts.append(seq)
            for c,pool in enumerate(pools):assert ts[c] in bag.phase_sets([row[1:]],set(pool))[0]
        rename=list(range(83));random.Random(172101+j).shuffle(rename);conjF=[-1]*83
        for v in range(83):conjF[rename[v]]=F[v]
        assert p['rename']==rename and p['conjugate_F']==conjF and p['conjugate_raw']==[[rename[v] for v in row] for row in p['raw']] and p['external_headers']==[row[0] for row in p['raw']] and p['key_sha256']==digest([F,p['phases']]) and p['plain_body_sha256']==digest(texts)
        for i,kind in enumerate(('original','conjugate')):
            case=s['cases'][2*j+i];assert case['name']==f'plant{j}_{kind}';arrays(case,p['raw'] if i==0 else p['conjugate_raw'])
    maskpath=ROOT/'results/conditional_gap.json';assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(maskpath.read_text())['mask_fixed_indices'];H={row[0] for row in full};assert len(s['controls'])==16
    for j,control in enumerate(s['controls']):
        seed=int.from_bytes(hashlib.sha256(f'N172|matched|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);rows=[];perms={};common={};nonglobal=False
        for name,row in actual.items():
            cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);fixed=H|{row[t] for t in masks[name]};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(A[v],B[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,b in zip(members,rng.sample(members,len(members))):perm[a]=b
            out=[perm[v] for v in row];assert sorted(perm)==list(range(83)) and out[0]==row[0] and Counter(out[:cut])==A and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B and all(out[t]==row[t] for t in masks[name]) and all(a!=b for a,b in zip(out,out[1:]))
            for v in set(row):
                if v in common and common[v]!=perm[v]:nonglobal=True
                common[v]=perm[v]
            rows.append(out);perms[name]=perm
        assert nonglobal and control=={'name':'matched'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out)),'raw_sha256':digest(rows)}
    assert len(s['fixtures'])==1024
    for f in s['fixtures']:assert f['answers']==[not any(v==c for v in f['key']) or all(bag.phase_sets(f['rows'],{v for v in range(len(f['key'])) if f['key'][v]==c})) for c in range(len(f['answers']))]
    return physical
def main():
    s=json.loads((P/'inputs.json').read_text());model=scalar.ScalarModel('en_letters');physical=inputs(s,model);attempts,outcomes=trace(s,model);code={name:sha(P/name) for name in ('check.py','engine.py','worker.py','run.py')}
    if '--preflight' in sys.argv:
        out={'status':'PASS_BODY_BAG_PREFLIGHT','inputs_sha256':sha(P/'inputs.json'),'code':code,'source_body_cells':physical,'fixtures':1024,'trace_attempts':attempts,'trace_outcomes':outcomes,'coordinate_negatives':1,'header_mutation_checks':9};(P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert report['inputs_sha256']==pre['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight_audit.json') and pre['code']==code and report['coordinates']==s['coordinates'];actual=list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values());datasets={'target':actual,**{c['name']:c['rows'] for c in s['controls']}};summary=[];first=None;key_states=0;proposals=0
    for rec in report['records']:
        name=rec['name'];truth=None;p=None
        if name.startswith('plant'):
            idx=next(i for i,c in enumerate(s['cases']) if c['name']==name);case=s['cases'][idx];p=s['sources'][idx//2];full=p['raw'] if idx%2==0 else p['conjugate_raw'];truth=p['F'] if idx%2==0 else p['conjugate_F']
        else:
            full=datasets[name]
            if rec.get('status')=='UNKNOWN_INITIALIZER':bag.validate(rec['partition'],prefix(full),83,26);summary.append({'name':name,'status':'UNKNOWN_INITIALIZER'});continue
            case=json.loads((P/(name+'_case.json')).read_text())
        rows=arrays(case,full);path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];fit=json.loads(path.read_text());assert fit['runtime']==s['runtime'];F=fit_validate(fit,case,rows,model);key_states+=3*len(fit['records']);proposals+=250000*len(fit['records']);ev=rec['evaluation']
        if fit['status']=='UNKNOWN':assert ev=={'passed':False,'status':'UNKNOWN'};summary.append({'name':name,'status':'UNKNOWN','passed':False});continue
        train=model.score(decode(F,rows,model));suffix=model.score(decode(F,[row[2*len(row)//3:] for row in full],model));scalar.same_scores(ev['training_score'],train);scalar.same_scores(ev['suffix_score'],suffix);pools=[[v for v in range(83) if F[v]==c] for c in range(26)];pools=[pool for pool in pools if pool];phases=[bag.phase_sets(rows,set(pool)) for pool in pools];surviving=[bag.phase_sets([row[1:] for row in full],set(pool)) for pool in pools];mechanical=bag.suffix({'pools':pools,'prefix_phases':phases},full,1,s['names']);assert ev['bag']==mechanical and ev['decoder_key_sha256']==digest(F) and ev['external_headers']==[row[0] for row in full] and ev['frozen_body_text']==dict(zip(s['names'],decode(F,[row[1:] for row in full],model))) and ev['body_prefix_raw_coverage']==len({v for row in rows for v in row});assert all(set(fs)<=set(ps) for p0,f0 in zip(phases,surviving) for ps,fs in zip(p0,f0)) and ev['phase_domains']=={'prefix':phases,'surviving_suffix':surviving,'nonempty_full_encoder_domains':all(all(m) for m in surviving),'frozen_domain_key_sha256':digest([F,pools,phases])};item={'name':name,'status':'COMPLETE','training_score':train['total'],'suffix_score':suffix['total'],'full_encoder_compatible':ev['phase_domains']['nonempty_full_encoder_domains'],'legacy_phase_violations':mechanical['suffix_duplicate_violations'],'decoder_key_sha256':digest(F),'fit_sha256':sha(path)}
        if truth is not None:
            a=sum(F[v]==truth[v] for row in full for t,v in enumerate(row) if 1<=t<2*len(row)//3);b=sum(F[v]==truth[v] for row in full for t,v in enumerate(row) if t>=2*len(row)//3);assert (a,b)==(ev['train_correct'],ev['suffix_correct']);passed=a/679>=.9 and b/348>=.9;assert ev['passed']==passed;oracle=model.score([''.join(model.alphabet[c] for c in text[:2*len(row)//3-1]) for row,text in zip(full,p['plain_body'])]);scalar.same_scores(ev['oracle_training_score'],oracle);item.update(train_correct=a,suffix_correct=b,map_entries_matching=sum(x==y for x,y in zip(F,truth)),true_minus_selected_training_score=oracle['total']-train['total'],passed=passed)
        summary.append(item);print(json.dumps(item),flush=True)
        if first is None:first=(fit,case,rows)
    cal=[rec for rec in report['records'] if rec['name'].startswith('plant')];assert len(cal) in (2,4) and (len(cal)==4)==all(rec['evaluation']['passed'] for rec in cal[:2]);gate=len(cal)==4 and all(rec['evaluation']['passed'] for rec in cal);assert report['gate_passed']==gate;actuals=[rec for rec in report['records'] if not rec['name'].startswith('plant')]
    if gate:assert not report['unrun'] and len(actuals)==17 and report['actual_control_fits']==sum(rec.get('status')!='UNKNOWN_INITIALIZER' for rec in actuals)
    else:assert not actuals and report['actual_control_fits']==0 and report['unrun']==(['plant1_original','plant1_conjugate'] if len(cal)==2 else [])+['target']+['matched'+str(j) for j in range(16)]
    fit,case,rows=first;damages=0
    for mode in range(3):
        bad=copy.deepcopy(fit)
        if mode==0:bad['records'][0]['best_key'][0]=26
        elif mode==1:bad['records'][0]['best_score']+=1
        else:bad['selected_restart']=(bad['selected_restart']+1)%len(bad['records'])
        try:fit_validate(bad,case,rows,model)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_BODY_BAG_TEXT_AUDIT','summary':summary,'gate_passed':gate,'actual_control_fits':report['actual_control_fits'],'saved_key_states_checked':key_states,'proposals_reported':proposals,'source_body_cells':physical,'fixtures':1024,'trace_attempts':attempts,'trace_outcomes':outcomes,'coordinate_negatives':1,'header_mutation_checks':9,'damage_cases':damages,'actual_full_symbols_loaded':1036,'explicit_external_cells':9,'body_model_total':1027,'body_prefix_cells':679,'original_suffix_cells':348,'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Selected character decoders only; encoder domains separate. All saved states and256trace steps, not every compiled attempt. Exact full coordinates retained. No automatic language/cipher exclusion or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summary'}),flush=True)
if __name__=='__main__':main()
