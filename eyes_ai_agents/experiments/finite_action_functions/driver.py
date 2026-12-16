import importlib.util,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
spec=importlib.util.spec_from_file_location('finite_action_guard',R/'experiments/word_feedback/runtime.py');guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
guard.preflight(P)
inputs=json.loads((P/'inputs.json').read_bytes());records=[]
for job in inputs['jobs']:
    name=job['name'];record=guard.launch([sys.executable,str(P/'worker.py'),name],name,P,120,1536*1024**2);record['name']=name
    if record['watchdog'] or record['exit_code']!=0:record['status']='UNKNOWN_PROCESS'
    else:record['status']=json.loads((P/(name+'.result.json')).read_bytes())['status']
    records.append(record);(P/'processes.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8');print(json.dumps(record),flush=True)
