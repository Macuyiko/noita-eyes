from pathlib import Path
p=Path(__file__).resolve().parent
prior=[tuple(map(int,l.split())) for filename in ('eyes.out','rev.out') for l in (p/filename).read_text().splitlines()]
dead={r[:3] for r in prior if r[3]==0}
dead.update(tuple(map(int,l.split()[:3])) for l in (p/'fork8.out').read_text().splitlines() if l.split()[-2]=='0')
jobs=[l for l in (p/'eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3])) not in dead]
(p/'remaining.jobs').write_text('\n'.join(jobs))
(p/'remaining.in').write_bytes((p/'eyes.in').read_bytes())
print(len(jobs))
