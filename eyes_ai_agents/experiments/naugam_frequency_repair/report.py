import csv,hashlib,io,json,os,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE.parent/'naugam_frequency_tempering'))
from core import sha
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    (HERE/'RESULTS.md').write_text('''# Both frequency-estimated roots resist single-swap physical repair

Neither frozen N913 candidate has a strictly improving single transposition
under the physical illegal-body-read objective. All 3403 neighbors of each
candidate were evaluated, then independently replayed with a literal rotating
array. Uniform case stays135illegal reads/two true root positions; biased case
stays37illegal reads/33true root positions. Both stop LOCAL_MINIMUM after one
scan (~0.0345/~0.0329 seconds). The 180-second and200move caps were not reached.
No key or plaintext was recovered; actual Eyes fitting remains UNRUN.

This is a new *repair diagnostic* of previously exposed estimated roots, not
a retest or reinterpretation of N913 success. Physical-only steepest descent
was previously tested in N806/807 from deliberately damaged true keys and
random keys; N809's coordinated moves also failed general recovery. Here the
initial roots come exactly from a completed frequency search, not oracle
damage or manually selected true positions. Both inputs are all1036cells,
83D33RIGHTS8K41, common root, arbitrary first83head/no plaintext ties/language.
The objective is only number of illegal body heads, not weighted fitness.
Lexicographic swap ties, strict improvements only, no sideways moves/restarts.
Both cases always run. No three-cycle/SAT rescue was added after evaluation.

A local minimum is not a global minimum, a basin-size estimate or an exclusion
of Naugam. There may be improving larger coordinated changes or non-monotone
paths. Correct individual positions in the biased candidate do not imply a
successful full key or a demonstrated generic recovery basin. The two cases
are coupled and exposed; no significance, holdout or performance generalization.

Preflight:1000seeded full83 literal/native score checks,120tiny all-root checks,
both planted roots replay0bad/allinputs. Final audit independently checks all
6806 full-length neighbor scores, complete scans/tie choices, initial hashes,
terminal keys/error counts/inputs/stop reasons. Search uses pinned N913 native
profile with zero legal costs, making its score4096*bad. No production code
was changed in N913. Exact source/key/input/native/code/result hashes are in
preflight.json/result.json/audit.json. Sole actual data/corpus.json full1036
loaded/hashchecked only, allpreexposed, raw0based/header-inclusive/half-open.
Baseline verification is consistency evidence, not a decryption claim.

Next useful solver question is whether a complete joint constraint model can
repair *estimated* bindings without treating any estimated binding as truth.
Core-guided removal of root assumptions is different from three-cycle score
descent, but would need a separate frozen correctness/recovery test. Do not
rerun an unchanged failed descent or call correct planted positions plaintext.
''')
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N913,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N914','Complete physical single-swap repair scan of frozen frequency-estimated roots','OBSERVED',
         'NEWrepairdiagnostic exposedN913estimatedkeys notneartruthdamage/randomstarts; N913UNCHANGEDfailed. SAME83D33RIGHTS8K41/commonroot/full83first/noPTtieslanguage/full1036; physicalbadONLY withpinnedprofile/DLL zerolegalcost. BothsourcesALWAYS; complete3403lexicographicswapscan each/strictimprovement/200movecap180sec/nohighermovesrescue. BothnaturallyLOCAL_MINIMUM afterONEscan .034486/.032870s: uniform135bad2truepositions,biased37bad33truepositions,zeroimprovingneighbors. No validkey/exactinputrecovery/actualfit/exclusion/globalminimum/basinclaim.1120literalnativepreflight+truekeys0/allinputreplay; independentALL6806full-lengthneighborvalues/scans/keys/ties/stops/source-native-codehash auditPASS. Noafterevalbudget/restart/SAT/threecyclerescue. Retrospectivecoupledcontrolnotfreshforecast; actualsole1036loadedhashonly/allpreexposed/raw0coords. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_frequency_repair/RESULTS.md',
         'Joint exact assumption-core repair of estimatedrootbindings would require separatelyfrozen test and oraclecorrectness; no strictswapretry, 33correctasnearlyrecovered, or conditionalfailureascipherexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    (HERE/'registration.json').write_text(json.dumps(dict(id='N914',historical_bytes_preserved=ledger.read_bytes().startswith(before),previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md')),indent=2)+'\n')
    print('Registered N914',newhash)
if __name__=='__main__':main()
