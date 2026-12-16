import csv,hashlib,io,json,os,re
from bare_core import HERE,ROOT,sha
from engine import save

def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert a['status']=='PASS'and a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    success=[o['exact_key']and o['exact_inputs']for o in a['outcomes']]
    table=['| Case | Stop | Cores | Last released positions | Master seconds | SAT seconds | Total search seconds | Exact recovery |',
           '|---|---|---:|---:|---:|---:|---:|---|']
    for o in a['outcomes']:
        table.append(f"| {'Biased'if o['case']else'Uniform'} | {o['status']} | {o['cores']} | {o['last_released']} | {o['master_seconds']:.3f} | {o['native_seconds']:.3f} | {o['search_seconds']:.3f} | {o['exact_key']and o['exact_inputs']} |")
    lead=('Both estimated roots were exactly repaired on the exposed controls.'if all(success)else
          'Neither estimated root was exactly repaired on the exposed controls.'if not any(success)else
          'Only one estimated root was exactly repaired on the exposed controls.')
    report=f'''# Exact root-assumption repair calibration

{lead} Actual Eyes optimization remains UNRUN, as fixed before the test.
The puzzle is unsolved. UNKNOWN or a failed recovery method excludes no cipher,
parameter choice, language or plaintext. N913 and N914 remain unchanged failures.

{chr(10).join(table)}

The new repair method encodes all physical swaps, then makes each of the83
estimated initial slot identities an optional assumption. An83-variable hitting
set master chooses a minimum-cardinality set of assumptions to release, subject
to conflict cores seen so far. Full SAT checks the remaining assumptions. A new
UNSAT core demands at least one further change within that group. Every initial
identity can change; none is treated as observed truth. There is no oracle
selection of the33 correct biased positions, frequency chart or plaintext tie.

Physical model:83 cards/D33/RIGHT S8/K41/common root/public first head in0..82.
Each full case has709113 Boolean variables/3400213clauses, including83new guards
and581guard-bit implications. The bare physical encoder/oracle are byte-copied
small N899 modules; no causal extension or old large framework was imported.
Workers receive only CT/CNF/schema/estimated root, not source truth. Initial
estimates are byte-frozen selected N913 roots (uniform2/83 correct, biased33/83).
Post-selection input-accuracy diagnostic, not a predeclared evaluation metric:
the initial roots virtually decode {','.join(str(o['initial_input_matches_posthoc'])for o in a['outcomes'])}
correct inputs out of1036. This was measured after fitting, never fed to repair,
and independently replayed. A partially correct root is not recovered plaintext.
Both paired sources are exposed and coupled; this is retrospective repair
diagnosis, not a fresh end-to-end recovery test or blind prediction.

Search used pycryptosat5.18.0 with16threads and ortools9.15.6755 master16workers,
seed915. Cases ran sequentially in separate processes. Each had a nominal600
second cumulative search budget, including master calls and SAT, max4096rounds.
Each master call had up to5seconds; each SAT call had the remaining budget.
Native time checks can overshoot; build/load/cleanup are separately recorded.
No retries, core minimization, root-distance cap, after-result budget extension
or transferred solutions. Configured workers do not imply16sustained busy CPUs.

Every master response/log was saved. Independent audit counts master search
starts {','.join(str(o['master_search_starts'])for o in a['outcomes'])}; this was
not merely a whole-run CP-SAT presolve timeout. Per-master branches/conflicts,
native SAT call times/status, response bounds and exact released sets remain
in fit0/native.json, fit1/native.json and master.log. Intermediate repair-set
sizes are not independently certified global lower bounds or wrong-position
identifications. Partial core sets can substantially underestimate changes
needed for a complete physical key; a feasible master set is not a cipher key.

Preflight exhausts all120root permutations for each of eight5-card cases:
SAT projections match literal physical legality, all eight minimum repair
distances match exhaustive enumeration, and every tiny core preserves every
valid root. Both full planted keys satisfy every guarded clause and every
stored physical board before full native recovery. Known assignments are
correctness controls, not recovery witnesses or hints.

Audit validates the581guard clauses, exact inputs/estimates/hashes, all native
assumption/core polarities and master selections, source-truth retention under
every full core, all terminal records and any returned SAT model against every
CNF clause and the complete physical trajectory. Full native cores were NOT
independently proof-checked. Source truth retention and tiny exhaustive checks
do not prove every full UNSAT claim. No certified family exclusion is asserted.
Native master optimality is likewise not a separately checked proof certificate.

Exact source/key/inputs/CNF/schema/known-model/module/code hashes are stored in
preflight.json, result.json and audit.json. Full sole actual data/corpus.json
(1036cells) was loaded/hashchecked only, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
It was not fitted, truncated or replaced. Allactualpreexposed; coordinates
zero-based/header-inclusive/half-open. Any actual admission still needs fresh
matching end-to-end controls, even if an exposed hybrid control succeeds.

Commands use uv.exe run --no-project --with pycryptosat==5.18.0
--with ortools==9.15.6755 python -B followed by prepare.py,run.py,check.py,report.py
in this experiment directory (use a new copy to reproduce terminal artifacts).
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N914,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    brief='; '.join(f"case{o['case']}:{o['status']}/{o['cores']}cores/release{o['last_released']}/master{o['master_seconds']:.3f}sSAT{o['native_seconds']:.3f}s/search{o['search_seconds']:.3f}s/exact{o['exact_key']and o['exact_inputs']}"for o in a['outcomes'])
    row=['N915','Implicit hitting-set exact root-assumption repair of frozen frequency estimates','OBSERVED'if all(success)else'UNRESOLVED',
         'NEWall83optionalrootidentityguards+implicitminimumrelease-master/nativecores, nohardestimatedpins/GTwarmstart/PTties/language. BYTEcopiedN899barephysical full83D33RIGHTS8K41/publicfirst83/commonroot/full1036,709113vars3400213clausesincl581guardclauses. BothN913exposedpairedsources ALWAYSrun/selectedrootsfrozen. CMS5.18.0native16threads/CP9.15.6755master16seed915/600cumulativesearchseconds4096roundcap/master5s/casessequential. '+brief+'. All8n5 cases120rootprojectionseach/exhaustminimumrepair/everytinycoretruthretentionPASS; bothfullsourceeveryclause/physicalboardtruthbefore native. AuditALLguards/inputshashes/assumptions/corepolarities/masterselections/source-keyretention/terminalmodelsPASS, FULLnativecoresNOTindependentproofs/globalcertifiedbounds; tiny/sourcecontrolsnotfullproof. Mastersearchstartlogs/branches/conflicts/times saved, notpresolve-onlyclaim. NoactualoptimizationEVENifsuccessperPLAN/noafterevalretry/GTpins/coreminimization/modelchange/familyexclusion/historicsolution. Soleactual1036loadedhashonly/allpreexposed/raw0coords. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_core_repair/RESULTS.md',
         'Interpret exactterminaldata first. No unchangedlongerroot-core optimization, intermediatehittingsetasphysicalkey, nativeboundascertificate, or exposedhybridsuccessasactualadmission; genuinelydifferent inference/freshmatchedend-to-end recovery needed.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    save(HERE/'registration.json',dict(id='N915',historical_bytes_preserved=ledger.read_bytes().startswith(before),previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md')))
    print('Registered N915',newhash)
if __name__=='__main__':main()
