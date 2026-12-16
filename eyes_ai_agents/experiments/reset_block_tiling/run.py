import hashlib,json,re,subprocess,time
import encode as E
HERE=E.HERE;ROOT=E.ROOT;SOLVER=ROOT/'experiments/naugam_kissat';CHECKER=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
IMAGE='gapsystem/gap-container@sha256:b93bd242335adf5d0fc575e8e9d1bda840e711ff133b528722deb8b43f9fc66a'
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def literal(word,key):
 positions={c:i for i,c in enumerate(key)};out=[]
 for h in word:
  assert 0<=h<41;out.append(next(c for c,x in positions.items()if x==h));partner=(h+33)%83;positions={c:((partner if x==h else h if x==partner else x)+8)%83 for c,x in positions.items()}
 deck=[None]*83
 for c,x in positions.items():deck[x]=c
 return out,deck
def physical_precheck(sources):
 checks=[]
 for src in sources:
  for macro in src['dictionary']:
   _,after=literal(macro,range(83));assert after==[(i-len(macro)*8)%83 for i in range(83)]
  events=0
  for heads,row,layout in zip(src['heads'],src['rows'],src['layout']):
   out,_=literal(heads,src['key']);assert out==row[layout['prefix']:];events+=len(heads)
  checks.append(dict(seed=src['seed'],macro_inputs=len(src['dictionary']),physical_events=events,key_sha256=src['key_sha256']))
 save('physical_precheck.json',checks)
def literals(log):
 truth={}
 for line in log.read_text().splitlines():
  if line.startswith('v '):
   for value in map(int,line.split()[1:]):
    if value:assert abs(value)not in truth;truth[abs(value)]=value>0
 return truth
def solve(name):
 assert not(HERE/(name+'.log')).exists(),'Do not overwrite/retry a completed native experiment'
 model=HERE/(name+'.cnf');modelhash=E.sha(model);container='eyes-reset-n830-'+name;args=['docker','run','--name',container,'--cpus=1','--memory=32g','--mount',f'type=bind,source={HERE},target=/work','--mount',f'type=bind,source={SOLVER},target=/solver,readonly','--entrypoint','/solver/kissat',IMAGE,'--no-binary','--time=60',f'/work/{name}.cnf',f'/work/{name}.drat'];begin=time.monotonic();guard=False
 with(HERE/(name+'.log')).open('w')as log:
  process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
  try:code=process.wait(timeout=90)
  except subprocess.TimeoutExpired:guard=True;subprocess.run(['docker','stop','--time','5',container],capture_output=True,timeout=15);code=process.wait(timeout=15)
 inspect=subprocess.run(['docker','inspect',container,'--format','{{json .}}'],capture_output=True,text=True,timeout=15);state=json.loads(inspect.stdout);subprocess.run(['docker','rm',container],capture_output=True,timeout=15)
 text=(HERE/(name+'.log')).read_text();statuses=re.findall(r'^s (.+)$',text,re.M);status=statuses[-1]if statuses else'NO_STATUS';rec=dict(name=name,args=args,status=status,exit_code=code,seconds=time.monotonic()-begin,external_stop=guard,container=state,model_sha256=modelhash,log_sha256=E.sha(HERE/(name+'.log')),proof_sha256=E.sha(HERE/(name+'.drat')))
 assert E.sha(model)==modelhash
 if status=='SATISFIABLE':
  meta=json.loads((HERE/(name+'_meta.json')).read_text());values=literals(HERE/(name+'.log'));truth=bytearray(meta['variables']+1)
  for var,value in values.items():truth[var]=value
  count=0
  with model.open()as stream:
   next(stream)
   for line in stream:
    clause=list(map(int,line.split()))[:-1];assert any(bool(truth[abs(v)])==(v>0)for v in clause);count+=1
  assert count==meta['clauses'];rec['decoded']=E.decode(meta,truth);rec['clauses_checked']=count
 elif status=='UNSATISFIABLE':
  argv=[str(CHECKER),str(model),str(HERE/(name+'.drat')),'-t','60'];start=time.monotonic()
  with(HERE/(name+'_proof_check.log')).open('w')as log:checked=subprocess.run(argv,stdout=log,stderr=subprocess.STDOUT,timeout=90)
  output=(HERE/(name+'_proof_check.log')).read_text();rec['proof_check']=dict(args=argv,exit_code=checked.returncode,seconds=time.monotonic()-start,verified='s VERIFIED'in output,log_sha256=E.sha(HERE/(name+'_proof_check.log')));assert rec['proof_check']['verified']
 save(name+'.json',rec);print(name,status,round(rec['seconds'],3),'s',rec.get('proof_check',{}).get('verified','modelchecked'),flush=True);return rec
def main():
 begin=time.monotonic();sources=json.loads((HERE/'sources.json').read_text());physical_precheck(sources);controls=[];gate=True
 for i in range(2):
  result=solve('source'+str(i));controls.append(result)
  if result['status']!='SATISFIABLE':gate=False;break
 actual=solve('actual')if gate else None
 paths=[HERE/n for n in ['PLAN.md','identity.c','identity.dll','identity_proof.json','encode.py','preflight.py','run.py','logic_preflight.json','sources.json','construction.json','physical_precheck.json']]+[ROOT/'data/corpus.json',SOLVER/'kissat',CHECKER]
 save('result.json',dict(controls=controls,gate=gate,actual=actual,exclusion=bool(actual and actual['status']=='UNSATISFIABLE'and actual['proof_check']['verified']),seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):E.sha(p)for p in paths}));print('DONE',round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
