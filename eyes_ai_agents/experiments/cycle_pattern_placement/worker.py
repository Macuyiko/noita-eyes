import gzip,hashlib,json,sys
from pathlib import Path
from search import search
P=Path(__file__).resolve().parent
name=sys.argv[1];assert name in ('source0','control0','source1','control1')
path=P/(name+'.job.json');job=json.loads(path.read_bytes());assert not (P/(name+'.result.json.gz')).exists()
result=search(job['times'],job['lengths'],job['cap'],job['limits'])
result['job_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
result['worker_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result['search_sha256']=hashlib.sha256((P/'search.py').read_bytes()).hexdigest()
# Persist the first returned prefix key before any evaluation process reads it.
if result['status']=='SAT':
    frozen=dict(q=result['q'],support=result['support'],job_sha256=result['job_sha256'])
    data=json.dumps(frozen,sort_keys=True,separators=(',',':')).encode()+b'\n'
    (P/(name+'.frozen.json')).write_bytes(data);result['frozen_sha256']=hashlib.sha256(data).hexdigest()
raw=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
(P/(name+'.result.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
print(json.dumps(dict(name=name,status=result['status'],limit=result.get('limit'),states=result['states'],tests=result['tests'],hall_calls=result['hall_calls'],hall_failures=result['hall_failures'],closed_nodes=len(result['nodes']),seconds=result['seconds'])),flush=True)
