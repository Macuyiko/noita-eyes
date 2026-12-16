"""Record the Windows native-proof shutdown defect, without cipher inputs."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROGRAM = '''import json,sys
from pysat.solvers import Glucose3
proof = sys.argv[1] == "proof"
cnf = [[-v if a & (1 << (v-1)) else v for v in range(1,7)] for a in range(64)]
answers=[]
for _ in range(64):
    with Glucose3(bootstrap_with=cnf,with_proof=proof) as solver:
        answers.append(solver.solve())
print(json.dumps({"native_proof":proof,"answers":answers}))
'''


def main():
    output = ROOT / 'results/keystream_sat_runtime.json'
    assert not output.exists(), 'Preserve original runtime diagnostic'
    records = []
    for mode in ('proof', 'no-proof'):
        child = subprocess.run([sys.executable, '-B', '-c', PROGRAM, mode], capture_output=True, text=True, timeout=120)
        records.append({'mode': mode, 'returncode': child.returncode, 'stdout': child.stdout, 'stderr': child.stderr})
    report = {'schema': 'keystream-sat-runtime-diagnostic-v1', 'program': PROGRAM,
              'program_sha256': hashlib.sha256(PROGRAM.encode()).hexdigest(), 'records': records,
              'scope': '64identical six-variable Boolean contradictions,no Noita input or cipher fit.',
              'python': sys.version, 'platform': sys.platform}
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print([(x['mode'], x['returncode']) for x in records])
    assert records[1]['returncode'] == 0


if __name__ == '__main__':
    main()
