import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;python=str(P/'.venv-fixed/Scripts/python.exe')
programs={
 'root_unit_sat_proof':"import pysat; from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2],[1]],with_proof=True); print(pysat.__version__,s.solve(),flush=True); s.delete(); print('END',flush=True)",
 'limited_sat':"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2],[-1,2]],with_proof=True); print(s.solve_limited(expect_interrupt=True),flush=True); s.delete(); print('END',flush=True)",
 'nonunit_unsat_proof':"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2],[-1,2],[1,-2],[-1,-2]],with_proof=True); print(s.solve(),s.get_proof(),flush=True); s.delete(); print('END',flush=True)"
}
out=[]
for name,code in programs.items():
    child=subprocess.run([python,'-X','utf8','-B','-c',code],capture_output=True,text=True);out.append({'name':name,'returncode':child.returncode,'stdout':child.stdout,'stderr':child.stderr})
(P/'fixed_package_probe.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
