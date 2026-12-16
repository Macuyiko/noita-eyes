"""Read authoritative child status without treating failure as success."""
import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
child=subprocess.run([str(P/'.venv/Scripts/python.exe'),'-X','utf8','-B','-c',"from pysat.solvers import Glucose3; s=Glucose3(bootstrap_with=[[1,2],[-1,2]],with_proof=True); print('LIMITED',s.solve_limited(expect_interrupt=True),flush=True); s.delete(); print('END',flush=True)"],capture_output=True,text=True)
out={'child_returncode':child.returncode,'stdout':child.stdout,'stderr':child.stderr,'scope':'Status probe only; returncode preserved, no child success assertion.'}
(P/'supervisor_probe.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
