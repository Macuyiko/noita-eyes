import csv,hashlib,io,json,os,re
from core import *

def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    lines=['| Input distribution | Illegal reads | Selected fitness | True-key fitness | True root positions | Seconds |',
           '|---|---:|---:|---:|---:|---:|']
    for o in a['outcomes']:lines.append(f"| {'Biased'if o['biased']else'Uniform'} | {o['bad']} | {o['fitness']} | {o['truth_fitness']} | {o['true_root_positions']}/83 | {o['seconds']:.3f} |")
    report='''# Frequency-guided search fails full recovery on both planted sources

Neither control recovered a valid complete key. The biased example ended
with 37 illegal body reads and 33 correct root positions; the uniform example
with 135 illegal reads and two correct root positions. Actual Eyes fitting
was deliberately UNRUN. The cipher remains unsolved.

'''+ '\n'.join(lines)+'''

This tests a new input-frequency heuristic, not another Painless run. Physical
model: 83 cards, D=33, right rotation S=8, K=41, one common root, unrestricted
first input per panel. No plaintext equalities, words, language or chart pins.
For each candidate, decode all 1036 cells virtually; sort the histogram of
legal body heads and pair with fixed descending weights
[32,20,14,12,10,8,7,6,5,4,3,2]+[1]*29 (sum 152). Score an illegal body read
at 4096 and each legal read at round(4096*(-log2(weight/152)/24)). This profiles
an unknown frequency-to-head assignment, including tied weights. These are
hypothetical weights, not empirical English or Finnish frequencies.

Both controls use the same fresh root, first inputs 41..49, complete lengths
and latent uniform draws. One transforms draws uniformly; the other uses
a private permuted weight assignment, never passed to the optimizer. A safe
prefix tree preserves all 36 actual pairwise opening common-prefix lengths;
tail inputs are IID. Prefix conditioning means the categorical objective is
a heuristic, not the exact full source likelihood. Both sources happen to
cover all 83 body labels and all 41 body heads. No resampling or coverage
conditioning was performed. Other Eyes recurrence patterns were not matched.

Each case exhausted its fixed 256 rounds and 67,108,864 proposals, using
16 process workers and 16 temperatures 4096*.25*32^(i/15). Neither reached its
600-second guard. Starts, native streams and exchange RNG were reset identically
between cases; no transferred key or source hints. Both cases always ran.
No retuning, budget extension or actual fit followed these outcomes.

The sampler records any physically valid proposal even when weighted Metropolis
would reject it. Weighted fitness is positive for the true key; fitness zero
is not the success criterion. Final selection otherwise uses weighted best,
not minimum illegal reads. All reported candidates still make illegal reads
and are not plaintext witnesses. Exact root and all-input recovery both fail.

Both true keys score better than the selected invalid keys. These runs therefore
show failure to reach a better, valid solution; they do not demonstrate an
objective preference for invalid keys. They also do not prove that the true
key globally minimizes this objective. The biased result is more encouraging
descriptively, but two coupled instances give no general efficacy claim.
Root-position accuracy is measured after selection against planted truth only.

Preflight passed 2,122 independent literal-array score comparisons, a 1,000
proposal Python/native RNG and Metropolis trace, initial-valid stopping and
rejected-valid-proposal preservation using artificial branch-test costs.
Those artificial costs never entered the production runs. An independent
stationary-slot generator reproduced every planted input, ciphertext, root,
private assignment and shared draw. Final audit checked all 16,384 current/best
batch endpoints, start states, RNG continuity, exchanges, selections and budgets.
It did not replay all 134,217,728 production proposals.

Exact corpus/source/key/input/code/binary/result hashes are recorded in
preflight.json, result.json and audit.json. Sole actual corpus remains
data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
It was loaded and hash-checked, not optimized or replaced by a fixture.
All actual data were previously exposed. Coordinates: zero-based,
header-inclusive, half-open. This bounded failure excludes no cipher family,
language, alphabet size or parameter pair.

Reproduce with uv.exe run --no-project python -B followed by
experiments/naugam_frequency_tempering/preflight.py, run.py, check.py, report.py
in an unused copy; terminal artifacts are intentionally protected from reruns.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N912,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N913','Frequency-profiled full83 parallel-tempering recovery fails paired uniform/biased controls','UNRESOLVED',
         'NEW hypothetical sorted-input-frequency fitness, not Painless retry. Same83D33RIGHTS8K41/full83first/commonroot/noPTtieswordslanguage. Rankweights32,20,14,12,10,8,7,6,5,4,3,2+29ones; legalcost round4096*(-log2(w/152)/24), illegal4096; profileunknownassignment notprivatechart. Freshpaired913000root/913001assignment/913002draws, actualprefixLCPtopology-safe, full1036/tailsuniformvsbiased/sameU/noresample; both83bodylabels41heads. Same16T4096*.25*32^(i/15), starts913100/native913200/exchange913999,256rounds67108864proposals EACH/600guard/16workers. Uniform38.037s135bad2rootmatches fitness1442897 GT1062792; biased37.228s37bad33rootmatches fitness918581 GT717881. BothGTbetter thanselected but noexactkey/head/physicalzero, neither600timeout; no objective-globalminimum claim orgeneralperformance inference. ActualUNRUN evenifsuccess perPLAN. Anyproposedphysicalzero retained evenifMHrejects; trueweightedfitnesspositive.2122literal-scorechecks+1000proposaltrace+rejectedvalidbranch PASS; stationaryindependentpairedsource/fullRNG/root/input/CT regeneration; ALL16384batchcurrent-best endpoints/exchanges/start/RNG/budget/selection auditPASS, not134mproposalreplay. Noafterevalretune/warmstart/actualfit/familylanguagekeyexclusion. Sole1036/allpreexposed/raw0coords. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_frequency_tempering/RESULTS.md',
         'Need structural recovery improvement, not interpreting37bad asvalid or expandingbudget afterevaluation. Any future frequency approach must declare assumptions and test fresh matchingcontrols; onecoupledpair not efficacy evidence.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    save('registration.json',dict(id='N913',historical_bytes_preserved=ledger.read_bytes().startswith(before),previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md')))
    print('Registered N913',newhash)
if __name__=='__main__':main()
