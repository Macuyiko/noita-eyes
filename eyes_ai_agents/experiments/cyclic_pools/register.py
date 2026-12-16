import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N118'
a=json.loads((HERE/'audit.json').read_text());r=json.loads((HERE/'report.json').read_text());p=json.loads((HERE/'preflight.json').read_text());assert a['status']=='PASS' and p['status']=='PASS_NECESSITY_ONLY'
assert all(v['witness_size']==31 and v['conclusion']=='EXCLUDES_K_LE_30' for v in a['actual_summary'].values())
assert a['counts']==dict(actual_pair_certificates=1860,control_pair_certificates=29760,transported_pair_certificates=29760,graphs=68,plant_pool_pairs=22401,plant_decoded_cells=16504)
entry=['N119','Fixed cyclic homophone-pool exact pair-incompatibility cap test','OBSERVED',
'EXACTconditionalNO<=30fixedcyclicpools:BOTHordinaryheader688prefixandmetadata679prefixhave31observedlabelclique/465rawpairviolationsEACH;full1036/1027diagnosticsalso31. Singleton/unboundedpoolsizes/perpanelarbitraryorders+phaseallowed;eachclassadvance1fixedorderWITHINpanel. Two membersmustalternate; E3full44,67both1/no0between proves0/1incompatible. Noalignment/LM/letters/3variants/totalencoderassumption. Preflight66157tinycyclic139324pairnecessities/1099alltinygraphoracles/16freshK26/27/29/30sources16504cells/nofalse31. IndependentALL68graphs1860actual29760control29760transportedcertificates+22401plantpairs+3damagedcertsPASS.16globalrenamingsISOMORPHIC/invarianceNOTstatisticalreplications;max83greedystarts/stop31/noexpandedbound. Solefull1036corpus/halfopencoords/retrospective/noactualkey/plaintext/language/solution;notrandomhomophony/reshuffledrounds/changingpoolrules/largeralphabets/deckexclusion. AuditSHA256'+hashlib.sha256((HERE/'audit.json').read_bytes()).hexdigest()+'.',
'experiments/cyclic_pools/RESULTS.md','Independently justified different emission/advance rule or construction evidence; not fixed-cycle cap bound as all-homophony/language exclusion, invariant controls as significance, or a compatible partition as recovered plaintext.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N119 exact fixed-cycle cap scope recorded; puzzle remains unsolved.')
