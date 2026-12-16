import hashlib,json,sys
from pathlib import Path
from engine import fit
P=Path(__file__).resolve().parent;ip=P/sys.argv[1];op=P/sys.argv[2];assert not op.exists();inp=json.loads(ip.read_text());assert set(inp)=={'n','cap','prefixes','fit_seed','restarts','cycles','seconds'} and inp['n']==83 and sum(map(len,inp['prefixes']))==688
r=fit(inp,lambda p:print(json.dumps(p),flush=True));r['input_sha256']=hashlib.sha256(ip.read_bytes()).hexdigest();r['engine_sha256']=hashlib.sha256((P/'engine.py').read_bytes()).hexdigest();r['worker_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();op.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'seconds':r['seconds'],'counts':r['counts'],'selected_errors':r['selected']['errors'] if r['selected'] else None,'selected_K':r['selected']['K'] if r['selected'] else None}),flush=True)
