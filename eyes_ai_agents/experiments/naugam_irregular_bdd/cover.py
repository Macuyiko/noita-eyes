"""Certificate portfolio: cover the one-hot second head in eight disjoint groups."""
import concurrent.futures,json,subprocess,time,hashlib
from model import HERE,ROOT,sha
import sys
sys.path.insert(0,str(HERE))
from solve import PROOF
PART=HERE/'cover';PART.mkdir(exist_ok=True)
def main():
    source=HERE/'direct_actual.cnf'
    with source.open('rb') as f:
        header=f.readline().split();payload=f.read()
    assert sha(source)==json.loads((HERE/'direct_inputs.json').read_text())['direct_actual']['cnf_sha256']
    selectors=list(range(24403,24443));pos=list(range(38))+[40,80]
    assert ((' '.join(map(str,selectors))+' 0\n').encode()) in payload
    (PART/'payload').write_bytes(payload)
    script="""set -eu
i="$1"
cat /data/header /data/payload /data/group$i.unit >/tmp/input.cnf
sha256sum /tmp/input.cnf
rc=0
timeout 220 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/input.cnf /tmp/full || rc=$?
echo solve_exit $rc
[ $rc = 20 ] || exit $rc
rc=0
timeout 100 /tools/lrat-trim /tmp/input.cnf /tmp/full /data/group$i.lrat || rc=$?
[ $rc = 20 ] || exit 3
rc=0
timeout 100 /tools/lrat-trim /tmp/input.cnf /data/group$i.lrat || rc=$?
echo verify_exit $rc
exit $rc
"""
    (PART/'solve.sh').write_bytes(script.encode())
    hh=f'p cnf {int(header[2])} {int(header[3])+1}\n'.encode();(PART/'header').write_bytes(hh)
    pre=hashlib.sha256(hh);pre.update(payload)
    def case(i):
        choices=selectors[i*5:i*5+5];unit=(' '.join(map(str,choices))+' 0\n').encode()
        (PART/f'group{i}.unit').write_bytes(unit);dig=pre.copy();dig.update(unit)
        start=time.monotonic();log=PART/f'group{i}.log'
        with log.open('wb') as f:
            rc=subprocess.run(['docker','run','--rm','--name',f'eyes-n1020-cover{i}','--cpus=1','--memory=5g','--mount',f'type=bind,source={PART},target=/data','--mount',f'type=bind,source={HERE.parent/"three_slot_lrat"},target=/tools,readonly','--entrypoint','sh',PROOF,'/data/solve.sh',str(i)],stdout=f,stderr=subprocess.STDOUT,timeout=455).returncode
        text=log.read_text();assert text.startswith(dig.hexdigest())
        verified=rc==20 and text.count('s VERIFIED')==2
        assert verified or rc==124
        rec=dict(group=i,heads=pos[i*5:i*5+5],rc=rc,verified=verified,seconds=time.monotonic()-start,cnf_sha256=dig.hexdigest(),proof_sha256=sha(PART/f'group{i}.lrat') if verified else None)
        (PART/f'group{i}.json').write_text(json.dumps(rec,indent=2));print(i,rc,flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:cases=list(pool.map(case,range(8)))
    (PART/'result.json').write_text(json.dumps(cases,indent=2))
if __name__=='__main__':main()

