from track import *
def audit():
    c=[r[1:] for r in load_corpus().values()]
    prefix=[r[:28] for r in c]
    config={(i,s):(width,G) for line in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() for i,s,width,*G in [map(int,line.split())]}
    verified={}
    for p in sorted(HERE.glob('*.checked')):
        tag=p.stem
        assert 's VERIFIED' in p.read_text()
        data=json.loads((HERE/(tag+'.json')).read_text())
        i,s,k=[data[x] for x in ('family','stride','width')]
        _,G=config[i,s]
        E=Encoder(prefix,k,s,G)
        for x in data['labels']:E.track(x)
        clauses=''.join(' '.join(map(str,a))+' 0\n' for a in E.clauses)
        with (HERE/(tag+'.cnf')).open() as f:
            assert f.read()==f'p cnf {E.vars} {len(E.clauses)}\n'+clauses
        if tag.startswith('wide'):verified[i]=[s,k]
    assert verified=={1:[23,18],2:[42,8],3:[13,11],4:[22,8]}
    out={}
    for i in range(1,5):
        record=json.loads((HERE/f'eyes{i}_28.json').read_text())
        s,k=record['s'],record['k'];G=config[i,s][1]
        status=record['results'][-1]
        assert status['status'] and status['labels']==83 and verify(status['key'],prefix,k,s,G) is not None
        lengths=[]
        for r in c:
            end=28
            while end<len(r) and verify(status['key'],[r[:end+1]],k,s,G) is not None:end+=1
            lengths.append(end)
        out[i]=lengths
        data=json.loads((HERE/f'control{i}.json').read_text())
        spec=json.loads((HERE/f'cert{i}.json').read_text())
        s,k=spec['stride'],spec['width'];G=config[i,s][1]
        assert verify(data['key'],data['cipher'],k,s,G)==data['words']
    files=[p for p in HERE.iterdir() if p.is_file() and p.name not in ('result.json','registration.json') and p.suffix in ('.py','.json','.cnf','.drat','.checked','.log')]
    files.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_local_schedule/eyes.jobs'])
    (HERE/'result.json').write_text(json.dumps(dict(certified=verified,kn37_prefix_replay=out,
        sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files},coordinates='zero-based header-inclusive half-open'),indent=2))
    print(verified,out)
if __name__=='__main__':audit()
