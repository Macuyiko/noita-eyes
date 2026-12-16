from column_orbit import *
import subprocess
J=Path(__file__).with_name('packet_core.json')
K=J.with_name('late_verify.json')
orig=[x['key'][1] for x in json.loads(K.read_bytes())['results'][-3:]]
import hashlib
V=Path(__file__)
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
if __name__=='__main__':
    B=V.parents[1]/'tmp/packet_components.exe'
    output=subprocess.run([B],input=''.join(' '.join(map(str,p))+'\n' for p in orig),text=True,check=True,capture_output=True)
    lines=output.stdout.splitlines()
    ps=sorted(set(tuple(map(int,l.split())) for l in lines))
    print('survivors',len(lines),len(ps),flush=True)
    digest0=digest(J)
    with J.open('rb') as f:
        f.seek(-8192,2)
        meta=json.loads('{"survivors": []'+f.read().decode().split(']], "hashes"')[-1].join([', "hashes"','']))
    meta.pop('survivors')
    meta.update(original_sha=digest0)
    V.with_name('packet_core_meta.json').write_text(json.dumps(meta))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:digest(x) for x in (J,K,V,C,V.with_name('packet_components.py'),V.with_name('packet_components.cpp'),V.with_name('packet_components.inc'))},coordinates='raw W1 E2 full, as packet_core_meta.json',count=len(lines),survivors=ps))+'\n')
