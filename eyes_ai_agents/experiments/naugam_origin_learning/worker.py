import concurrent.futures as cf,ctypes,json,os,sys,time
from core import HERE,call,loadlib

def main():
    tag=sys.argv[1];request=json.loads((HERE/(tag+'_request.json')).read_bytes())
    assert set(request)=={'rows','parameter','seconds','nodes','jobs'}
    start=time.perf_counter();lib=loadlib();stop=ctypes.c_int(0);results=[];chosen=None
    def job(j):
        before=time.perf_counter()
        rec=call(lib,request['rows'],request['parameter'],seconds=request['seconds'],cap=request['nodes'],
                 job=j,jobs=request['jobs'],stop=stop,proof=HERE/f'{tag}_proof{j}.bin')
        rec.pop('mask');rec['seconds']=time.perf_counter()-before;return rec
    with cf.ThreadPoolExecutor(max_workers=request['jobs'])as pool:
        for future in cf.as_completed([pool.submit(job,j)for j in range(request['jobs'])]):
            rec=future.result();results.append(rec)
            if rec['status']==1 and chosen is None:chosen=rec['first_key']
    if chosen is not None:status='SAT'
    elif all(r['status']==0 for r in results):status='UNSAT'
    else:
        assert any(r['status']==2 for r in results)and not any(r['status']==3 for r in results)
        status='UNKNOWN'
    result=dict(status=status,first_key=chosen,jobs=results,pid=os.getpid(),seconds=time.perf_counter()-start)
    (HERE/(tag+'_worker.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(tag,status,'nodes',sum(r['nodes']for r in results),'seconds',result['seconds'],flush=True)
if __name__=='__main__':main()
