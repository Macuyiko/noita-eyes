"""Validate the actual owned process-tree kill/reap path before new fits."""
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent


def absent(pid):
    query=subprocess.run(['tasklist','/FI',f'PID eq {pid}','/FO','CSV','/NH'],capture_output=True,text=True)
    assert query.returncode==0
    rows=list(csv.reader(query.stdout.splitlines()))
    return not any(len(row)>1 and row[1]==str(pid) for row in rows),query.stdout


def main():
    assert os.name=='nt','this exact process-tree watchdog test is Windows-specific'
    out=HERE/'results';out.mkdir(exist_ok=True)
    records=[{'deadline':0,'process_launched':False,'reason':'zero policy returns before Popen'}]
    for seconds in [1,7]:
        folder=out/f'budget_{seconds}';folder.mkdir()
        start=time.monotonic()
        process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'budget_child.py'),'root',str(folder)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
        try:process.communicate(timeout=seconds)
        except subprocess.TimeoutExpired:
            assert process.poll() is None
            kill=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True)
            stdout,stderr=process.communicate(timeout=10)
        else:raise AssertionError('CPU-spin fixture unexpectedly completed')
        elapsed=time.monotonic()-start
        assert kill.returncode==0 and process.poll() is not None
        leaf=json.loads((folder/'leaf.json').read_text());root=json.loads((folder/'root.json').read_text())
        leaf_absent,leaf_query=absent(leaf['pid']);root_absent,root_query=absent(root['pid'])
        assert leaf_absent and root_absent
        records.append({'deadline':seconds,'process_launched':True,'elapsed':elapsed,'reaped':True,
                        'exitcode':process.returncode,'kill_exitcode':kill.returncode,
                        'root_launcher_pid':process.pid,'root_actual_pid':root['pid'],'leaf_actual_pid':leaf['pid'],
                        'root_absent':root_absent,'leaf_absent':leaf_absent,
                        'kill_stdout':kill.stdout,'kill_stderr':kill.stderr,'stdout':stdout,'stderr':stderr,
                        'root_query':root_query,'leaf_query':leaf_query})
    start=time.monotonic();normal=subprocess.run([sys.executable,'-X','utf8','-B','-c','print(1)'],capture_output=True,text=True,timeout=7)
    assert normal.returncode==0 and normal.stdout.strip()=='1'
    result={'status':'PASS','records':records,'normal':{'exitcode':normal.returncode,'stdout':normal.stdout,'elapsed':time.monotonic()-start},
            'code_hashes':{p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['budget_child.py','budget_check.py']},
            'scope':'Owned CPU-spin descendant OS termination, actual PID absence/reaping; not native branch proof.'}
    with (out/'budget.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print('PASS0no-launch;1/7second owned trees killed/reaped, actual roots/leaves absent; normal return.',flush=True)


if __name__=='__main__':main()
