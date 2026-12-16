import importlib.util,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
guard=module('pinned_finite_guard',R/'experiments/word_feedback/runtime.py');audit=module('independent_finite_replay',R/'experiments/finite_action_functions/check.py');guard.preflight(P)
inputs=json.loads((P/'inputs.json').read_bytes());records=[];gate=True
for index,job in enumerate(inputs['jobs']):
    name=job['name']
    if index>=2 and not gate:
        records.append(dict(name=name,status='UNRUN_GATE'));(P/'processes.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8');continue
    record=guard.launch([sys.executable,str(P/'worker.py'),name],name,P,120,1536*1024**2);record['name']=name
    if record['watchdog'] or record['exit_code']!=0:record['status']='UNKNOWN_PROCESS'
    else:
        answer=json.loads((P/(name+'.result.json')).read_bytes());record['status']=answer['status']
        if answer['status']=='SAT':audit.sat(job['payload'],answer)
    if index<2:gate=gate and record['status']=='SAT'
    records.append(record);(P/'processes.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8');print(json.dumps(record),flush=True)
print(json.dumps(dict(calibration_gate=gate)),flush=True)
