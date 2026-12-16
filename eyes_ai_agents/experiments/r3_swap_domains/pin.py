from run import HERE, ROOT
import hashlib
import json
import math

assert len((HERE/'control.out').read_text().splitlines()) == 7
assert all(line.endswith(' 1') for line in (HERE/'control.out').read_text().splitlines())
rows = [line.split() for line in (HERE/'max.out').read_text().splitlines()]
assert sum(int(r[2]) for r in rows) == 82*math.comb(83,2)-82
assert sum(int(r[3]) for r in rows) == 1733
paths = [p for p in HERE.iterdir() if p.suffix in ('.py','.in','.jobs','.out','.cpp','.json') and p.name not in ('result.json','registration.json')]
paths.append(ROOT/'data/corpus.json')
out = dict(maximum_window_cases=278964, unresolved_after_exact_trigger_filter=0, relaxed_survivors=1733,
           coordinates='zero-based, header-inclusive, half-open',
           sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
(HERE/'result.json').write_text(json.dumps(out,indent=2))

