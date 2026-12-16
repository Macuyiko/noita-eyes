"""Correct a ledger transcription count, preserving the original recorder."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert json.loads((HERE/'results/plant1/result.json').read_text())['fit']['model_counts']['distinct_edges']==631
old=b'Shared629/628edgegapencoding';new=b'Shared629/631edgegapencoding'
recorder=HERE/'register.py';source=recorder.read_bytes();assert source.count(old)==1
with (HERE/'register_original.py').open('xb') as f:f.write(source)
updatedsource=source.replace(old,new);recorder.write_bytes(updatedsource)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert before.count(old)==1;after=before.replace(old,new)
oldhash=sha(before).encode();newhash=sha(after).encode();lines=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(oldhash+b'  ');line=newhash+line[64:];count+=1
    lines.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(lines))
receipt=dict(reason='N128ledger recorder transcribed second edge count as628; actual immutable result says631. No model/input/fit/audit/conclusion changed.',old_fragment=old.decode(),new_fragment=new.decode(),original_recorder_sha256=sha(source),corrected_recorder_sha256=sha(updatedsource),old_ledger_sha256=sha(before),corrected_ledger_sha256=sha(after),authoritative_result_sha256=sha((HERE/'results/plant1/result.json').read_bytes()))
with (HERE/'RECORD_CORRECTION.json').open('x') as f:json.dump(receipt,f,indent=2)
print('N128 ledger transcription corrected to actual629/631edges; original recorder preserved.')
