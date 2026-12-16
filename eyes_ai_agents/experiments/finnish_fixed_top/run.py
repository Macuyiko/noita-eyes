import hashlib,json,subprocess,sys
from pathlib import Path
from codec import decode,encode
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,score_segments,digest
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def keyhash(u,F):return digest([u,[None if v==u else F[v] for v in range(83)]])
def evaluate(fit,full,source,kind,model,names):
    if fit['status']!='COMPLETE':return {'status':'UNKNOWN','passed':False}
    F=fit['mapping'];u=fit['head'];codes=[decode(row,u) for row in full];train=[[F[v] for v in row[:2*len(raw)//3-1]] for raw,row in zip(full,codes)];suffix=[[F[v] for v in row[2*len(raw)//3-1:]] for raw,row in zip(full,codes)];assert all(encode(u,row[0],xs)==row for row,xs in zip(full,codes));ev={'head':u,'decoder_key_sha256':keyhash(u,F),'training_score':score_segments(train,model),'suffix_score':score_segments(suffix,model),'frozen_body_text':dict(zip(names,[''.join(model['alphabet'][F[v]] for v in row) for row in codes])),'headers':[row[0] for row in full],'full_carriers_sha256':digest(codes),'prefix_carrier_coverage':len({v for raw,row in zip(full,codes) for v in row[:2*len(raw)//3-1]}),'full_carrier_coverage':len({v for row in codes for v in row}),'encoder_replay':'compatibility only; all fullraw matched'}
    if source is not None:
        plain=source['plain_body'];a=sum(F[v]==p[t] for raw,row,p in zip(full,codes,plain) for t,v in enumerate(row) if t<2*len(raw)//3-1);b=sum(F[v]==p[t] for raw,row,p in zip(full,codes,plain) for t,v in enumerate(row) if t>=2*len(raw)//3-1);heads=source['prefix_knowntext_head_oracle'] if kind=='original' else sorted(source['rename'][v] for v in source['prefix_knowntext_head_oracle']);whole=source['full_knowntext_head_oracle'] if kind=='original' else sorted(source['rename'][v] for v in source['full_knowntext_head_oracle']);trueu=source['u'] if kind=='original' else source['conjugate_u'];headok=u in heads;ev.update(train_correct=a,suffix_correct=b,knowntext_prefix_heads=heads,knowntext_full_heads=whole,true_head=trueu,head_matches_source=u==trueu,head_calibration_pass=headok,passed=headok and a/679>=.9 and b/348>=.9,oracle_training_score=score_segments([p[:2*len(raw)//3-1] for raw,p in zip(full,plain)],model))
    return ev
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_FINNISH_FIXED_TOP_PREFLIGHT' and pre['inputs_sha256']==sha(P/'inputs.json')
    for name,h in pre['code'].items():assert sha(P/name)==h
    admitted=[c for c in s['controls'] if c['admitted']];results={}
    def execute(mode,mi,name,geom):
        g=s['geometries'][geom];m=s['models'][mode];job={'name':name,'mode':mode,'mode_index':mi,'geometry':g['path'],'geometry_sha256':g['sha256'],'model':m['npz_path'],'model_sha256':m['npz_sha256'],'output':name+'_fit.json','bindings':{name:sha(P/name) for name in ('engine.py','worker.py')}};path=P/(name+'_job.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');subprocess.run([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path)],check=True);return json.loads((P/job['output']).read_text())
    for mi,mode in enumerate(s['modes']):
        model=build_model(mode);records=[];gate=True;unrun=[]
        for j,source in enumerate(s['sources'][mode]):
            if not gate:unrun.extend([f'{mode}_p{j}_original',f'{mode}_p{j}_conjugate']);continue
            pair=[execute(mode,mi,f'{mode}_p{j}_{kind}',f'{mode}_p{j}_{kind}') for kind in ('original','conjugate')]
            for kind,fit in zip(('original','conjugate'),pair):
                full=source['raw'] if kind=='original' else source['conjugate_raw'];ev=evaluate(fit,full,source,kind,model,s['names']);records.append({'name':fit['name'],'geometry':f'{mode}_p{j}_{kind}','fit_sha256':sha(P/(fit['name']+'_fit.json')),'evaluation':ev});gate=gate and ev['passed'];print(json.dumps({'evaluated':fit['name'],'head':ev.get('head'),'head_calibrated':ev.get('head_calibration_pass'),'train_correct':ev.get('train_correct'),'suffix_correct':ev.get('suffix_correct'),'passed':ev['passed']}),flush=True)
        actualfits=0
        if gate:
            actual=list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values());assert digest(actual)==s['actual_full_sha256']
            for label,full in [('target',actual)]+[(c['name'],c['rows']) for c in admitted]:
                name=mode+'_'+label;fit=execute(mode,mi,name,label);actualfits+=1;records.append({'name':name,'geometry':label,'fit_sha256':sha(P/(name+'_fit.json')),'evaluation':evaluate(fit,full,None,None,model,s['names'])})
        else:unrun.extend([mode+'_target']+[mode+'_'+c['name'] for c in admitted])
        results[mode]={'gate_passed':gate,'records':records,'unrun':unrun,'actual_control_fits':actualfits};(P/'partial_report.json').write_text(json.dumps({'completed_modes':results,'inputs_sha256':sha(P/'inputs.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n')
    (P/'report.json').write_text(json.dumps({'modes':results,'admitted_control_count':len(admitted),'unadmitted_controls':[{'name':c['name'],'reason':c['skip_reason']} for c in s['controls'] if not c['admitted']],'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight_audit.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n')
if __name__=='__main__':main()
