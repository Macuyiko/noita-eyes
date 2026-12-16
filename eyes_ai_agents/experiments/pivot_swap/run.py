import hashlib,json,subprocess,sys
from pathlib import Path
from codec import decode,encode
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,score_segments,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate(fit,full,plain,model,names):
    if fit['status']!='COMPLETE':return {'status':'UNKNOWN','passed':False}
    F=fit['mapping'];codes=[decode(row) for row in full];training=[[F[v] for v in row[:2*len(raw)//3-1]] for raw,row in zip(full,codes)];suffix=[[F[v] for v in row[2*len(raw)//3-1:]] for raw,row in zip(full,codes)];assert all(encode(raw[0],row)==raw for raw,row in zip(full,codes));out={'training_score':score_segments(training,model),'suffix_score':score_segments(suffix,model),'frozen_body_text':{name:''.join(model['alphabet'][F[v]] for v in row) for name,row in zip(names,codes)},'headers':[row[0] for row in full],'decoder_key_sha256':digest(F),'full_carriers_sha256':digest(codes),'prefix_carrier_coverage':len({v for raw,row in zip(full,codes) for v in row[:2*len(raw)//3-1]}),'full_carrier_coverage':len({v for row in codes for v in row}),'encoder_replay':'compatibility only; all full raw symbols matched'}
    if plain is not None:
        a=sum(F[v]==p[t] for raw,row,p in zip(full,codes,plain) for t,v in enumerate(row) if t<2*len(raw)//3-1);b=sum(F[v]==p[t] for raw,row,p in zip(full,codes,plain) for t,v in enumerate(row) if t>=2*len(raw)//3-1);out.update(train_correct=a,suffix_correct=b,passed=a/679>=.9 and b/348>=.9,oracle_training_score=score_segments([p[:2*len(raw)//3-1] for raw,p in zip(full,plain)],model))
    return out
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_PIVOT_PREFLIGHT' and pre['inputs_sha256']==sha(P/'inputs.json')
    for name,h in pre['code'].items():assert sha(P/name)==h
    model=build_model('en_letters');byname={c['name']:c for c in s['cases']};records=[];unrun=[];gate=True
    def execute(name):
        case=byname[name];job={'name':name,'input_npz':case['input_npz'],'input_sha256':case['input_sha256'],'model_sha256':s['model']['npz_sha256'],'output':name+'_fit.json','bindings':{name:sha(P/name) for name in ('engine.py','worker.py')}};path=P/(name+'_job.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');subprocess.run([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path)],check=True);return json.loads((P/job['output']).read_text())
    for j,source in enumerate(s['sources']):
        if not gate:unrun.extend([f'plant{j}_original',f'plant{j}_conjugate']);continue
        pair=[execute(f'plant{j}_'+kind) for kind in ('original','conjugate')]
        for i,fit in enumerate(pair):
            full=source['raw'] if i==0 else source['conjugate_raw'];ev=evaluate(fit,full,source['plain_body'],model,s['names']);records.append({'name':fit['name'],'fit_sha256':sha(P/(fit['name']+'_fit.json')),'evaluation':ev});gate=gate and ev['passed'];print(json.dumps({'evaluated':fit['name'],'train_correct':ev.get('train_correct'),'suffix_correct':ev.get('suffix_correct'),'passed':ev['passed']}),flush=True)
    admitted=[c for c in s['controls'] if c['admitted']];actualfits=0
    if gate:
        actual=list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values());assert digest(actual)==s['actual_full_sha256']
        for name,full in [('target',actual)]+[(c['name'],c['rows']) for c in admitted]:
            fit=execute(name);actualfits+=1;records.append({'name':name,'fit_sha256':sha(P/(name+'_fit.json')),'evaluation':evaluate(fit,full,None,model,s['names'])})
    else:unrun.extend(['target']+[c['name'] for c in admitted])
    (P/'report.json').write_text(json.dumps({'gate_passed':gate,'records':records,'unrun':unrun,'unadmitted_controls':[{'name':c['name'],'reason':c['skip_reason']} for c in s['controls'] if not c['admitted']],'admitted_control_count':len(admitted),'actual_control_fits':actualfits,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight_audit.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n')
if __name__=='__main__':main()
