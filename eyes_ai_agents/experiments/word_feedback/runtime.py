import ctypes,json,os,subprocess,sys,time
from pathlib import Path
class PMC(ctypes.Structure):
    _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong)]+[(name,ctypes.c_size_t) for name in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage','PrivateUsage']]
def launch(command,label,folder,seconds=150,memory=2048*1024**2):
    start=time.monotonic();peak=0;why=None;samples=0
    requested=command[0];command=command[:];env=os.environ.copy()
    if Path(command[0]).resolve()==Path(sys.executable).resolve():
        command[0]=sys._base_executable
        env['PYTHONPATH']=os.pathsep.join(p for p in sys.path if p and 'site-packages' in p)
    with (folder/f'{label}.stdout').open('w') as so,(folder/f'{label}.stderr').open('w') as se:
        proc=subprocess.Popen(command,stdout=so,stderr=se,env=env);api=ctypes.windll.psapi.GetProcessMemoryInfo;api.argtypes=[ctypes.c_void_p,ctypes.POINTER(PMC),ctypes.c_ulong];api.restype=ctypes.c_int
        while proc.poll() is None:
            info=PMC();info.cb=ctypes.sizeof(info)
            if api(ctypes.c_void_p(int(proc._handle)),ctypes.byref(info),info.cb):samples+=1;peak=max(peak,info.PrivateUsage)
            if peak>memory:why='MEMORY_LIMIT';proc.kill();break
            if time.monotonic()-start>seconds:why='WALL_LIMIT';proc.kill();break
            time.sleep(.2)
        code=proc.wait()
    return {'pid':proc.pid,'exit_code':code,'watchdog':why,'reaped':True,'seconds':time.monotonic()-start,'sampled_private_peak':peak,'samples':samples,'parent_limit_seconds':seconds,'parent_private_limit_bytes':memory,'requested_executable':requested,'launched_executable':command[0]}
def preflight(folder):
    timecase=launch([sys.executable,'-c','import time; time.sleep(10)'],'runtime_time',folder,.4)
    memcase=launch([sys.executable,'-c','import time; x=bytearray(96*1024**2); time.sleep(10)'],'runtime_memory',folder,5,32*1024**2)
    (folder/'runtime_probes.json').write_text(json.dumps([timecase,memcase],indent=2)+'\n')
    assert timecase['watchdog']=='WALL_LIMIT' and memcase['watchdog']=='MEMORY_LIMIT' and timecase['reaped'] and memcase['reaped'];return [timecase,memcase]
