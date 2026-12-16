"""Owned two-level process-tree fixture; no cipher/solver work."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

role=sys.argv[1];folder=Path(sys.argv[2])
if role=='leaf':
    with (folder/'leaf.json').open('x',encoding='utf-8') as f:json.dump({'pid':os.getpid(),'parent_pid':os.getppid()},f)
    value=1
    while True:value=(value*1664525+1013904223)&0xffffffff
else:
    leaf=subprocess.Popen([sys.executable,'-X','utf8','-B',str(Path(__file__)), 'leaf',str(folder)])
    with (folder/'root.json').open('x',encoding='utf-8') as f:json.dump({'pid':os.getpid(),'leaf_launcher_pid':leaf.pid},f)
    while True:time.sleep(.1)
