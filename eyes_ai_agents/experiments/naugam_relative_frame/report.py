import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());u=json.loads((HERE/'support.json').read_bytes())
    assert a['status']=='PASS'and a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')and a['support_sha256']==sha(HERE/'support.json')
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h,path
    assert u['script_sha256']==sha(HERE/'support.py')and u['plan_sha256']==sha(HERE/'SUPPORT_PLAN.md')
    table=['| Known source | Post-hit equal heads | Envelope guarantees | First-five extra ties | Virtual illegal heads | Maximum envelope |',
           '|---|---:|---:|---:|---:|---:|']
    for name,s,v in zip(['899000','913uniform','913biased'],r['summaries'],u['outcomes'][:3]):
        c=v['counts'];table.append(f"| {name} | {c['exact_posthit_equal']} | {c['new_head_ties_after_hit']} | {c['first5_new_ties']} | {s['reference_illegal_reads']} | {c['max_envelope']} |")
    text='''# Exact label-frame dynamics and conservative current-input protection

N916 establishes an exact model-conditional update law and a sound sufficient
condition for equal current input positions AFTER earlier differences. It does
not recover an Eyes key or plaintext, identify Naugam as the cipher, or show
faster solver recovery. Actual Eyes fitting was UNRUN. N828's existing proof
that identical ciphertext cannot merge distinct decks is reused, not claimed
as new. N901/902 remain valid; N903's reference-legality counterexample passes.

For the emit/swap(h,h+D)/RIGHT S mechanism, write A=phi(B), applying a permutation
phi to the card LABELS of a virtual reference B. Both now consume ciphertext c.
Let x=phi^-1(c), qx=B[position_B(x)+D], qc=B[position_B(c)+D], positions modulo n.
Then, with rightmost map applied first,

    phi_next = phi o tau(x,qx) o tau(c,qc).

Proof: the actual deck reads B's label x and swaps x/qx in B's frame, then
renames with phi. The reference instead swaps c/qc. Both rotate identically,
and card renaming commutes with rotation. Substitution gives the stated law.
The current input positions are equal exactly when phi fixes c; in that case
the two transpositions cancel and phi stays unchanged. The fixed/nonfixed
status of c is unchanged across its own step. Support can gain at most qx/qc,
and frame parity is preserved. None of this assumes equal plaintext words.

After a nonce, take B=R(root), omitting the nonce swap. Initially phi swaps the
header label H with its passive partner P. At the first affected output, four
distinct H/P/qx/qc produce a four-cycle; overlap gives a transposition. The
24,000 immediate-after-nonce cases are ALL degenerate: H/P are still D apart.
Intervening unaffected outputs can move their positions and allow four-cycles.
The independent audit explicitly checks 7,544 generic four-cycle and38,112
degenerate transposition branches in the already-frozen finite cases. Full
known sources also exercise both first-hit branches. This is not a claim that
the immediate-nonce test alone covered generic four-cycles.

A simpler symbolic corollary maintains a monotone envelope E containing all
possibly displaced labels. Start E={H,P}. Before output c:

    if c not in E: actual_head == reference_head
    else: E = E union {qx,qc}

The q values are read BEFORE the step. Support inclusion follows inductively
from the exact law. E can overestimate displacement, never justify a false
equality. This restores protection for a CURRENT LABEL after an earlier hit,
instead of permanently abandoning all equality information. If at least one
real panel on the SAME reference ciphertext path is protected, the reference
head is legal. If none is protected, no reference head cap follows. H/P/qx/qc
depend on unknown states: this is a conditional constraint for a solver, not
a ciphertext-only method for reading plaintext without its key.

The envelope corollary was separately declared in SUPPORT_PLAN.md AFTER the
initial formula evaluation, before its own replay. No source, parameter or
selection budget changed. All data were exposed; no blind efficacy inference.
It was tested on every frozen source/boundary cell, not selected windows.

'''+ '\n'.join(table)+'''

Each83-card source has all1036cells, 1027body updates. Counts are known-key
comparisons of actual panels with their VIRTUAL references; beyond a literal
common-prefix group the reference paths differ between panels. These are not
observed equalities between unknown Eyes plaintexts, independent replications,
or565new target equations. The first-five horizon is N902's existing horizon.
There, source899000's W4 first differs at raw2 and is protected again at raw3/4/5,
yielding3conditional head ties beyond the old stop-after-first-hit condition.
This preexposed expected example is not an unseen prediction. The913sources
were generated with safe prefixes, so provide no first-five extra ties.

The monotone envelope misses only10/10/11 of the exact post-hit head equalities
on these particular full sources. Its maximum size8 is an empirical control
fact, NOT a universal bound or permitted hard cap on target states. Falsely
freezing the initial pair forever creates11/12/16wrong equality assertions on
the same sources (four more on the7-card boundary). Updating the envelope is
necessary; this negative check is not criticism of N899's conservative old rule.

The N9037-card two-panel common-body witness still ends with reference head4
outside K3 while both actual heads are legal; neither envelope protects its last
symbol. Thus this corollary avoids the disproved unconditional legality claim.
The83-card illegal-reference counts in the table compare individual paths;
they do NOT establish an83-card multi-nonce common-body counterexample.

Producer passed259428finite algebra cases in1.164s under its60s guard, including
all n3/n4 pair states/all D/S/c, n5 identity-reference/all parameters plus all
pair states atD2S1, all5-card nonce first hits, and110592tracked multistep updates.
Independent checker uses stationary positions and clock-based movement,
domain-entry transpositions rather than the producer's scalar composition,
cycle parity rather than inversion parity, and complete matching SHA256 receipts.
All3108physical source cells/3081body frame updates and26boundary updates replay.
It independently reconstructs the support envelopes and all reported counts.
No solver, fitting, seed sweep, source resampling or recovery gate was run.

Exact source-file/key/input/CT hashes and canonical serialization are in
audit.json.input_bindings; code/corpus/trace hashes in result.json/audit.json.
Full sole actual data/corpus.json was loaded/hashchecked only, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Allactualpreexposed, coordinates zero-based/header-inclusive/half-open.
The theorem proof supplies generality; finite validation is not statistical
evidence that Noita uses this model or that a new encoding will solve it.

Before another expensive run, implement and audit the symbolic support guards,
then measure a declared propagation payoff versus the unchanged first-hit
encoding. The5cell controlled example adds only3head ties; do not assume that
alone warrants another unchanged ten-minute search. Reference paths longer than
N902's protected horizon must remain virtual or have proved protection guards.

Commands: uv.exe run --no-project python -B followed by
experiments/naugam_relative_frame/run.py, support.py, check.py, report.py.
Use a new copy for reproduction; terminal artifacts are protected from reruns.
'''
    (HERE/'RESULTS.md').write_text(text)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N915,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N916','Exact dynamic card-label frame and post-hit current-head support protection','OBSERVED',
         'MODEL-CONDITIONALnewposthitlaw A=phi(B), x=phi^-1c, qx=B[posx+D], qc=B[posc+D]: phiNext=phi*tau(x,qx)*tau(c,qc); commonrotationcancels. Equalcurrentheads iffphi fixes c=>phiunchanged; cfixedness/paritypreserved/supportadds<=2. N828injectiveCTnomerge theoremALREADYknown/notnew; N901/902retained/N903boundarypasses. NonceinitialtauHP firsthit4cycleiff4distinctelse2; immediate24000noncecasesALLdegenerate, broaderauditor7544generic/38112degeneratebranches+fullsourceboth exercised.259428tinyfinite/multistep cases complete1.164s/60guard; stationaryindependentcomposition/parity/fullreceipt auditPASS. All3exposedfull1036sources899000/913uniform/biased3108physicalcells3081bodyupdates; posthitexactequal575/502/491. SeparatelydeclaredAFTERformula monotonesupportenvelope E={H,P}, ifcnotE=>headtie elseaddqx/qc, completeexistingtraces guarantees565/492/480posthitties,maxE8EMPIRICALnotcap. First5N902horizon extra3/0/0 conditionalties, controlled899000W4raw2hit/raw3:6currentresync; no565targeteq claim. Frozeninitialpairnegative11/12/16false ties. N903n7lastref4illegalK3/actuallegal/bothenvelopesunprotected;83singlepathillegal24/17/25NOT83multi-noncecounterexample. No source regeneration/solver/fitting/recoveryefficacy/cipher/PT/key/language/exclusion. Soleactual1036hashloadedONLY/allpreexposed/raw0coords. Input/key/CTcanonicalhashes inaudit. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_relative_frame/RESULTS.md',
         'Symbolic supportguards withdeclaredpropagationpayoff gate before fullsearch; do notimposeE<=8, unconditionallylegal longref, useknownsourceheadtiesastargetPT, reproveN828, or claim exactalgebraimpliesfasterrecovery.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    (HERE/'registration.json').write_text(json.dumps(dict(id='N916',historical_bytes_preserved=ledger.read_bytes().startswith(before),previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md')),indent=2)+'\n');print('Registered N916',newhash)
if __name__=='__main__':main()
