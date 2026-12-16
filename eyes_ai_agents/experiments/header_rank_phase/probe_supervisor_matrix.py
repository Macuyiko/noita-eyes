import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
programs={
 'assumptions':"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2]],with_proof=False); print(s.solve(assumptions=[1]),flush=True); s.delete(); print('END',flush=True)",
 'two_plain_calls':"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2]],with_proof=True); print(s.solve(),s.solve(),flush=True); s.delete(); print('END',flush=True)",
 'unit_clause_instead':"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2],[1]],with_proof=True); print(s.solve(),flush=True); s.delete(); print('END',flush=True)"
}
out=[]
for name,code in programs.items():
    child=subprocess.run([str(P/'.venv/Scripts/python.exe'),'-X','utf8','-B','-c',code],capture_output=True,text=True);out.append({'name':name,'returncode':child.returncode,'stdout':child.stdout,'stderr':child.stderr})
(P/'supervisor_matrix.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
