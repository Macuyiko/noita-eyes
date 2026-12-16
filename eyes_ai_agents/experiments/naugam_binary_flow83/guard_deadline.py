"""Bind the external deadline to the actual interpreter handle, not uv's stub."""
import ctypes as C
from ctypes import wintypes as W
import json
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
open_process=C.windll.kernel32.OpenProcess
open_process.argtypes=[W.DWORD,W.BOOL,W.DWORD]; open_process.restype=W.HANDLE
times=C.windll.kernel32.GetProcessTimes
times.argtypes=[W.HANDLE]+[C.POINTER(W.FILETIME)]*4; times.restype=W.BOOL
exit_code=C.windll.kernel32.GetExitCodeProcess
exit_code.argtypes=[W.HANDLE,C.POINTER(W.DWORD)]; exit_code.restype=W.BOOL
terminate=C.windll.kernel32.TerminateProcess
terminate.argtypes=[W.HANDLE,W.UINT]; terminate.restype=W.BOOL

def main():
    case,pid=map(int,sys.argv[1:]); handle=open_process(0x1000|1,False,pid); assert handle
    fields=[W.FILETIME() for _ in range(4)]; assert times(handle,*[C.byref(f) for f in fields])
    created=((fields[0].dwHighDateTime<<32)+fields[0].dwLowDateTime)/10**7-11644473600
    initial_age=time.time()-created; stopped=False
    while True:
        code=W.DWORD(); assert exit_code(handle,C.byref(code))
        if code.value!=259: break
        if time.time()-created>=780:
            assert terminate(handle,4); stopped=True
        time.sleep(1)
    C.windll.kernel32.CloseHandle(W.HANDLE(handle))
    result=dict(case=case,native_pid=pid,initial_age=initial_age,terminal_age=time.time()-created,
                stopped=stopped,exitcode=int(code.value),deadline_seconds=780)
    (HERE/f'native{case}_deadline.json').write_text(json.dumps(result,indent=2)+'\n'); print(result,flush=True)

if __name__=='__main__': main()
