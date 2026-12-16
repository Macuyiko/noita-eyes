"""Reviewed append N91/N92; preserve earlier bytes and other manifest pins."""
import csv
import hashlib
import io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];p=ROOT/'ledger.csv';m=ROOT/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())))
assert rows[-1]['id']=='N90'
entries=[['N91','No-alignment repeated-rank bank inference given center on fresh synthetic keys','OBSERVED',
 'ALL4BANKGATEFAILED:found54/51/46/47support vs19/19/19/21truebankpostfreeze;allbankswrong/coverage82/81/81/80preserved. 4freshkeys+4globalconjugationcontrols givenHonly/noalignment/q/S/plantseed/suffix;8x8restartsx20kbitflips=1280000proposals/1280064costcalls/normalexit0reaped5.191-6.570sunder180/210. Controlabstractinputs/trajectories/selectionEXACTidenticalnotindependentreplications.512tinyphysicalcosts+2708storedstates+8fullknownkeytraces/source/input/selection/budget/3damagedartifactauditPASS2b92278a;notallrejectedproposals/globaloptimum. Zeroactualfits/firstevent/order/letters/fullkeyclaim/exclusion/solution. N92laterrevealsunreachablecards/nonuniquebanks;thisfailureUNCHANGED.',
 'experiments/bank_inference/RESULTS.md','Substantively coordinated inference with justified full-span known-positive design or independent construction evidence; not more anneal/seeds/runtime as N91success, globalminimum from frozen heuristic, or suppliedH/lowerbound as full key.'],
 ['N92','Exact reachable-alphabet band and inactive-end migration key ambiguity for fixed insertion','OBSERVED',
 'MODEL-CONDITIONALTHEOREM:nonemptyS reachabilityEXACTinitialdeckintervalspan(Sunion{k});outsidecardsfixed/unemittable;overlappingcycleorbitsproveinsideallreachable. Allactualviewsfull1036/body1027/prefix946/bodyprefix937cover83=>sharedkeyspanfull:interiorkforcesS0+82,endpointkforcesoppositeendpoint.642exhaustiven1..6kS/110622orbitstates/alllabelwords/inversepositionhashauditPASS13c922ee+damagedorbit. N91plantmaxreach82/81/81/82/fullseenallmax/train82/81/81/80.8postfitdifferent-bankinactive-endmigrationkeyswithk/Stranslatedreplay8288fullsourcecells/sameH/S26/forbidcenter;notconditionalprivateplantseed. Exactbank+83coveragegateillposedforunrestrictedN91prior;failureunchanged/optimizationstillfails. No actualkey/order/lettersfit/Noitamechanism/solution.',
 'experiments/reachable_band/RESULTS.md','New full-span calibration and coordinated unknown-bank/order inference justified by observed83coverage; not resampling/repairing N91, calling unreachable-label nonidentifiability impossible Noita, or model-conditional endpoint constraint as established historical mechanism.']]
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerows(entries);after=before+buf.getvalue().encode();oldhash=hashlib.sha256(before).hexdigest().encode();newhash=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(oldhash+b'  ');line=newhash+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N91/N92 appended; original bytes/other pins preserved.')
