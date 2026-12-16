"""Read installed parameter names only; no native solve or parameter change."""
import hashlib
import json
from pathlib import Path
import ortools
from ortools.sat.python import cp_model

p=cp_model.CpSolver().parameters
names=[name for name in dir(p) if any(w in name.lower() for w in ['proof','drat','lrat','dump'])]
report={'ortools_version':ortools.__version__,'parameter_names':names,'native_calls':0,
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
out=Path(__file__).resolve().parent/'results/proof_parameter_inventory.json'
with out.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print(json.dumps(report,sort_keys=True))
