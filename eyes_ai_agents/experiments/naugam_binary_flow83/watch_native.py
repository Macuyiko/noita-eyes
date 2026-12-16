"""Supplement the frozen parent's launcher-only metrics; never restart work."""
import ctypes as C
from ctypes import wintypes as W
import json
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
# Load resource structure definitions without importing the frozen parent as run.
import importlib.util
spec=importlib.util.spec_from_file_location('frozen_parent',HERE/'run.py')
parent=importlib.util.module_from_spec(spec); spec.loader.exec_module(parent)
Open=C.windll.kernel32.OpenProcess; Open.argtypes=[W.DWORD,W.BOOL,W.DWORD]; Open.restype=W.HANDLE
Exit=C.windll.kernel32.GetExitCodeProcess; Exit.argtypes=[W.HANDLE,C.POINTER(W.DWORD)]; Exit.restype=W.BOOL
Terminate=C.windll.kernel32.TerminateProcess; Terminate.argtypes=[W.HANDLE,W.UINT]; Terminate.restype=W.BOOL
Close=C.windll.kernel32.CloseHandle; Close.argtypes=[W.HANDLE]

def main():
    case=int(sys.argv[1]); pid=int(sys.argv[2]); handle=Open(0x1000|0x0001,False,pid); assert handle
    class Process: _handle=handle
    process=Process(); start=time.monotonic(); count=0; peak=0; max_private=0; reason=None; final=None
    with (HERE/f'native{case}_resources.jsonl').open('w',encoding='utf-8') as f:
        while True:
            status=W.DWORD(); assert Exit(handle,C.byref(status))
            if status.value!=259: final=int(status.value); break
            row=parent.sample(process,start)
            if row:
                count+=1; peak=max(peak,row['peak_rss']); max_private=max(max_private,row['private'])
                row['pid']=pid; f.write(json.dumps(row)+'\n'); f.flush()
                if row['rss']>=32*2**30: reason='NATIVE_RSS_32_GiB'
                elif row['private']>=40*2**30: reason='NATIVE_PRIVATE_40_GiB'
                elif row['available']<8*2**30: reason='SYSTEM_AVAILABLE_8_GiB'
                if reason:
                    assert Terminate(handle,3); time.sleep(1); continue
            time.sleep(1)
    Close(handle)
    result=dict(case=case,native_pid=pid,terminal_exitcode=final,stop_reason=reason,samples=count,
                lifetime_peak_rss=peak,observed_peak_private=max_private,watch_seconds=time.monotonic()-start,
                limitation='Native watcher starts after original wrapper-only samples; no solver restart or option change.')
    (HERE/f'native{case}_watch.json').write_text(json.dumps(result,indent=2)+'\n'); print('NATIVE WATCH TERMINAL',result,flush=True)

if __name__=='__main__': main()
