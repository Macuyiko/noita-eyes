import hashlib,json,subprocess,sys
from pathlib import Path
from prepare import decode
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,score_segments,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate(fit,raw,plain,model,names):
    if fit['status']!='COMPLETE':return {'status':'UNKNOWN','passed':False}
    F=fit['mapping'];u=raw[0][1];assert all(row[1]==u for row in raw);codes=[decode(row) for row in raw];prefix=[[F[c] for c in row[:2*len(r)//3-2]] for r,row in zip(raw,codes)];suffix=[[F[c] for c in row[2*len(r)//3-2:]] for r,row in zip(raw,codes)];key=F[:];key[u]=None
    out={'training_score':score_segments(prefix,model),'suffix_score':score_segments(suffix,model),'frozen_body_text':{n:''.join(model['alphabet'][F[c]] for c in row) for n,row in zip(names,codes)},'decoder_key_sha256':digest([u,key]),'u':u,'carriers_sha256':digest(codes)}
    if plain is not None:
        a=sum(F[c]==p[t] for r,row,p in zip(raw,codes,plain) for t,c in enumerate(row) if t<2*len(r)//3-2);b=sum(F[c]==p[t] for r,row,p in zip(raw,codes,plain) for t,c in enumerate(row) if t>=2*len(r)//3-2);out.update(train_correct=a,suffix_correct=b,passed=a/670>=.9 and b/348>=.9)
    return out
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_STATE_FIELD_LANGUAGE_PREFLIGHT' and pre['inputs_sha256']==sha(P/'inputs.json')
    for name,h in pre['code'].items():assert sha(P/name)==h
    model=build_model('en_letters');byname={c['name']:c for c in s['cases']};records=[];unrun=[];gate=True
    def execute(name):
        c=byname[name];job={'name':name,'input_npz':c['input_npz'],'input_sha256':c['input_sha256'],'model_sha256':s['model']['npz_sha256'],'output':name+'_fit.json','bindings':{n:sha(P/n) for n in ('engine.py','worker.py')}};path=P/(name+'_job.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');subprocess.run([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path)],check=True);return json.loads((P/job['output']).read_text())
    for j,source in enumerate(s['sources']):
        if not gate:unrun.extend([f'plant{j}_original',f'plant{j}_conjugate']);continue
        pair=[execute(f'plant{j}_'+kind) for kind in ('original','conjugate')]
        for i,fit in enumerate(pair):
            raw=source['raw'] if i==0 else source['conjugate_raw'];ev=evaluate(fit,raw,source['plain_body'],model,s['names']);records.append({'name':fit['name'],'fit_sha256':sha(P/(fit['name']+'_fit.json')),'evaluation':ev});gate=gate and ev['passed'];print(json.dumps({'evaluated':fit['name'],'train':ev.get('train_correct'),'suffix':ev.get('suffix_correct'),'passed':ev['passed']}),flush=True)
    controls=json.loads((ROOT/'experiments/fixed_top_iv/inputs.json').read_text())['controls'];assert digest(controls)==s['controls_sha256'];actualfits=0
    if gate:
        actual=list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values());assert digest(actual)==s['actual_full_sha256']
        for name,raw in [('target',actual)]+[(c['name'],c['rows']) for c in controls]:
            fit=execute(name);actualfits+=1;records.append({'name':name,'fit_sha256':sha(P/(name+'_fit.json')),'evaluation':evaluate(fit,raw,None,model,s['names'])})
    else:unrun.extend(['target']+[c['name'] for c in controls])
    out={'gate_passed':gate,'records':records,'unrun':unrun,'actual_control_fits':actualfits,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight_audit.json'),'producer_sha256':sha(Path(__file__))};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'terminal':True,'gate':gate,'actual_control_fits':actualfits}))
if __name__=='__main__':main()
