"""Register terminal, independently audited N211 results without rewriting N210."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());report=json.loads((P/'report.json').read_text());src=json.loads((P/'inputs.json').read_text())
assert a['status']=='PASS_N211_JOINT_CYCLE_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
assert len(a['full_job_summaries'])==6 and len(report['records'])==6 and report['actual_fits']==0
summary=a['full_job_summaries'];timeout=sum(x['process_status']=='UNKNOWN_TIMEOUT' for x in summary);sat=sum(x['result_status']=='SAT' for x in summary);unproved=sum(x['result_status']=='UNSAT_UNVERIFIED' for x in summary)
total=sum(x['elapsed'] for x in summary);entered=sum(x['query_entered'] for x in summary);returned=sum(x['query_returned'] for x in summary)
rows=[]
for x in summary:
    d=x['frozen_diagnostic'];suffix='not evaluated' if d is None else str(d['suffix_admitted'])+'/348'
    rows.append('| '+x['name']+' | '+str(x['process_status'])+' | '+str(x['result_status'] or 'no result')+' | '+suffix+' | '+format(x['elapsed'],'.6f')+' |')
gate='PASS' if a['source_gate_passed'] else 'FAIL'
notes=f'''# N211: joint supplied-cycle ordering/support diagnostic

Source recovery/prediction gate: **{gate}**. Full jobs: {sat}SAT prefix witnesses,
{timeout}UNKNOWN_TIMEOUT, {unproved}UNSAT_UNVERIFIED. Every full false result remains
unproved; no timeouts or false answers establish cipher exclusions. This is
supplied-TRUE-initial-top AND supplied-TRUE-cycle-lengths calibration, not an
actual Eyes or unknown-head/unknown-partition fit. The Eyes remains unsolved.

| View | Parent outcome | Native result | Frozen suffix admission | Wall seconds |
|---|---|---|---|---:|
{chr(10).join(rows)}

Each full job has one plain Minicard.solve() query with120seconds parent wall
allowance including launch. The parent kills/communicates/reaps on expiration;
no retries, assumptions, limited-budget API, extra queries, learned-state reuse
or suffix-refit. Total full-job elapsed{total:.6f}seconds. Queries entered{entered},
returned{returned}; no result means internal solver statistics UNAVAILABLE,
not zero. Each successful native model is frozen in a hash-bound result file
before the parent diagnoses suffix membership. S is precisely its positive
native support, without padding, shrinking or suffix-based repair.

The exact supplied-partition formulation searches a complete82x82 token-to-slot
bijection q and shared support S<=30 JOINTLY. P[x,p] implies S[R^t(p)] for every
observed prefix (t,x); native row/columnAtMost1+positive clauses enforce the
bijection. It has6806namedvariables,165nativecards,164positive row/column clauses
plus deduplicated implication clauses. Every formula's exact count/hash is in
the input and final audit. Unlike N209 it does not alternate fixed-mask fits.
The supplied cycle partitions are [1,4,9,68] and [1,4,4,14,59]. No token ordering
or support is supplied to a full-job worker.

The separate N210record remains a pre-supervise missing-temporary-launcher
failure: nativecalls0, all10jobsUNRUN. N211 uses a persistent environment
installed BEFORE preparation, fresh211001/211002sourcekeys,211101/211102globals,
211201/211202controls,211800/211900preflightseeds. Worker/model/supervisor are
BYTEidentical to N210; prepare only changes seed literals, parent only record
ID strings. The interpreter/native solver binary HASH MULTISET is identical
to N210, with persistent paths. N210's files/outcome are not rewritten.

Independent preflight COMPLETED BEFORE ANY full worker: {a['primary_assignments']}
ALLtinyP/Svaluations,32completepermutationoracles(18SAT/14UNSAT),64nativeBoolean,
128signednativecard,32nativetinydecisions/witnesses;2054sourcephysicalbodycells
and all complete supplied-key clauses. Zero budget does not launch; spin and
hardPHP30into29 are killed/reaped after1second; batch exits0. Five damaged
formula/key/payload/timeout/suffix receipts rejected. The suffix damage fixture
uses a SUPPLIED key, not an invented full solver candidate. All code/input/
runtime/protocol hashes are bound into the independent preflight receipt, which
the full driver requires. Final checker implementation was already present and
hash-bound before full jobs. No N209preflight-order gap is repeated here.

The final checker imports no producer/model/fitter/native solver. It rebuilds
canonical cycle offsets, every clause/card/ID/hash, RNG and physical sources,
fixed-slot token ownership, exact worker payloads, process command/deadline/
kill/reap/log/result/query records, every successful native model's complete
constraints and physical prefix. It checks result freezing, suffix admission,
global transport and control lineage. Audit status PASS_N211_JOINT_CYCLE_AUDIT;
auditSHA256{sha(P/'audit.json')}.

Globals have identical indexed jobs and are invariance cases, NOT independent
calibration. Controls separately shuffle token prefixes/suffixes and invert
ownership, preserving IV and split counts, not all raw motifs or conditional
heads. Allsix receive the same120seconds regardless of source outcomes.
No Noita significance, readability or language evidence is inferred. Success
would require all4original/global clean prefixSAT AND ALL348suffix events
admitted under frozen keys; prefix compatibility alone is insufficient. A
mechanical witness would not establish literal/historical key uniqueness.

Actual sole1036cell data/corpus.json is used ONLY for lengths/integrity,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
No actual token objective, fit, native job, control rank, plaintext or language
search. Synthetic worker payloads use679bodyprefix cells+9IV normalization;
348suffix cells excluded. Bodyt=fullpos-1; zero-based/header-inclusive/half-open.
All actual data previously exposed. Source/input/key/job/formula/code/runtime
and process log/result hashes are in JSON artifacts. Native false results have
no full proof log and remain UNSAT_UNVERIFIED. No broader reserve/deck exclusion.

Observed parent terminal outcomes: prepare0/runtime_driver0/independent_preflight0/
full_driver0/independent_final_audit0. Killed full workers are intentional
timeout terminations, not successful native solves. Baseline verify.py is run
after registration; green baseline checks are not decryption evidence.
'''
(P/'RESULTS.md').write_text(notes)
old=(ROOT/'ledger.csv').read_bytes();ledger=list(csv.DictReader(io.StringIO(old.decode())))
assert ledger[-1]['id']=='N210' and not any(r['id']=='N211' for r in ledger)
scope=(f'N188IV-cap30/TRUEu+TRUEcyclelengthsSUPPLIED/JOINTq-S P=>Soffset/6806vars165cards/oneplainMiniCard1.9.dev17query each. '
       f'Fresh211001-2+globals211101-2+2split-token-controls SIXjobsSAT{sat}/UNKNOWN_TIMEOUT{timeout}/UNSAT_UNVERIFIED{unproved}; {total:.6f}fullsecs/queriesentered{entered}returned{returned}/statisticsUnavailableifpending. '
       f'Sourcegate{gate}/SATonlyfrozenprefixreplay+348suffix/NOactualfits. IndependentBEFOREfullfits45760primary/32oracles18SAT14UNSAT/64Boolean128cards32native/2054physical+ALLknownclauses/processkillreap5damagesPASS; finalALLpayload-formula-process-result-key-suffix checksPASS. '
       'Persistentlaunch BEFOREprepare/freshseeds; N210prelaunchfailurepreserved/notretried. model-worker-processBYTEsame/parentIDstringsonly/prepareseeds-only/runtimebinaryHASHmultisetSAME. '
       'Globalsidenticalindexedinputs/invarianceNOTreplications/controlsnotallcontexts/no Noitasignificance. Full1036shapehashonly/679body+9IVprefix348suffixexcluded/preexposed/no key-language-meaning-solution/generalexclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N211','Persistent-runtime joint supplied-cycle ordering/support capability','OBSERVED',scope,'experiments/iv_cycle_joint_stable/RESULTS.md',
     'Substantively justified inference/symmetry propagation or independent construction evidence; not more unchanged native time, supplied cycles as observed Eyes structure, UNKNOWN/unprovedfalse as exclusion, prefix witness as prediction/meaning or N210 failure rescued.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);new=old+buf.getvalue().encode()
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True);indices=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(indices)==1;i=indices[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert new.startswith(old) and all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt=dict(status='REGISTER_N211_TERMINAL_CONDITIONAL_DIAGNOSTIC',ledger_prefix_bytes=len(old),ledger_prefix_sha256=hashlib.sha256(old).hexdigest(),ledger_sha256=sha(ROOT/'ledger.csv'),
             terminal_outcomes_observed=dict(prepare=0,runtime_driver=0,independent_preflight=0,full_driver=0,independent_final_audit=0),
             artifacts={p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'})
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Registered N211',len(ledger)+1,sha(P/'audit.json'))
