import hashlib,importlib.util,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('canonical_engine',P.parent/'progressive_canonical_selection/engine.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
ip=P/(sys.argv[1]+'_input.json');op=P/(sys.argv[1]+'_fit.json');assert not op.exists();inp=json.loads(ip.read_text());assert inp['beta']==[0]*9 and sum(map(len,inp['prefixes']))==688
r=h.fit(inp,lambda x:print(json.dumps(x),flush=True));r.update({'input_sha256':sha(ip),'worker_sha256':sha(Path(__file__)),'selection_helper_sha256':sha(P.parent/'progressive_canonical_selection/engine.py'),'native_helper_sha256':sha(P.parent/'progressive_fourier_oracle/engine.py')});op.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'dataset':sys.argv[1],'status':r['status'],'seconds':r['seconds'],'canonical':{k:{'errors':v['selected']['errors'],'K':v['selected']['K']} for k,v in r.get('canonical_selection',{}).items()}}),flush=True)
