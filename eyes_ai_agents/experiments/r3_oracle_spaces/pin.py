from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def exclusions(name):
    return {tuple(map(int,l.split()[:3])) for l in (HERE/name).read_text().splitlines() if l.split()[3]=='0'}
assert len(exclusions('static28.out'))==13
assert exclusions('static28.out')==exclusions('recheck.out')
assert len((HERE/'recheck.out').read_text().splitlines())==13
files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.out','.in','.jobs','.json') and p.name not in ('registration.json','receipt.json')]
files.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_prefix_tree/seeded.cpp',ROOT/'experiments/right_update_trigger_screen/run.py'])
report=dict(coordinates='zero-based header-inclusive half-open',target_masks=158,target_jobs=188,tested=29704,static_conditional_exclusions=13,
    sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'receipt.json').write_text(json.dumps(report,indent=2))
