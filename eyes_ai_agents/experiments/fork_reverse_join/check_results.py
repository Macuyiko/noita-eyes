"""Check pinned verdict files, key replays, coverage arithmetic and control symmetry."""
from run import *


def main():
    a,b,c=[json.loads((D/f).read_bytes()) for f in ('result.json','audit.json','grid.json')];locs={f.name:f for f in [FILE,OLD/'open_joint_masks.u32.gz',OLD/'opening_result.json']}
    for receipt in (a,b,c):
        for key,digest in receipt['hashes'].items():assert H(locs.get(key,D/key).read_bytes())==digest,key
    report={}
    for name,op,rs,lf,ins,rt,ids,truth in datasets():
        p=a['cases'][name];q=b['cases'][name];g=c['cases'][name]['0'];lib=gzip.decompress((D/f'{name}_library.gz').read_bytes());assert H(lib)==p['library_sha'];records=[tuple(map(int,l.split())) for l in lib.splitlines()];assert len(set(records))==len(records) and [sum(z==v for z,_ in records) for v in (0,1)]==p['library_modes']
        for receipt,field,fn in [(p,'status_sha','status'),(q,'sha','audit_status')]:
            buf=gzip.decompress((D/f'{name}_{fn}.gz').read_bytes());assert H(buf)==receipt[field];rows=[list(map(int,l.split())) for l in buf.splitlines()];assert [r[0] for r in rows]==ids
            if not truth:assert all(r[1]==0 for r in rows)
        for h in p['witnesses']:assert validate(op,rs,lf,ins,rt,h['mask'],h['prefix'],h['mode'],h['suffix'],h['fork'])==h['initial']
        for flag,v in c['cases'][name].items():
            blob=gzip.decompress((D/f'{name}_root{flag}.gz').read_bytes());rows=[list(map(int,l.split())) for l in blob.splitlines()];assert H(blob)==v['sha'] and len(rows)==v['arms'][0];assert [sum(r[i] for r in rows) for i in range(1,9)]==v['counts'];assert v['arms'][0]*v['arms'][1]==v['counts'][0]+v['unvisited'];assert v['complete_negative']==(v['unvisited']==0 and v['counts'][-2:]==[0,0]);
        if truth:assert p['witnesses'] and q['status'][1]>0
        else:assert g['complete_negative'] and not g['survivor']
        report[name]={'initial_tapes':len(ids),'physical_replayed':len(p['witnesses']),'fork_only_negative':g['complete_negative']}
    assert c['cases']['Eyes']['0']['sha']==c['cases']['rename']['0']['sha'];files=['result.json','audit.json','grid.json','check_results.py','RESULTS.md'];(D/'checks.json').write_text(json.dumps(dict(cases=report,hashes={f:H((D/f).read_bytes()) for f in files}),indent=2));print('Verdicts, coverage, controls and hashes verified.')

if __name__=='__main__':main()
