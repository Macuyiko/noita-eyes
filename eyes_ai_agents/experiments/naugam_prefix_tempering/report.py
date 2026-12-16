import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    summary='\n'.join(f"| {v['tag']} | {v['best_energy']} | {v['global_rounds']} | {v['proposals']} | {v['seconds']:.3f} | {v['source_root_matches']} |"for v in a['outcomes'])
    stages=[]
    for case in a['outcomes']:
        stages.extend(f"| {case['tag']} | {s['horizon']} | {s['cells']} | {s['rounds']} | {s['prefix_best']} | {s['full_best']} |"for s in case['stages'])
    report=f'''# Prefix-continuation recovery still fails on both83-card sources

The new staged objective reaches valid short-prefix fits, but NEITHER
83-card control recovers a full key. Exposed899000best142illegal reads,
fresh912000best146; both exactroot/all1036head gates FALSE. Actual Eyes
optimizer UNRUN. These are boundedheuristic failures, not cipher/parameter
exclusions or recovered plaintext. Full puzzle remains unsolved.

| Control | Full illegal reads | Rounds | Proposals | Seconds | True root positions |
|---|---:|---:|---:|---:|---:|
{summary}

The600-second guards were not reached; each phase stopped according to
its preset prefixzero/32round rule. Maximum256rounds/67108864proposals
percase matched N911's maximum, but actual work was lower because early
stages stopped. No extension, temperature change, extra stage or new
start after evaluation. Sixteenprocessworkers configured; no claim of
16sustained fully busy CPUs or a general runtime ranking.

Hypothesis: full-data virtual-error fitness can reward later reads on a
trajectory that already made an illegal operation. The new procedure
first trains on explicit short body prefixes, then extends horizons
[4,8,16,24,40,64,96,144], with32rounds maximum perphase. Same83D33
RIGHTS8K41/publicfirst83/commonroot, unchanged nativeC/DLL/wrapper and
T=.25*32^(i/15),16384proposal batches. Same starts911100+i/native streams
911200+i/exchange911999asN911. No words, input-chart assumption or keypins.

| Control | Body horizon | Cells scored by phase | Rounds | Phase best | Full best so far |
|---|---:|---:|---:|---:|---:|
{chr(10).join(stages)}

Control0fits through24bodycells/panel but stalls at40. Control1fits through
40bodycells/panel (369cellsincludingheaders) but stalls at64. These partial
fits do NOTidentify the full deck or message. The horizon40zero for the
freshsource coincides with a full-corpus best290illegal reads at that
point. A stage fit is not a source-recovery success or an unseen prediction.

Every stage advances after a complete round finds any prefixzero ORafter
32rounds evenwhen nonzero, exactly as frozen beforehand. ALLcurrent roots
and temperature RNGstreams carry into the nextphase; prefix energies are
recomputed, not roots replaced with selectedbests. Exchanges use ONLYthat
stage energy. Allcurrent/batchbest roots are also scored on full1036for
bookkeeping/finalselection/earlyfullzero; those scores never steer exchanges
or the nextpopulation. Thus fullCTis used in selection; no blind holdout
or statistical forecast is claimed. Finalhorizon144containsALL1036cells.
No silenttruncation or benchmark substitution occurred.

Oldsource899000is byte-identical to N911. Its142versus158there and21true
root positions versus1there are descriptive results on ONEexposedpaired
case, not general algorithm efficacy, plaintext accuracy or significance.
Both selected roots remain INVALIDunder the cipher. Fresh912000supplies
an additional unfitted test, with uniformrandomroot/nonceheads41..49,
safe distinct sibling heads preserving all36actual pair common-prefix
lengths, followed by IIDrandomtails. CTrecurrence patterns NOTmatched.
One seed/no resampling, all83BODYlabels/41BODYheads/full1036. Independent
stationary regeneration replays root, every RNGchoice, all inputs and CT.
No true keys or source-specific unknown words in optimizer requests.

Preflight checks1600seededprefix scores against literal physics plus true
source zero and fullreplays. Independent finalaudit checks ALL8000batch
current/best roots at BOTHstage/fullfitness, everystagepopulationcarry,
RNGcontinuity, globalparity, prefix/fullzero stop rule and exchange using
PREFIXenergies. No implicit best-root warmstart or GTbased stagechoice.
Counts are4224/3776batchendpoints percontrol, total8000, with
two independent objective evaluations each. Audit does NOTreexecute every
productionproposal; unchanged sampler's1000proposal oracle is inherited
with pinned C/DLL/preflight hashes. Audit{a['seconds']:.3f}s, allvalid.

Exact corpus/source/key/words/CT/code/start/horizon/binary/result hashes
in manifest/result/audit. FullsolecorpusSHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Allactualdataalreadyexposed; raw0based/header-inclusive/half-open. No
actual fit, language/key/plaintext identification or historical solution.

Commands: uv.exe run --no-project python -B
experiments/naugam_prefix_tempering/preflight.py, run.py, check.py, report.py.
Do not extend these failed phases or replace their stopping rule after
the fact and call it the same successful experiment.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N911,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N912','Fixed prefix-continuation parallel-tempering83recovery fails two controls','UNRESOLVED',
         'NEWobjectivecurriculum notlongerN911: same83D33RIGHTS8K41/full83first/commonroot/noPTwords/pins/language/C-DLL-wrapper; bodyhorizons4,8,16,24,40,64,96,144;32rounds/stage16T/16384batch, max67m/case600guard. SameN911starts/native/exchange seeds, carryALLcurrentroots+RNG/recomputeprefixE, advanceonprefixzeroor32roundsevennonzero; fullEbookkeeping/finalselection ONLYnotexchange/popselection. Fullsole1036retained/final144ALLcells. BOTHcontrols alwaysrun: byte899000132rounds34231981proposals10.410s/best142/21GTpositions; fresh912000118rounds30369355proposals9.456s/best146/8GTpositions. Bothfullkey+1036headgatesFALSE=>actualUNRUN, notexclusion. Prefixzeroonlythrough24/40 notfullkey orheldoutforecast; oldpaired142vs158notgeneralranking. Freshuniformroot/safe-prefixtrie preserves36actualLCPs/83bodylabels41heads, independentfullRNG/root/input/CTregen.1600prefixscorecontrols; ALL8000batchcurrent-best stageANDfullscores/carry/RNG/globalparity/stop/exchanges independentlyauditPASS; notallproductionproposalreplay. No after-result stages/temp/seed/budgetchanges, GThints, actualfit, PTlanguagekeyhistoricsolution. Allactualpreexposed/raw0coords. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_prefix_tempering/RESULTS.md',
         'No longerfailedprefixstages or arbitrarywordlist rescue. Different identifying assumptions/information may be needed; e.g separatelydeclared nonuniforminput prior requires matchingfreshcontrols and no hiddenlanguagefacts, not uniformsourcefailureasactualexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N912',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
