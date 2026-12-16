from pathlib import Path
HERE=Path(__file__).resolve().parent
old=HERE.parent/'r3_shared_prefix'
prior=HERE.parent/'r3_trigger_domains'
dead={tuple(map(int,l.split()[:3])) for f in [old/'eyes.out',old/'rev.out',prior/'two.out'] for l in f.read_text().splitlines() if l.endswith(' 0')}
dead.update(tuple(map(int,l.split()[:3])) for f in (8,12,16) for l in (old/f'fork{f}.out').read_text().splitlines() if l.split()[-2]=='0')
jobs=[l for l in (old/'eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3])) not in dead]
assert len(jobs)==191
(HERE/'eyes.jobs').write_text('\n'.join(jobs))
(HERE/'eyes.in').write_bytes((old/'eyes.in').read_bytes())
for src in old.glob('plant*.in'):
    (HERE/src.name).write_bytes(src.read_bytes())
    src=src.with_suffix('.jobs')
    (HERE/src.name).write_bytes(src.read_bytes())
