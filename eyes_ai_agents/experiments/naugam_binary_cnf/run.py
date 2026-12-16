"""Frozen Painless capability test on exact compact physical circuits."""
import json,time
import encode as E
HERE=E.HERE;ROOT=E.ROOT
P=E.module('parallel_runner',ROOT/'experiments/naugam_painless/run.py');P.HERE=HERE;P.INPUT=HERE
I=E.module('literal_checker',ROOT/'experiments/naugam_kissat/check.py')
D=E.module('literal_physics',ROOT/'experiments/naugam_incremental_cnf/audit.py')
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def physical(truth,meta,src):
    values=[sum(bool(truth.get(v,False))<<j for j,v in enumerate(bits))for bits in meta['primary']]
    deck=[None]*83
    for card,variable in meta['roots'].items():assert deck[values[variable]]is None;deck[values[variable]]=int(card)
    assert sorted(deck)==list(range(83));decoded=D.decode(meta['rows'],deck,meta['param']);assert decoded is not None
    assert all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l]for a,u,b,v,l in meta['words'])
    rename={};inverse={};consistent=True
    for p,word in zip([0,1,2,6,7,8],decoded):
        for a,b in zip(src['inputs'][p],word,strict=True):
            if rename.get(a,b)!=b or inverse.get(b,a)!=a:consistent=False
            rename[a]=b;inverse[b]=a
    rec=dict(key=deck,key_sha256=E.digest(deck),decoded_training=decoded,training_alignment=consistent,passed=False)
    if not consistent:rec['reason']='training input pattern not identified';return rec
    rename=dict(sorted(rename.items()));predictions=[]
    for p in [3,4,5]:
        state=deck.copy();row=[]
        for original in src['inputs'][p]:
            h=rename[original];row.append(state[h]);j=(h+33)%83;state[h],state[j]=state[j],state[h];state=state[-8:]+state[:-8]
        predictions.append(row)
    rec.update(rename=rename,rename_sha256=E.digest(rename),predictions=predictions,reserve_cells=360,passed=predictions==[src['rows'][p]for p in [3,4,5]])
    return rec
def main():
    start=time.monotonic();known=json.loads((HERE/'known.json').read_text());assert known['model_sha256']==E.sha(HERE/'control.cnf')
    image=json.loads((ROOT/'experiments/naugam_painless/result.json').read_text())['image'];small=json.loads((HERE/'preflight.json').read_text());native=[]
    helper=E.module('direct_literal_validator',ROOT/'experiments/naugam_kissat/run.py')
    for fixture in small['tiny']:
        i=fixture['case'];rec=P.invoke(image,'tiny'+str(i),f'/input/tiny{i}.cnf',10,30);expected='SATISFIABLE'if fixture['keys']else'UNSATISFIABLE';assert rec['status']==expected
        if fixture['keys']:rec['literal_check']=helper.check_sat(HERE/f'tiny{i}.log',HERE/f'tiny{i}.cnf')
        native.append(rec)
    save('native_preflight.json',native);print('NATIVE12tiny PASS including4fullyencodedUNSAT cases',flush=True)
    rec=P.invoke(image,'control','/input/control.cnf',600,660);gate=dict(passed=False,reason='no Boolean model')
    if rec['status']=='SATISFIABLE':
        truth=I.literals(HERE/'control.log');maximum,count=I.check_clauses(HERE/'control.cnf',truth);assert count==known['clauses'];rec['literal_check']=dict(variables=maximum,clauses_checked=count);save('control.json',rec)
        meta=json.loads((HERE/'control_meta.json').read_text());src=json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text());gate=physical(truth,meta,src);save('physical.json',gate)
    assert rec['status']!='UNSATISFIABLE','Contradicts supplied-key full clause certificate'
    paths=[HERE/n for n in ['PLAN.md','encode.py','preflight.py','run.py','preflight.json','known.json','native_preflight.json','control_meta.json','control.cnf']]+[ROOT/'experiments/naugam_painless/run.py',ROOT/'experiments/naugam_painless/result.json',ROOT/'experiments/naugam_transport_hall/audit.py',ROOT/'experiments/naugam_incremental_cnf/audit.py',ROOT/'experiments/naugam_eager_cnf/source.json',ROOT/'data/corpus.json']
    result=dict(control=rec,image=image,physical_gate=gate,actual='UNRUN',known=known,native_preflight=native,seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):E.sha(p)for p in paths});save('result.json',result);print('DONE',rec['status'],'gate',gate['passed'],round(rec['seconds'],3),flush=True)
if __name__=='__main__':main()
