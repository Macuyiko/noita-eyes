import itertools,json,math,time
from core import HERE,ROOT,call,loadlib,save,sha,decode,check_suffix

def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter();lib=loadlib()
    previous=json.loads((ROOT/'experiments/naugam_carrier_channels/preflight.json').read_bytes());reports=[]
    fixtures=[c['fixture']for c in previous['cases']]
    fixtures.extend([dict(parameter=[3,1,0,2],rows=[[0],[1]]),dict(parameter=[4,2,1,2],rows=[[3,0],[1,2]])])
    total=0
    for i,case in enumerate(fixtures):
        rows=case['rows'];param=case['parameter'];p=param[0];expected=bytearray(math.factorial(p))
        for rank,key in enumerate(itertools.permutations(range(p))):
            total+=1
            if decode(rows,key,param)is not None:expected[rank]=1
        modes=[]
        for prune in [False,True]:
            path=HERE/f'tiny{i}_suffix.bin'
            rec=call(lib,rows,param,enumerate=True,prune=prune,dump=path if prune else None)
            assert rec['status']in [0,1]and rec['mask']==expected,(i,prune,rec['status'])
            rec.pop('mask');modes.append(rec)
        checked=check_suffix(path,rows,param)
        if i==0:
            pieces=[call(lib,rows,param,enumerate=True,job=j,jobs=16)for j in range(16)]
            coverage=bytearray(len(expected))
            for rec in pieces:
                assert rec['status']in [0,1]
                for j,v in enumerate(rec['mask']):coverage[j]+=v
            assert coverage==expected
        reports.append(dict(fixture=case,valid_keys=int(sum(expected)),modes=modes,suffix=checked))
        print('EXACT',i,'keys',sum(expected),'nodes',modes[-1]['nodes'],flush=True)
    assert total==16230
    save('preflight.json',dict(status='PASS',root_permutations=total,cases=reports,partition16_disjoint_union=True,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'PLAN.md',HERE/'search.c',HERE/'search.dll',HERE/'build.json',HERE/'core.py',HERE/'preflight.py']}))
if __name__=='__main__':main()
