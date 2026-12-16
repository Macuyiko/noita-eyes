import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());C=a['outcomes'][0];control=json.loads((HERE/'control.json').read_bytes())
    # Post-selection comparison ONLY; no new fitting, energy rescoring,
    # root substitution or change to the failed original recovery gate.
    key=C['best_key'];truth=src['key'];curve=[sum(x==y for x,y in zip(key[-q:]+key[:-q]if q else key,truth))for q in range(83)]
    ia={c:i for i,c in enumerate(key)};ib={c:i for i,c in enumerate(truth)}
    diagnosis=dict(post_selection_only=True,gate_unchanged=True,raw_root_matches=C['correct_source_root_positions'],head_matches=C['source_head_matches'],
                   best_circular_root_matches=max(curve),circular_shift=curve.index(max(curve)),
                   source_D_neighbor_matches=sum(key[(ia[c]+33)%83]==truth[(ib[c]+33)%83]for c in range(83)),
                   no_new_candidate_fit_or_energy_score_evaluation=True)
    (HERE/'alignment_diagnostic.json').write_text(json.dumps(diagnosis,indent=2)+'\n')
    exchanges=sum(v[0]for v in C['edge_acceptances']);attempts=sum(v[1]for v in C['edge_acceptances'])
    table='\n'.join(f"| {i} | {v[0]} | {v[1]} |"for i,v in enumerate(C['edge_acceptances']))
    report=f'''# Full83parallel tempering does not pass the recovery gate

The N910small29-card success did NOTscale to this frozen83-card test.
Exact exposedsource899000,83D33RIGHTS8K41/full83publicfirst/commonroot/
full1036cells: after256rounds and67108864swap proposals, best energy158,
not0. Planted key and1036input heads NOTrecovered. The actual Eyes
optimizer is UNRUN because the source recovery gate failed. This is a
boundedheuristic failure, not a cipher/parameter exclusion or actual result.

The run ended at the PRESETproposal/round cap, not the600-second guard.
Elapsed{C['seconds']:.6f}s,16processworkers configured. The ten-minute
guard was not reached or exhausted. No after-result extension, seed change,
new rootstart, temperature retuning, alternate objective or warmstart.
BothnativeC/source/DLL and Python sampler wrapper are byte-identical to
N910; the29-specific source generator was never called here.

Same16fixedtemperatures .25*32^(i/15), symmetric swaps, Metropolisacceptance,
16384proposals/replica/batch, alternating adjacent exchanges. Fresh fixed
starts911100+i, native streams911200+i, exchange911999. Sourcekey only
used for preflight/finalchecking, not optimizer initialization or requests.
The run accepted5746223uphill moves and{exchanges}/{attempts}exchanges.
No inference of convergence/mixing or optimality follows from those counts.

The score is count of ILLEGALbodyhead reads in a complete virtualdecode.
158violations are NOT158wrongplaintext characters, and the remaining
reads are not established correct text. The selectedroot matches only
1of83true sourcepositions and its virtualinputstream5of1036true heads.
As a POST-SELECTIONdiagnostic (not a new fit), allowing a cyclic alignment
only raises rootpositionmatches to8; true D-neighbor links match7of83.
The selected failure is not merely the correct circular order with a
wrong orientation. The bestkey/gate/result remain unchanged. No actual
plaintext was generated or interpreted from this invalid control key.

The exact source is BYTEIDENTICALf6d4d640fc1120005a0817d1df02b13695d8ba2be67c4edeb7ba95321df66d37,
not a new random seed selected for success/failure. All83BODYlabels and41
BODYheads, actual54opening cells, secondbody input31versus14/outlier
followed by matching currenthead1. Fullknownroot/source score0and every
truehead replay beforeoptimization. Source generation/pins/knowninput
relations were not given as optimizer hints. No guessed words or language.

Preflight at n83:1000random permutations plus truekey score match literal
rotated-array physics. Deliberately impossible83body-double fixture forces
1000proposal steps; Python/nativeRNG/moves/Metropoliskeys/energies/stats
agree exactly. Allzero endpoints would require independent full physical
decode and re-encryption; none was returned. No source/corpus truncation:
source1036and entire sole data/corpus.json1036loaded, all sourcecells scored.

Independent final audit: ALL8192batch current/best permutations and scores
checked by literal physics, all1920exchange probabilities/draws/decisions/
poststates replayed, pertemperature RNGcontinuity/start/schedule/budget
checked. Fullselectedsourcekey comparison/headstream verified. The1000
nativeproposal oracle was rerun; audit does NOTindependently reexecute all
67108864production proposals. Pure native functions contain no truth/file
access. Exact compiler/build/C/DLL/source/key/word/code/domain/result hashes
are retained in build/preflight/manifest/result/audit. Audit{a['seconds']:.3f}s.

Per adjacent-temperature edge (diagnostic only; schedule unchanged):

| Edge i->i+1 | Exchanges accepted | Attempts |
|---|---:|---:|
{table}

The small29benchmark remains its original successful bounded calibration.
It is not retrospectively reclassified by this83failure, and neither test
establishes general recovery capability. OldernativeUNKNOWNfor this cipher
slice is unchanged. No actualfit/exclusion, historicalkey, plaintext,
language, heldoutprediction or solution. Allactualdataalreadyexposed;
raw0based/header-inclusive/half-open. FullcorpusSHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

Commands: uv.exe run --no-project python -B
experiments/naugam_tempering83/preflight.py, run.py, check.py, report.py.
Do not rerun this unchanged for longer and count it as a new method.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N910,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N911','Fixed parallel-tempering full83source recovery gate fails after proposal cap','UNRESOLVED',
         'Same83D33RIGHTS8K41/full83publicfirst/commonroot/noPTtieswords/pins/language. BYTEIDENTICALsource899000/sourceC-DLL-wrapper fromN910, full1036not29fixture. Same16T=.25*32^(i/15),16384swapbatch,256rounds/600betweenroundguard, starts911100+i/native911200+i/exchange911999;16workers. SourceROUND_CAP best158>0 after67108864proposals/5746223uphillmoves/27.896944s; NOT600timebudgetexhausted. Exactroot/headgateFALSE=>actualUNRUN. LowbadscoreNOTplaintextaccuracy: frozenbest1/83root5/1036heads true; postselectioncomparisononly circularmax8/Dneighbor7/no refit/gatechange.83preflight1001literal-scores+1000exactnativePythonproposaltrace; sourceGTscore0/1036replay/83labels41heads/exception-currentmatch preserved; GTnotoptimizerrequests. IndependentALL8192batchcurrent-bestkeys/scores+1920exchanges/RNG/start/budgetauditPASS; notall67mproposalreexecution. No retries/temp/objective/seed changes/nativeactualfit/heuristicfailureasmechanismexclusion. N910small29successremainsvalidNOT83capability; oldernativeUNKNOWNunchanged. Sole1036/allpreexposed/raw0coords/no PTkeylanguagehistoricsolution. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_tempering83/RESULTS.md',
         'Need structurally different recovery or identifying evidence; no unchangedlongerPT/temperaturetuning onexposedsource countedasnewsuccess, invalidvirtualheads as PT, or small29success as83gate.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N911',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
