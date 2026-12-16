import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());assert r['recovery_gate']and r['exact_key']and r['exact_heads']and src['body_labels']==29 and src['body_heads']==14
    build=json.loads((HERE/'build.json').read_bytes());assert build['dll_sha256']==sha(HERE/'anneal.dll')and build['source_sha256']==sha(HERE/'anneal.c')
    text=f'''# Parallel tempering recovers the planted29-card deck exactly

The new non-monotone recovery test succeeds on ONEsupplied n29D12S2K14
public-nonce instance. From16uninformed random permutations it recovers
the EXACT29-card source key and ALL348input heads. Best energy0after
512148proposals/two complete rounds; configured budget was64rounds /
16777216proposals /120s between-round guard. Recorded elapsed
{r['seconds']:.6f}s includes worker startup/shutdown. This is one small
calibration, NOTa benchmark comparison or established83-card capability.
No actual Eyeskey/parameter/language fitting occurred. Puzzle remains unsolved.

The scorer virtually decodes ALLobserved cards at their current actual
slots, applying swapD/RIGHTS even when a body head is outside[0,K). Every
such out-of-window read contributes one error; firstpublicnonce unrestricted.
Energy0is a full physical witness, and independent replay additionally
confirms the planted key and all true heads. Positive energy would be
invalid virtual input, NOTapproximate plaintext. No language objective,
crib, true-key-near start, hidden key restriction or regularization.

Method:16fixed temperatures0.25*32^(i/15), i0..15. Each native batch proposes
symmetric position swaps and accepts uphill moves with exp(-deltaE/T).
Every16384proposals, adjacent-temperature states exchange using the exact
Metropolis replica-exchange rule, alternating even/odd links. RNGstreams
remain at their temperatures while root/energy states move. Native batches
stop on a foundzero; parent stops only after complete round. Best-visited
state is selected mechanically before inspecting truth. No reheating,
adaptive temperatures, new objectives or post-evaluation retry.

16starts use seeds910100+i; native streams910200+i; exchange seed910999.
The run accepted45976uphill moves and10of15proposed exchanges. The exact
source was found by replica{r['best']['replica']}in round{r['best']['round']}.
These are search diagnostics, not independent cipher replications or proof
of general mixing/convergence.16workerprocesses configured; short timing
does not imply16sustained fully busy CPUs or any particular speedup.

One source seed910000, uniformly shuffled root, firstheads14..22, IIDbody
heads0..13, lengths[34,35,40,34,46,41,40,40,38]. All29BODYlabels and14
BODYheads occur. No resampling or choosing a source for recoverability.
Full source/key/input/CT deterministically regenerated and independently
replayed. This348-cell instance is an EXPLICITseparate benchmark, never
a truncated replacement for the actual1036-cell sole corpus. Entire actual
corpus was loaded/hashchecked, but not scored/fitted by this search.

Inventory: N807/N808/N809strict swap/three-cycle descent could not cross
uphill barriers, and their random-start full83sources failed. They are not
direct timing comparators for this different29-card/publicnonce source.
N827ALREADYperformed a full two-card prefix-tree calculation, and N881
tested a three-card projection. The proposed two-card reconstruction was
therefore NOTexecuted as purported new progress. This experiment instead
tests an untried Naugam non-monotone recovery recipe, not a new cipher.

NativeC pure scorer/sampler compiled once with Zig{build['version']};
compiler command/version/source/DLLhash in build.json. No key truth in
native requests or sampler state; only source ciphertext/parameters/random
current roots/temperatures/RNGstates. Static arrays support n<=83, but
83-card behavior/recovery needs its own frozen validation before target use.

Preflight checks1121source/seeded29/small5-card scores against literal
rotated-deck physics. A deliberately impossible n5body-double stream
permits a full1000proposal trace without earlyzero; independent Python
RNG/proposal/acceptance/keys/energies/counters matchnative exactly. The
native1000trace was rerun by final audit. ALL64production batch endpoint/
best states are independently rescored; all15exchange probabilities,
uniform draws, choices and postexchange states replay. Allstarts, source,
schedule/budget, selectedbest and full348heads verify. Auditdoes NOTclaim
independent replay of all512148production proposals; the fullzeroendpoint
and exactsourcekey/heads are independently verified.

The native-stream seed numbers were clarified in PLANafter preflight but
BEFOREoptimization. preflight_PLAN.md preserves the exact original hashed
text; checker verifies that sole textual change. Source, temperatures,
objective, budgets and choices were unchanged. Manifest froze the clarified
plan before any optimization; no after-result model repair or tuning.

Actualsolecorpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Alltargetdatapreviouslyexposed; raw0based/header-inclusive/half-open.
No blind historical prediction/pvalue/language/plaintext/solution claim.
Next useful gate is separately frozen full83source recovery, not immediate
promotion of this small positive to an Eyes solution.

Commands: uv.exe run --no-project python -B
experiments/naugam_tempering/preflight.py, run.py, check.py, report.py.
'''
    (HERE/'RESULTS.md').write_text(text)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N909,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N910','Fixed parallel-tempering uninformed29-card Naugam root recovery succeeds','OBSERVED',
         'NEWnonmonotone root search (notcipher/newpairprojection): one910000n29D12S2K14/publicfirst29/commonroot/348benchmark; actualsole1036loadedONLY/no actualfit.16randomrootstarts910100+i/native910200+i/exchange910999; T=.25*32^(i/15),16384swapproposals/batch/evenoddPTexchange; max64rounds120s. FULLvirtualscore illegalbodyheads/noPTtieslanguagehints. EXACTsourcekeyAND348heads recoveredenergy0after2rounds512148proposals/45976uphillaccepts/10of15exchanges;0.654882s inclstartup/16workersconfigured/no16sustainedCPUclaim. Sourceall29bodylabels14heads/noresampling; key/words/CT independentregen.1121literal-scorecontrols+1000exactnativevsPythonRNG/Metropolisproposal replay, ALL64batchbest/currentkeys+scores/exchanges independentlyauditPASS; notall512148proposals reexecuted. PreflightPLANnative-seedclarification beforeoptimizer only, originalhashtext retained/no sourceobjectivebudgettempchange. N827alreadyfulltwocard/N881threecard identified BEFORE duplicate work, no newpairscan. Smallonecase not83capability/generalalgorithm/probability/PTkeylanguage/historicsolution. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_tempering/RESULTS.md',
         'Separately freeze full83source899000 capability test with unchangedalgorithm/validated83scorer before any actualfit. No temperature/seed/objective retuning after evaluation or small29success as Eyesdecryption.']
    out=io.StringIO(newline='');csv.writer(out,lineterminator='\r\n').writerow(row);after=before+out.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    rec=dict(id='N910',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
if __name__=='__main__':main()
