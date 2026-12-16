"""Use the same LRAT protocol for the separately archived external-header formula."""
from pathlib import Path
import json
import run
if __name__=='__main__':
    run.OLD=run.ROOT/'experiments/naugam_eyes_sat'
    run.HERE=Path(__file__).resolve().parent/'external'
    run.HERE.mkdir(exist_ok=True)
    (run.HERE/'prove.sh').write_bytes((run.HERE.parent/'prove.sh').read_bytes())
    run.name='eyes-n1010-external-lrat'
    run.main()
