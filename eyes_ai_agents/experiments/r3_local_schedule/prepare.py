from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
old=HERE.parent/'r3_oracle_spaces'
for name in ('eyes.in','eyes.jobs'):
    (HERE/name).write_bytes((old/name).read_bytes())
records=json.loads((old/'result.json').read_text())['cases']
jobs={tuple(map(int,l.split()[:2])):tuple(map(int,l.split()[2:])) for l in (old/'eyes.jobs').read_text().splitlines()}
length=7
for r in records:
    i,s,k=r['family'],r['stride'],r['width'];tag=f"control{i}_{r['trial']}"
    (HERE/f'{tag}.in').write_text('\n'.join(' '.join(map(str,[len(a),*a])) for a in r['cipher']))
    (HERE/f'{tag}.jobs').write_text(' '.join(map(str,[i,s,k,*jobs[i,s][1:]])))
    (HERE/f'{tag}.known').write_text('\n'.join(' '.join(str(int(h==0)) for h in w) for w in r['words']))
