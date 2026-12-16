"""Independent physical fixed-top/IV and scalar LM audit; no fitter imports."""
import copy,hashlib,importlib.util,itertools,json,math,random,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('scalar',P.parent/'homophonic_language/check.py');scalar=importlib.util.module_from_spec(spec);spec.loader.exec_module(scalar)
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-7),(a,b)
def tau(x,u,h):return h if x==u else u if x==h else x
def emit(C,iv,rs):
    D=list(C);h=D[iv];copyD=D[:];copyD[0]=D[iv];copyD[iv]=D[0];D=copyD;raw=[h]
    for r in rs:
        if r==0:raise ValueError('BODY_PIVOT')
        raw.append(D[r]);copyD=D[:];copyD[0]=D[r];copyD[r]=D[0];D=copyD
    return raw
def physical(full,u,n=83,C=None):
    C=[u]+[v for v in range(n) if v!=u] if C is None else list(C);assert C[0]==u;D=C[:];iv=D.index(full[0]);D[0],D[iv]=D[iv],D[0];codes=[];positions=[]
    for c in full[1:]:
        r=D.index(c)
        if r==0:raise ValueError('BODY_PIVOT_OUTPUT')
        codes.append(C[r]);positions.append(r);D[0],D[r]=D[r],D[0]
    return codes,positions
def base_physical(full,n=83):
    D=list(range(n));pivot=full[0];codes=[]
    for c in full[1:]:
        r=D.index(c)
        if r==pivot:raise ValueError('BODY_REPEAT')
        codes.append(r);D[pivot],D[r]=D[r],D[pivot]
    return codes
def text(F,rows,m):return [''.join(m.alphabet[F[v]] for v in row) for row in rows]
def keyhash(u,F):return digest([u,[None if v==u else F[v] for v in range(83)]])
def compatible(full,plain,part):
    answer=[]
    for u in range(83):
        mapping={};valid=True
        for raw,p in zip(full,plain):
            codes=physical(raw,u)[0];cut=2*len(raw)//3-1 if part=='prefix' else len(codes)
            for x,c in zip(codes[:cut],p[:cut]):
                if x in mapping and mapping[x]!=c:valid=False;break
                mapping[x]=c
            if not valid:break
        if valid:answer.append(u)
    return answer
def mechanics(s):
    r=json.loads((P/'mechanics_receipt.json').read_text());assert r['codec_sha256']==sha(P/'codec.py') and r['producer_sha256']==sha(P/'mechanics_receipt.py') and r['inputs_sha256']==sha(P/'inputs.json');roll=hashlib.sha256();words=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for iv in range(n):
                for rs in itertools.product(range(1,n),repeat=4):
                    raw=emit(C,iv,rs);u=C[0];h=C[iv];codes=[C[x] for x in rs];b=[tau(x,u,h) for x in codes];canon=[u]+[v for v in range(n) if v!=u];back=emit(canon,canon.index(h),[canon.index(x) for x in codes]);assert back==raw and physical(raw,u,n,C)==(codes,list(rs)) and base_physical(raw,n)==b and all(a!=b for a,b in zip(raw,raw[1:]));roll.update((json.dumps([n,list(C),iv,list(rs),raw,b,codes,back],separators=(',',':'))+'\n').encode());words+=1
    assert words==r['words']==s['mechanics']['tiny_words']==161668 and 4*words==r['body_cells']==s['mechanics']['tiny_body_cells']==646672 and roll.hexdigest()==r['rolling_sha256'];assert s['mechanics']['forbidden_cases']==2
    try:physical([0,0],1,3);assert False
    except ValueError:pass
    try:emit(range(3),1,[0]);assert False
    except ValueError:pass
    cells=0
    for j,k in enumerate(s['mechanics']['known']):
        rng=random.Random(182300+j);C=rng.sample(list(range(83)),83);u=C[0];glob=rng.sample(list(range(83)),83);assert k['seed']==182300+j and k['C']==C and k['global_map']==glob
        for m,n in enumerate(s['lengths']):
            h=rng.randrange(83);rs=[rng.randrange(1,83) for _ in range(n-1)];raw=emit(C,C.index(h),rs);codes=[C[r] for r in rs];assert k['rows'][m]==raw and k['physical_selectors'][m]==rs and physical(raw,u,C=C)==(codes,rs) and physical([glob[v] for v in raw],glob[u])[0]==[glob[v] for v in codes];others=[v for v in range(83) if v!=h];images=rng.sample(others,len(others));perm=list(range(83))
            for a,b in zip(others,images):perm[a]=b
            assert k['per_panel_maps'][m]==perm and physical([perm[v] for v in raw],u)[0]==[tau(perm[tau(x,u,h)],u,h) for x in codes];cells+=3*(n-1)
    return words,cells
def geometry_check(g,full):
    assert sha(P/g['path'])==g['sha256'];z=np.load(P/g['path']);ns=[2*len(row)//3-1 for row in full];assert set(z.files)=={'base','headers','starts','lengths','carriers_by_head','grams_by_head','counts_by_head'} and z['headers'].tolist()==[row[0] for row in full] and z['lengths'].tolist()==ns and z['starts'].tolist()==[sum(ns[:m]) for m in range(9)] and sum(ns)==679;bb=[base_physical(row[:2*len(row)//3]) for row in full];assert z['base'].tolist()==[v for row in bb for v in row]
    for u in range(83):
        rows=[physical(row[:2*len(row)//3],u)[0] for row in full];assert all(code==physical(raw,u)[0][:2*len(raw)//3-1] for raw,code in zip(full,rows));flat=[v for row in rows for v in row];assert u not in flat and z['carriers_by_head'][u].tolist()==flat and z['grams_by_head'][u].tolist()==[row[t:t+4] for row in rows for t in range(len(row)-3)] and z['counts_by_head'][u].tolist()==[flat.count(v) for v in range(83)] and z['counts_by_head'][u,u]==0
def inputs(s,models):
    for name,h in s['bindings'].items():assert sha(ROOT/name)==h
    assert s['modes']==['fi_letters','fi_space'] and (s['restarts'],s['proposals'],s['seconds'])==(12,500000,600);actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];full=list(actual.values());lengths=list(map(len,full));assert s['names']==list(actual) and s['lengths']==lengths and sum(lengths)==1036 and s['actual_full_sha256']==digest(full) and s['coordinates']=='full[1:floor(2*n/3)); body b=fullpos-1; continuous state/IV firstcell';bs=[base_physical(row) for row in full];assert bs==s['actual_base_carriers'];raw_by_geom={'target':full};sourcecells=0
    for mi,mode in enumerate(s['modes']):
        m=models[mode];A=len(m.alphabet);meta=s['models'][mode];z=np.load(P/meta['npz_path']);assert sha(P/meta['npz_path'])==meta['npz_sha256'] and m.normalized_sha256==meta['normalized_sha256'] and meta['alphabet']==m.alphabet and z['mono'].shape==(A,680) and hashlib.sha256(z['quad'].astype('<f8').tobytes()+z['p1'].astype('<f8').tobytes()).hexdigest()==meta['model_sha256']
        for c,ch in enumerate(m.alphabet):
            close(z['p1'][c],m.p1[ch]);close(z['mono'][c,0],0)
            for n in range(1,680):close(z['mono'][c,n],-n*math.log(n/(679*m.p1[ch])))
        sanity=m.text[7*len(m.text)//10:7*len(m.text)//10+1027];parts=[];at=0
        for n in lengths:parts.append(sanity[at:at+n-1]);at+=n-1
        value=m.score(parts)['total'];constants=[m.score([ch*(n-1) for n in lengths])['total'] for ch in m.alphabet];close(value,meta['sanity_true']);close(max(constants),meta['sanity_best_constant']);rng=np.random.RandomState(182860+10000*mi);randomtext=[''.join(m.alphabet[v] for v in rng.choice(A,n-1,p=z['p1'])) for n in lengths];assert value>max(constants+[m.score(randomtext)['total']]);reserved=m.text[8*len(m.text)//10:]
        for j,p in enumerate(s['sources'][mode]):
            plain=[m.alphabet.index(ch) for ch in reserved[(12000,13500)[j]:(12000,13500)[j]+1027]];assert len(plain)==1027;freq=Counter(plain);rng=random.Random(182001+10000*mi+j);C=rng.sample(list(range(83)),83);u=C[0];labels=[v for v in range(83) if v!=u];rng.shuffle(labels);groups=[2]*A
            while sum(groups)<82:c=max(range(A),key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
            F=[-1]*83;pools=[];at=0
            for c,L in enumerate(groups):
                pool=sorted(labels[at:at+L]);at+=L;pools.append(pool)
                for v in pool:F[v]=c
            H=[F[v] for v in C];assert p['seed']==182001+10000*mi+j and p['offset']==(12000,13500)[j] and p['C']==C and p['u']==u and p['F']==F and p['H']==H and p['groups']==groups and p['pools']==pools;at=0;texts=[]
            for k,n in enumerate(lengths):
                text=plain[at:at+n-1];at+=n-1;h=rng.randrange(83);xs=[rng.choice(pools[c]) for c in text];rs=[C.index(x) for x in xs];row=emit(C,C.index(h),rs);assert p['raw'][k]==row and p['plain_body'][k]==text and p['carriers'][k]==xs and p['physical_selectors'][k]==rs and physical(row,u,C=C)==(xs,rs) and all(H[r]==c for r,c in zip(rs,text)) and all(a!=b for a,b in zip(row,row[1:]));texts.append(text);sourcecells+=n-1
            rename=list(range(83));random.Random(182101+10000*mi+j).shuffle(rename);conjF=[-1]*83
            for v in range(83):conjF[rename[v]]=F[v]
            pref=compatible(p['raw'],texts,'prefix');whole=compatible(p['raw'],texts,'full');assert u in pref and set(whole)<=set(pref) and p['prefix_knowntext_head_oracle']==pref and p['full_knowntext_head_oracle']==whole and p['rename']==rename and p['conjugate_u']==rename[u] and p['conjugate_F']==conjF and p['conjugate_raw']==[[rename[v] for v in row] for row in p['raw']] and p['normalized_key_sha256']==keyhash(u,F) and p['physical_key_sha256']==digest([C,H]) and p['plain_body_sha256']==digest(texts);assert compatible(p['conjugate_raw'],texts,'prefix')==sorted(rename[v] for v in pref)
            raw_by_geom[f'{mode}_p{j}_original']=p['raw'];raw_by_geom[f'{mode}_p{j}_conjugate']=p['conjugate_raw']
    masks=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices'];assert sha(ROOT/'results/conditional_gap.json')=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';seen={digest(full)};assert len(s['controls'])==16
    for j,ctrl in enumerate(s['controls']):
        seed=int.from_bytes(hashlib.sha256(f'N182|joint|{j}'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);rows=[];perms={};common={};conflict=False
        for (name,row),b in zip(actual.items(),bs):
            cut=2*len(row)//3;AA=Counter(row[:cut]);B=Counter(row[cut:]);U=Counter(b[:cut-1]);V=Counter(b[cut-1:]);fixed={row[0]}|{row[t] for t in masks[name]}|{b[t-1] for t in masks[name] if t>0};groups=defaultdict(list);perm=list(range(83))
            for v in range(83):
                if v not in fixed:groups[(AA[v],B[v],U[v],V[v])].append(v)
            for _,members in sorted(groups.items()):
                for a,z0 in zip(members,rng.sample(members,len(members))):perm[a]=z0
            out=[perm[v] for v in row];nb=base_physical(out);assert sorted(perm)==list(range(83)) and nb==[perm[v] for v in b] and out[0]==row[0] and Counter(out[:cut])==AA and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B and Counter(nb[:cut-1])==U and Counter(nb[cut-1:])==V and all(out[t]==row[t] for t in masks[name]) and all(a!=z0 for a,z0 in zip(out,out[1:]))
            for u in range(83):
                old=[row[0] if x==u else x for x in b];new=[row[0] if x==u else x for x in nb];assert old==physical(row,u)[0] and new==physical(out,u)[0] and Counter(old[:cut-1])==Counter(new[:cut-1]) and Counter(old[cut-1:])==Counter(new[cut-1:]) and all(old[t-1]==new[t-1] for t in masks[name] if t>0) and new==[tau(perm[tau(x,u,row[0])],u,row[0]) for x in old]
            for a,z0 in zip(row,out):
                if a in common and common[a]!=z0:conflict=True
                common[a]=z0
            rows.append(out);perms[name]=perm
        changed=sum(a!=b for row,out in zip(full,rows) for a,b in zip(row,out));hh=digest(rows);glob=not conflict and len(set(common.values()))==len(common);reason='IDENTITY' if changed==0 else ('DUPLICATE' if hh in seen else ('GLOBAL_EQUIVALENCE' if glob else None));seen.add(hh);assert ctrl=={'name':'joint'+str(j),'seed':seed,'rows':rows,'permutations':perms,'changed_cells':changed,'raw_sha256':hh,'admitted':reason is None,'skip_reason':reason}
        if reason is None:raw_by_geom[ctrl['name']]=rows
    assert set(raw_by_geom)==set(s['geometries'])
    for name,full0 in raw_by_geom.items():geometry_check(s['geometries'][name],full0)
    return raw_by_geom,sourcecells
def initialize(model,mi,r):
    rng=random.Random(182700+10000*mi+r);u=rng.randrange(83);F=rng.choices(range(len(model.alphabet)),weights=[model.p1[ch] for ch in model.alphabet],k=83);return u,F
def trace(s,mode,mi,model):
    meta=s['traces'][mode];assert sha(P/meta['path'])==meta['sha256'];z=np.load(P/meta['path']);full=s['sources'][mode][0]['raw'];rr={u:[physical(row[:2*len(row)//3],u)[0] for row in full] for u in range(83)};u,F=initialize(model,mi,0);assert z['initial_head']==u and z['initial'].tolist()==F;current=model.score(text(F,rr[u],model))['total'];best=current;bestF=F[:];bestu=u;A=len(model.alphabet);rng=np.random.RandomState(182850+10000*mi);attempts=[0]*4;outcomes=[0]*3
    for step in range(512):
        q=rng.random_sample();kind=0 if q<.5 else (1 if q<.7 else (2 if q<.9 else 3));attempts[kind]+=1;trial=F[:];tu=u
        if kind<2:
            a=int(rng.randint(83));old=F[a]
            if kind==0:new=int(rng.randint(A));trial[a]=new
            else:b=(a+1+int(rng.randint(82)))%83;new=F[b];trial[a]=new;trial[b]=old
            noop=old==new
        elif kind==2:old=int(rng.randint(A));new=(old+1+int(rng.randint(A-1)))%A;trial=[new if c==old else old if c==new else c for c in F];noop=trial==F
        else:tu=(u+1+int(rng.randint(82)))%83;trial[u]=int(rng.randint(A));noop=False
        assert trial==z['trials'][step].tolist() and tu==z['heads'][step,0] and kind==z['flags'][step,0];temp=15*math.exp(math.log(.5/15)*step/511);close(temp,z['values'][step,0]);au=float(z['values'][step,2])
        if noop:outcome=0;assert math.isnan(z['values'][step,1])
        else:
            value=model.score(text(trial,rr[tu],model))['total'];close(value,z['values'][step,1]);close(value-current,z['values'][step,3]);delta=float(z['values'][step,3])
            if delta<0:close(au,rng.random_sample())
            else:assert au==-1
            outcome=2 if delta>=0 or au<math.exp(delta/temp) else 1
            if outcome==2:
                F=trial;u=tu;current=value
                if current>best+1e-9:best=current;bestF=F[:];bestu=u
        assert outcome==z['flags'][step,1] and F==z['states'][step].tolist() and u==z['heads'][step,1];outcomes[outcome]+=1
    assert attempts==z['attempts'].tolist()==meta['attempts'] and outcomes==z['outcomes'].tolist()==meta['outcomes'] and F==z['final_key'].tolist() and u==z['final_head'] and bestF==z['best_key'].tolist() and bestu==z['best_head'];close(best,z['best_score']);close(current,z['final_score']);return attempts,outcomes
def fit_validate(fit,name,geom,mode,mi,model,full,s):
    assert fit['name']==name and fit['mode']==mode and fit['status'] in ('COMPLETE','UNKNOWN')
    if fit['status']=='COMPLETE':assert len(fit['records'])==12
    else:assert len(fit['records'])<12 and fit['seconds']>=600
    jobpath=P/(name+'_job.json');job=json.loads(jobpath.read_text());g=s['geometries'][geom];m=s['models'][mode];assert fit['job_sha256']==sha(jobpath) and fit['worker_sha256']==sha(P/'worker.py') and fit['engine_sha256']==sha(P/'engine.py') and fit['geometry_sha256']==g['sha256'] and job['geometry']==g['path'] and job['geometry_sha256']==g['sha256'] and job['model']==m['npz_path'] and job['model_sha256']==m['npz_sha256'] and job['mode_index']==mi and job['bindings']=={name:sha(P/name) for name in ('engine.py','worker.py')};cache={};A=len(model.alphabet)
    def rows(u):
        if u not in cache:cache[u]=[physical(row[:2*len(row)//3],u)[0] for row in full]
        return cache[u]
    for r,rec in enumerate(fit['records']):
        u0,F0=initialize(model,mi,r);assert rec['restart']==r and rec['seed']==182900+10000*mi+r and rec['initial_head']==u0 and rec['initial']==F0 and len(rec['attempts'])==4 and len(rec['outcomes'])==3 and sum(rec['attempts'])==sum(rec['outcomes'])==500000 and all(v>=0 for v in rec['attempts']+rec['outcomes'])
        for key,head in [('initial','initial_head'),('best_key','best_head'),('final_key','final_head')]:assert isinstance(rec[head],int) and 0<=rec[head]<83 and len(rec[key])==83 and all(isinstance(v,int) and 0<=v<A for v in rec[key])
        start=model.score(text(F0,rows(u0),model))['total'];close(rec['best_score'],model.score(text(rec['best_key'],rows(rec['best_head']),model))['total']);close(rec['final_score'],model.score(text(rec['final_key'],rows(rec['final_head']),model))['total']);assert rec['best_score']+1e-7>=max(start,rec['final_score'])
    selected=max(range(len(fit['records'])),key=lambda r:(fit['records'][r]['best_score'],-r)) if fit['records'] else None;assert fit['selected_restart']==selected and fit['mapping']==(fit['records'][selected]['best_key'] if selected is not None else None) and fit['head']==(fit['records'][selected]['best_head'] if selected is not None else None);return fit['head'],fit['mapping']
def main():
    s=json.loads((P/'inputs.json').read_text());models={mode:scalar.ScalarModel(mode) for mode in s['modes']};raw_by_geom,sourcecells=inputs(s,models);words,knowncells=mechanics(s);traces={}
    for mi,mode in enumerate(s['modes']):a,o=trace(s,mode,mi,models[mode]);traces[mode]={'attempts':a,'outcomes':o}
    code={name:sha(P/name) for name in ('check.py','codec.py','engine.py','worker.py','run.py','mechanics_receipt.py')}
    if '--preflight' in sys.argv:
        out={'status':'PASS_FINNISH_FIXED_TOP_PREFLIGHT','inputs_sha256':sha(P/'inputs.json'),'mechanics_receipt_sha256':sha(P/'mechanics_receipt.json'),'code':code,'tiny_words':words,'tiny_body_cells':4*words,'known_body_cells':knowncells,'source_body_cells':sourcecells,'traces':traces,'geometry_count':len(raw_by_geom),'all_candidate_heads':83};(P/'preflight_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));return
    report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert report['inputs_sha256']==pre['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight_audit.json') and pre['code']==code and pre['mechanics_receipt_sha256']==sha(P/'mechanics_receipt.json');summary={};states=0;proposals=0;first=None;admitted=[c for c in s['controls'] if c['admitted']];assert report['admitted_control_count']==len(admitted) and report['unadmitted_controls']==[{'name':c['name'],'reason':c['skip_reason']} for c in s['controls'] if not c['admitted']]
    for mi,mode in enumerate(s['modes']):
        result=report['modes'][mode];m=models[mode];ss=[]
        for rec in result['records']:
            name=rec['name'];geom=rec['geometry'];full=raw_by_geom[geom];path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];fit=json.loads(path.read_text());assert fit['runtime']==s['runtime'];u,F=fit_validate(fit,name,geom,mode,mi,m,full,s);states+=3*len(fit['records']);proposals+=500000*len(fit['records']);ev=rec['evaluation']
            if fit['status']=='UNKNOWN':assert ev=={'status':'UNKNOWN','passed':False};ss.append({'name':name,'status':'UNKNOWN','passed':False});continue
            codes=[physical(row,u)[0] for row in full];rows=[c[:2*len(raw)//3-1] for raw,c in zip(full,codes)];su=[c[2*len(raw)//3-1:] for raw,c in zip(full,codes)];train=m.score(text(F,rows,m));suffix=m.score(text(F,su,m));scalar.same_scores(ev['training_score'],train);scalar.same_scores(ev['suffix_score'],suffix);assert ev['head']==u and ev['decoder_key_sha256']==keyhash(u,F) and ev['frozen_body_text']==dict(zip(s['names'],text(F,codes,m))) and ev['headers']==[row[0] for row in full] and ev['full_carriers_sha256']==digest(codes) and ev['prefix_carrier_coverage']==len({v for row in rows for v in row}) and ev['full_carrier_coverage']==len({v for row in codes for v in row});item={'name':name,'status':'COMPLETE','head':u,'training_score':train['total'],'suffix_score':suffix['total'],'decoder_key_sha256':keyhash(u,F),'fit_sha256':sha(path)}
            if '_p' in geom:
                j=int(geom.split('_p')[1].split('_')[0]);p=s['sources'][mode][j];conj=geom.endswith('conjugate');plain=p['plain_body'];trueu=p['conjugate_u'] if conj else p['u'];pref=compatible(full,plain,'prefix');whole=compatible(full,plain,'full');a=sum(F[x]==p0[t] for raw,row,p0 in zip(full,codes,plain) for t,x in enumerate(row) if t<2*len(raw)//3-1);b=sum(F[x]==p0[t] for raw,row,p0 in zip(full,codes,plain) for t,x in enumerate(row) if t>=2*len(raw)//3-1);headok=u in pref;passed=headok and a/679>=.9 and b/348>=.9;assert (ev['train_correct'],ev['suffix_correct'],ev['true_head'],ev['knowntext_prefix_heads'],ev['knowntext_full_heads'],ev['head_matches_source'],ev['head_calibration_pass'],ev['passed'])==(a,b,trueu,pref,whole,u==trueu,headok,passed);oracle=m.score([''.join(m.alphabet[c] for c in txt[:2*len(raw)//3-1]) for raw,txt in zip(full,plain)]);scalar.same_scores(ev['oracle_training_score'],oracle);item.update(train_correct=a,suffix_correct=b,true_head=trueu,head_calibrated=headok,passed=passed,true_minus_selected_training_score=oracle['total']-train['total'])
            ss.append(item);print(json.dumps(item),flush=True)
            if first is None:first=(fit,name,geom,mode,mi,m,full)
        cal=[r for r in result['records'] if '_p' in r['geometry']];assert len(cal) in (2,4) and (len(cal)==4)==all(r['evaluation']['passed'] for r in cal[:2]);gate=len(cal)==4 and all(r['evaluation']['passed'] for r in cal);assert result['gate_passed']==gate
        if gate:assert not result['unrun'] and result['actual_control_fits']==1+len(admitted) and [r['name'] for r in result['records'][4:]]==[mode+'_target']+[mode+'_'+c['name'] for c in admitted]
        else:assert result['actual_control_fits']==0 and len(result['records'])==len(cal) and result['unrun']==([f'{mode}_p1_original',f'{mode}_p1_conjugate'] if len(cal)==2 else [])+[mode+'_target']+[mode+'_'+c['name'] for c in admitted]
        summary[mode]={'gate_passed':gate,'cases':ss}
    assert first is not None;fit,name,geom,mode,mi,m,full=first;damages=0
    for k in range(3):
        bad=copy.deepcopy(fit)
        if k==0:bad['records'][0]['best_head']=83
        elif k==1:bad['records'][0]['best_score']+=1
        else:bad['selected_restart']=(bad['selected_restart']+1)%len(bad['records'])
        try:fit_validate(bad,name,geom,mode,mi,m,full,s)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_FINNISH_FIXED_TOP_IV_AUDIT','summary':summary,'saved_key_head_states':states,'proposals_reported':proposals,'tiny_words':words,'tiny_body_cells':4*words,'known_body_cells':knowncells,'source_body_cells':sourcecells,'traces':traces,'geometry_count':len(raw_by_geom),'all_candidate_heads':83,'damage_cases':damages,'admitted_controls':len(admitted),'actual_full_symbols_loaded':1036,'prefix_cells':679,'suffix_cells':348,'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Stated shared fixed-top IVswap/H82model, not historical proof. All tiny receipt/tensors/saved keys/traces audited, not all compiled attempts/globalopt. u/F normalized unused entry not claimed identified. Source knowntext head oracle not Noita observation. No automatic solution/exclusion.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summary'}),flush=True)
if __name__=='__main__':main()
