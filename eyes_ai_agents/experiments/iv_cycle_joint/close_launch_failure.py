"""Preserve the failed runtime invocation; no retry of this record."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_N210_ENCODING_AUDIT_PRELAUNCH_FAILURE'
src=json.loads((P/'inputs.json').read_text())
report=dict(status='COMPLETE_N210_PRELAUNCH_RUNTIME_FAILURE',prepare_exit=0,runtime_parent_exit=1,independent_encoding_checker_exit=0,
            failure='FileNotFoundError before supervise(): ephemeral uv interpreter path absent after prepare exited',native_calls=0,
            runtime_jobs_unrun=['zero','spin','php','batch'],full_jobs_unrun=[v['name'] for v in src['views']],
            source_gate_passed=False,actual_fits=0,inputs_sha256=sha(P/'inputs.json'),audit_sha256=sha(P/'audit.json'))
(P/'report.json').write_text(json.dumps(report,indent=2)+'\n')
notes='''# N210: joint encoding checked; runtime never launched

The joint placement/support encoding passes independent checks, but the FIRST
runtime parent invocation exits1 before launching any worker. Preparation's
ephemeral uv interpreter had disappeared. The failed record is closed here;
its frozen no-retry policy is preserved. All four runtime jobs and all six
source/control fits are UNRUN; native solver calls0. No recovery, source gate,
compatibility, cipher exclusion, plaintext, language or solution is claimed.

The compact model selects a complete token-to-cycle-slot bijection and a shared
support of at most30 positions together. It uses6806named variables,165native
cards and row/column positive clauses plus token-time implications. The TRUE
initial top AND TRUE cycle lengths are supplied; these are not Eyes facts.
The implementation removes the need to alternate q and support at fixed cycles,
but no native recovery capability has yet been measured.

The independent checker imports no producer/model/native solver. It checks all
32tiny full-permutation decisions(20SAT/12UNSAT),45760complete primary Boolean
valuations, every source/control formula/payload, all supplied source keys,
and2054physicalsourcebodycells. It confirms the missing interpreter and absent
worker logs/results. Input/model/worker/parent/process/sourcekey hashes remain
fixed. The N192parent supervisor is copied BYTEsame; it was never entered.

Commands: prepare.py exits0; run.py --runtime exits1(FileNotFoundError BEFORE
supervise); check.py --launch-failure exits0. Initial command/output observed
through the tool, not a captured child stderr log: no child was launched.
The checker deliberately leaves --final unimplemented in this failed record;
no independent preflight receipt or source-fit admission is written.

A persistent environment was subsequently installed under runtime/, without
running any of these workers or replacing the missing original path. That is
preparation for a SEPARATE new invocation with fresh source keys, not a repair
or retry of N210. This environment directory is not analysis data or evidence
of a successful runtime. The original protocol/code/inputs/failure are retained.

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
is loaded for original1036cell lengths/hash only. No actual tokens are fitted.
Future conditional jobs contain679bodyprefix events plus9IV normalization;
348suffix cells excluded; t=fullpos-1, zero-based/header-inclusive/half-open.
Actualdata preexposed. Corpus and earlier results remain unchanged.
The Eyes puzzle remains unsolved.
'''
(P/'RESULTS.md').write_text(notes)
old=(ROOT/'ledger.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode())))
assert rows[-1]['id']=='N209' and not any(r['id']=='N210' for r in rows)
scope=('NEWjointq-S encoding forN188IV-cap30/SUPPLIEDTRUEu+TRUEcyclelengths:6806vars165nativecards/row-colbijection+P=>Soffset/NOaux. '
       'Independent32tinyallq(20SAT12UNSAT)/45760ALLprimaryvaluations/ALL6payloads-formulas+2054knownphysicalsourcecells+knownkeysPASS. '
       'RUNTIMEPARENTexit1 FileNotFoundError temporaryuvpythonlauncherABSENT AFTERprepare BEFOREsupervise/nativecalls0. '
       'ALL4runtime+6sourcecontroljobsUNRUN/no retries/originalcode-inputs-preserved/no preflightreceipt. PersistentenvironmentinstalledBUTnotused/N211separatenewinvocationrequired. '
       'Full1036shapehashonly/679body+9IVprefix348suffixoutsidejobs/preexposed/no recovery-key-language-meaning-compatibility-exclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N210','Joint supplied-cycle placement/support encoding with prelaunch runtime failure','OBSERVED',scope,'experiments/iv_cycle_joint/RESULTS.md',
     'Separately frozen persistent-runtime invocation with fresh calibration and complete independent preflight before fits; not retrying N210, missing launcher as solver failure, validation as recovery or UNRUN jobs as exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);new=old+buf.getvalue().encode()
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True);ix=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(ix)==1;i=ix[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert new.startswith(old) and all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt=dict(status='REGISTER_N210_PRELAUNCH_FAILURE',ledger_prefix_bytes=len(old),ledger_prefix_sha256=hashlib.sha256(old).hexdigest(),ledger_sha256=sha(ROOT/'ledger.csv'),
             terminal_outcomes_observed=dict(prepare=0,runtime_parent=1,independent_encoding_checker=0),artifacts={p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'})
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Registered N210',len(rows)+1,sha(P/'audit.json'))
