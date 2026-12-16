import hashlib,json,sys
from pathlib import Path
from engine import fit
P=Path(__file__).resolve().parent;ip=P/sys.argv[1];op=P/sys.argv[2];assert not op.exists();inp=json.loads(ip.read_text());assert set(inp)=={'n','cap','prefixes','beta','fit_seed','sweeps','seconds'} and sum(map(len,inp['prefixes']))==688
r=fit(inp,lambda x:print(json.dumps(x),flush=True));r.update({'input_sha256':hashlib.sha256(ip.read_bytes()).hexdigest(),'engine_sha256':hashlib.sha256((P/'engine.py').read_bytes()).hexdigest(),'worker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()});op.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'seconds':r['seconds'],'arms':{k:{'errors':a['selected']['errors'],'K':a['selected']['K'],'assignments':a['assignments']} for k,a in r['arms'].items()}}),flush=True)
