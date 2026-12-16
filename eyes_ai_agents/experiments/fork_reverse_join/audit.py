from run import *


def main():
    first=json.loads((D/'result.json').read_bytes());report=dict(hashes={f:H((D/f).read_bytes()) for f in ['result.json','independent.cpp','audit.py','AUDIT_PLAN.md']},cases={})
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp);cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],timeout=420,text=True)
        (t/'c.cpp').write_bytes((D/'independent.cpp').read_bytes());cmd('g++','-O3','-std=c++17','-fopenmp','c.cpp','-o','check')
        for name,op,rs,lft,ins,rgt,ids,truth in datasets():
            data=' '.join(map(str,op+sum(rs,[])+sum(lft,[])+[ins]+sum(rgt,[])));t.joinpath('data').write_text(data);prior=first['cases'][name];assert H(data.encode())==prior['input_sha'];rec={};report['cases'][name]=rec
            if truth:
                for key in [truth[:4],*((h['mask'],h['prefix'],h['mode'],h['suffix']) for h in prior['witnesses'])]:
                    code,pre,z,suf=key;flags=pre|(suf<<17);t.joinpath('masks').write_bytes(array.array('I',[code]).tobytes());cmd('/w/check',100,flags%2**18,((flags>>18)<<1)|z);q=list(map(int,t.joinpath('checkout').read_text().split()));assert q[:2]==[code,1] and q[-2:]==[flags%2**18,((flags>>18)<<1)|z]
            t.joinpath('masks').write_bytes(array.array('I',ids).tobytes());now=time.monotonic();cmd('/w/check',300);out=t.joinpath('checkout').read_bytes();rows=[list(map(int,l.split())) for l in out.splitlines()];assert [r[0] for r in rows]==ids and (not truth or not any(r[:2]==[truth[0],0] for r in rows))
            # Every feasible original 16-bit suffix has a viable 15-bit suffix
            # in the less constrained independent projection (one fewer left read).
            lib=gzip.decompress((D/f'{name}_library.gz').read_bytes());assert H(lib)==prior['library_sha'];short=set(map(int,t.joinpath('checklib').read_text().split()));assert all(((m>>1)*2+z) in short for z,m in (map(int,l.split()) for l in lib.splitlines()))
            (D/f'{name}_audit_status.gz').write_bytes(gzip.compress(out,mtime=0));rec.update(seconds=round(time.monotonic()-now,2),sha=H(out),status=[sum(r[1]==i for r in rows) for i in range(4)],work=[sum(r[i] for r in rows) for i in range(2,5)],suffixes=len(short));print(name,rec,flush=True);(D/'audit.json').write_text(json.dumps(report,indent=1))

if __name__=='__main__':main()
