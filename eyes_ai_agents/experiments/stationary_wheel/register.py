import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((HERE/'results/audit.json').read_text());ix=json.loads((HERE/'results/index.json').read_text());assert a['status']=='PASS_STATIONARY_ORDERING_CAPABILITY_AUDIT' and a['index_sha256']==sha(HERE/'results/index.json') and a['code_sha256']==sha(HERE/'check.py')
assert ix['performed']==['plant0','plant1'] and not ix['capability_gate'] and ix['actual_fits']==0 and len(ix['unrun'])==6
results=[json.loads((HERE/'results'/n/'result.json').read_text()) for n in ix['performed']]
assert all(r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and not r['evaluation']['gate'] for r in results)
correct='/'.join(str(r['evaluation']['correct']) for r in results);invalid='/'.join(str(r['evaluation']['invalid']) for r in results);errors='/'.join(f"{r['evaluation']['oracle_translation_min_mean_circular_error']:.6f}" for r in results);process=sum(r['elapsed_seconds'] for r in results);proposals=sum(r['fit']['proposals'] for r in results)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N128'
entry=['N129','Supplied114ring stationary circulant output-order recovery capability','OBSERVED',
       'FIRST2freshplantsGATEFAIL/correctprefix-suffix'+correct+';invalid'+invalid+';remaining2original+4conjugateworkersUNRUN/ZEROactualfits. IIDuniform37charASSUMPTION=>knownstationaryone-steppairkernelNOToutputMarkov/Noitalanguagefact/independentedges. Spectralright-eigenphase+8x250kposition-swaps;all83shiftsofall8retainedmaps prefixphysicalselection/664candidatesfit. '+str(proposals)+'proposals/allnormalexit0reaped/'+f'{process:.6f}'+'summedprocesss/no90worker120parentcap. TruthqscoreBETTERthanallretainedbothcases=>missedknownbetterstatesNOTglobalopt/identification. OracletranslationMEANcircularerrors'+errors+'AFTERfreeze/NOTrecoveredphase/plaintext. Independentlinearsystempi-vspower96iterations/jointflow,8288givenkeycells/16profiles1328phasecandidates/RNGendpoints/eigen/source-selection-codec-budget-hash/3damagesPASS.1728delta/2048CPUcompiledtraces1.03e-12/3tiedbestmapdifferencesdisclosed.4canonicalconjugaciesNOTnativefits/significance. SuppliedcommunityringNOTNoitakey;full1036unchanged/688prefix348suffix/retrospective/no historicalkey-language-meaning-solution/familyexclusion. AuditSHA256'+sha(HERE/'results/audit.json')+'.',
       'experiments/stationary_wheel/RESULTS.md','Substantively coupled globally valid inference with fresh full recovery gates or independent construction evidence; not extra annealing/time/seeds, oracle phase alignment or approximate circular order as recovered plaintext, stationary composite score as full likelihood, or N128/N129failures as arbitrary-wheel exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N129 failed plaintext recovery recorded; no actual fit/exclusion/solution.')
