import hashlib,json,sys
from pathlib import Path
from engine import fit
P=Path(__file__).resolve().parent;inp_path=P/sys.argv[1];out_path=P/sys.argv[2];assert not out_path.exists();inp=json.loads(inp_path.read_text());assert set(inp)=={'n','cap','prefixes','fit_seed','restarts','sweeps','seconds'} and inp['n']==83 and sum(map(len,inp['prefixes']))==688
r=fit(inp);r['input_sha256']=hashlib.sha256(inp_path.read_bytes()).hexdigest();r['engine_sha256']=hashlib.sha256((P/'engine.py').read_bytes()).hexdigest();r['worker_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();out_path.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'seconds':r['seconds'],'counts':r['counts'],'selected_errors':r['selected']['errors'] if r['selected'] else None,'selected_K':r['selected']['K'] if r['selected'] else None}))
