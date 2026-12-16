"""Prove that excluding every second-head case contradicts just the original opening clauses."""
import json
import subprocess
from pathlib import Path
from run import HERE,ROOT,BASE,TOOLS,CERT,sha,units

def main():
    schema=json.loads((BASE/'actual_schema.json').read_text())
    p,d,s,k=schema['parameter']
    w=(p-1).bit_length()
    prefix=p*((1<<w)-p)+p*(p-1)//2*(4*w+1)
    stride=3*k-3+2*k*w+2*p+8*k*w
    assert prefix+len(schema['edges'])*stride==schema['clauses']
    selected={e for path in schema['paths'] for e in path[:2]}
    assert len(selected)==18
    folder=HERE/'cover'
    folder.mkdir(exist_ok=True)
    path=folder/'cover.cnf'
    with path.open('wb') as out,(BASE/'actual.cnf').open('rb') as f:
        next(f)
        out.write(f'p cnf {schema["variables"]} {prefix+18*stride+41}\n'.encode())
        for j,line in enumerate(f):
            if j<prefix or (j-prefix)//stride in selected:out.write(line)
        for q in range(41):
            u=[-v for v in units(schema,q)]
            out.write((' '.join(map(str,u))+' 0\n').encode())
    # No corpus clauses are strengthened. Appended clauses only say none of the 41 cases holds.
    image=json.loads((CERT/'result.json').read_text())['image']
    base=['docker','run','--rm','--cpus=1','--memory=5g','--mount',f'type=bind,source={folder},target=/out','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint']
    with (folder/'solve.log').open('wb') as f:
        rc=subprocess.run(base+['timeout',image,'120','/opt/painless/solvers/cadical/build/cadical','--lrat','/out/cover.cnf','/out/cover.lrat'],stdout=f,stderr=subprocess.STDOUT,timeout=140).returncode
    checked=False
    if rc==20:
        with (folder/'check.log').open('wb') as f:
            rc2=subprocess.run(base+['/tools/lrat-trim',image,'/out/cover.cnf','/out/cover.lrat'],stdout=f,stderr=subprocess.STDOUT,timeout=60).returncode
        checked=rc2==20 and 's VERIFIED' in (folder/'check.log').read_text()
    (folder/'result.json').write_text(json.dumps(dict(rc=rc,verified=checked,cnf_sha256=sha(path),proof_sha256=sha(folder/'cover.lrat') if checked else None),indent=2))
    print(rc,checked,flush=True)
if __name__=='__main__':
    main()
