from run import *


def main():
    res=dict(hashes={p.name:H(p.read_bytes()) for p in [D/'FULL_PLAN.md',D/'grid.cpp',D/'independent.cpp',D/'grid.py',D/'run.py',FILE]},cases={});
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as temp:
        t=Path(temp);cmd=lambda exe,*args:subprocess.check_output(['docker','run','--rm','--cpus=12','--mount',f'type=bind,source={temp},target=/w','-w','/w','--entrypoint',exe,IMG,*map(str,args)],timeout=420,text=True)
        for fn in ['grid.cpp','independent.cpp']:(t/fn).write_bytes((D/fn).read_bytes())
        cmd('g++','-O3','-std=c++17','-fopenmp','grid.cpp','-o','grid');
        for name,op,rs,lf,ins,rt,ids,truth in datasets():
            data=' '.join(map(str,op+sum(rs,[])+sum(lf,[])+[ins]+sum(rt,[])));(t/'data').write_text(data);res['cases'][name]={}
            for use in (0,1):
                if use and res['cases'][name]['0']['complete_negative']:break
                start=time.monotonic();ws,es,lib=map(int,cmd('/w/grid',300,use,truth[0] if truth else -1).split());blob=(t/'gridStatus').read_bytes();rows=[list(map(int,l.split())) for l in blob.splitlines()];tot=[sum(r[i] for r in rows) for i in range(1,9)];rec=dict(arms=[ws,es],lib=lib,counts=tot,unvisited=ws*es-tot[0],complete_negative=(tot[0]==ws*es and tot[-2:]==[0,0]),seconds=round(time.monotonic()-start,2),sha=H(blob),survivor=(t/'gridHit').read_text().splitlines());(D/f'{name}_root{use}.gz').write_bytes(gzip.compress(blob,mtime=0));res['cases'][name][str(use)]=rec;(D/'grid.json').write_text(json.dumps(res,indent=1));print(name,use,rec,flush=True)
                if truth:assert not rec['complete_negative']

if __name__=='__main__':main()
