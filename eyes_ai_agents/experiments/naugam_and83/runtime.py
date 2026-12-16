import ctypes as C
from ctypes import wintypes as W
import json
import os
import subprocess
import sys
import sysconfig

class Counters(C.Structure):
    _fields_=[('cb',W.DWORD),('faults',W.DWORD)]+[(n,C.c_size_t) for n in
        ['peak_rss','rss','qpp','qp','qnpp','qnp','commit','peak_commit','private']]
class Memory(C.Structure):
    _fields_=[('length',W.DWORD),('load',W.DWORD)]+[(n,C.c_ulonglong) for n in
        ['total','available','total_page','available_page','total_virtual','available_virtual','extended']]
getmem=C.windll.psapi.GetProcessMemoryInfo
getmem.argtypes=[W.HANDLE,C.POINTER(Counters),W.DWORD]; getmem.restype=W.BOOL
globalmem=C.windll.kernel32.GlobalMemoryStatusEx
globalmem.argtypes=[C.POINTER(Memory)]; globalmem.restype=W.BOOL

def direct_command(script,*args):
    # Managed Windows Python may ignore PYTHONPATH via its isolated _pth file.
    # Transfer the parent's already-resolved import path without a launcher.
    paths=[os.path.abspath(p) for p in sys.path]
    bootstrap='import sys; sys.path[:]= '+repr(paths)+'; '
    if str(script)=='-c': bootstrap+='exec('+repr(args[0])+')'
    else:
        bootstrap+='import runpy; sys.argv='+repr([str(script),*map(str,args)])+'; runpy.run_path(sys.argv[0],run_name="__main__")'
    return [sys._base_executable,'-B','-c',bootstrap]
def direct_environment():
    env=os.environ.copy()
    paths=[sysconfig.get_path('purelib'),sysconfig.get_path('platlib'),env.get('PYTHONPATH','')]
    env['PYTHONPATH']=os.pathsep.join(dict.fromkeys(p for p in paths if p))
    return env

def resources(process):
    counter=Counters(); counter.cb=C.sizeof(counter); memory=Memory(); memory.length=C.sizeof(memory)
    assert getmem(W.HANDLE(process._handle),C.byref(counter),C.sizeof(counter))
    assert globalmem(C.byref(memory))
    return dict(rss=int(counter.rss),peak_rss=int(counter.peak_rss),private=int(counter.private),
                peak_commit=int(counter.peak_commit),available=int(memory.available))

def probe():
    import scipy,numpy
    program="import json,os,time,scipy,numpy; print(json.dumps({'pid':os.getpid(),'scipy':scipy.__version__,'numpy':numpy.__version__}),flush=True); time.sleep(0.5)"
    process=subprocess.Popen(direct_command('-c',program),env=direct_environment(),stdout=subprocess.PIPE,text=True)
    info=json.loads(process.stdout.readline()); metrics=resources(process)
    assert info['pid']==process.pid and info['scipy']==scipy.__version__ and info['numpy']==numpy.__version__
    assert metrics['rss']>10*2**20
    assert process.wait(timeout=10)==0
    return dict(status='PASS',popen_pid=process.pid,child=info,resources=metrics,
                command_executable=sys._base_executable,limitation='Memory probe validates this direct-base launch, not the uv launcher.')
