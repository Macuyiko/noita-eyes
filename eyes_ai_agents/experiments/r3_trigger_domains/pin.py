from audit import *
expected={}
for i,s,k,h in read('frontier.out'):
    expected[i,s,h-1]=0
    if h<=k:expected[i,s,h]=1
done=read('frontier_check.out')
assert len(done)==len(expected) and {r[:3]:r[3] for r in done}==expected
front=read('frontier.out')
summary=[dict(
    family=i, exclusions=counts[i,0]+sum(v[0]==i for v in dead),
    survivor_width_min=min(h for f,s,k,h in front if f==i and h<=k),
    width27_survivors=sum(f==i and h<=27<=k for f,s,k,h in front),
    width37_survivors=sum(f==i and h<=37<=k for f,s,k,h in front)
) for i in range(5)]
files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.jobs','.in','.out','.json') and p.name not in ('registration.json','result.json')]
files.append(ROOT/'data/corpus.json')
(HERE/'result.json').write_text(json.dumps(dict(summary=summary,coordinates='zero-based header-inclusive half-open',
sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
print(summary)
