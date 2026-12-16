import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());src=json.loads((P/'inputs.json').read_text())
assert a['status']=='PASS_N213_JOINT_CYCLE_AUDIT' and not a['source_gate_passed']
assert a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
s=a['full_job_summaries'];assert len(s)==4 and all(x['process_status']=='UNKNOWN_TIMEOUT' and x['query_entered']==1 and x['query_returned']==0 for x in s)
total=sum(x['elapsed'] for x in s)
table='\n'.join('| '+x['name']+' | '+str(x['formula']['variables'])+' | '+str(x['formula']['clauses'])+' | '+format(x['elapsed'],'.6f')+' |' for x in s)
notes=f'''# N213: symmetry-reduced joint solver fails source recovery

**All four native fits time out without a key at120seconds each.** Two fresh
independent mechanical sources and two matched diagnostic controls, one query
each, {total:.6f}seconds total. No model feasibility/exclusion, plaintext,
language, key or solution is established. Actual Eyes fits remain UNRUN.

| View | Named variables | Ordinary clauses | Parent wall seconds |
|---|---:|---:|---:|
{table}

Each formula also has165native cardinality constraints and6806primary variables.
The extra332or166variables encode exact prefix ORs for cycle-coordinate gauges:
cycle first slots contain their least-index tokens, and equal-length cycles
have increasing minima. N212 proves that every key has such a representative.
No valid mechanism is removed by this gauge, and no extra key is supplied.
Correct gauge preservation does not establish practical solver improvement.
N211 used different fresh source keys; this is not a causal speed comparison.

As before, this diagnostic supplies TRUE initial top and TRUE reserve cycle
lengths. The fresh types are [2,4,15,61] and [18,64]. Ordering q and support S
are unknown and searched jointly. The underlying model is the N188common reset /
IVswap/no IV rotation/non-top body emit-swap then arbitrary reserve permutation /
global support<=30. Worker inputs contain only m/cap/cyclelengths/prefixevents;
no q/S, raw suffix or language information. Native positives would have frozen
before suffix evaluation; no candidate exists here and no suffix was evaluated.

Global relabelings have identical indexed input files. This record intentionally
does NOTfit them a second time. Transport checks are prepared and remain
UNRUN_NO_SOURCE_WITNESS for both because the corresponding sources have no
returned key. They are invariance cases, not independent fits or recoveries.
Both source and control native jobs receive the SAME120seconds. Controls shuffle
token prefixes/suffixes separately and invert ownership, preserving IV and split
counts, not all raw motifs/all-head structure. No Noita significance is inferred.

Independent preflight COMPLETED BEFORE full fits:45760completeprimaryvaluations,
23552explicitauxiliaryassignments,8localORtruthcases,32tinycompletepermutation
oracles(19SAT/13UNSAT),64nativeBoolean,128signednativecard and32nativetiny cases.
All SATprimary+auxwitnesses,2054full physical source body cells, complete known
source clauses/cards, fresh RNG and canonicalized q/S are checked independently.
N212proof artifacts are hash-linked, not rerun or counted as new recovery.
Six damaged formula/key/aux/payload/timeout/suffix receipts rejected. The suffix
negative uses a labelled supplied-key fixture, not a nonexistent native key.

Runtime zero-budget never launches; spin and hardPHP30into29 workers are killed
and reaped; batch exits0. A hash-bound independent preflight receipt guards all
full launches. The final checker was implemented before that receipt. All four
full workers load their complete formulas, enter one plain Minicard.solve(),
and remain inside it until the parent deadline. All are killed/communicated/
reaped. Queries4entered/0returned, native statistics UNAVAILABLE, not zero.
No budget extension, retry, assumption, limited-budget API, phase retuning,
learned-state reuse or target admission. All parents/checkers terminate exit0.

Native runtime Python3.13.11/PySAT1.9.dev17 is the existing persistent N211
environment, with exact hashes verified before admission. Base encoding and
supervisor are BYTEcopied; worker additionally records positive auxiliary bits.
The independent checker imports no producer/solver/model. It rebuilds modular
cycle offsets, all literal constraints/IDs/counts/digests, source/control/global
lineage, known keys, process budgets/commands/logs/results, auxiliary projection
and all gate conditions. Final audit PASS_N213_JOINT_CYCLE_AUDIT, SHA256
{sha(P/'audit.json')}.

Actual sole1036cell data/corpus.json is used ONLYfor original lengths/integrity,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Synthetic fits use679bodyprefix cells+9IV normalization,348suffix excluded from
every worker and fitting/selection. Bodyt=fullpos-1, zero-based/header-inclusive/
half-open; actualdata previously exposed. Exact input/physicalkey/normalizedkey/
formula/code/runtime/log hashes are in the JSON artifacts. Full false results
would remain UNSAT_UNVERIFIED, never exclusions. None was returned here.

This leaves the direct joint inference problem unresolved. More unchanged
native time or treating an oracle model as established Eyes structure is not
justified by these results. Earlier failed gates remain unchanged and the
Eyes puzzle remains unsolved.
'''
(P/'RESULTS.md').write_text(notes)
old=(ROOT/'ledger.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode())))
assert rows[-1]['id']=='N212' and not any(r['id']=='N213' for r in rows)
scope=(f'N188IV-cap30/SUPPLIEDTRUEu+TRUEcyclelengths/JOINTq-S+NEWN212cyclegauge exactprefixORaux. '
       f'Fresh213001-2+2split-token-controls ALL4UNKNOWN_TIMEOUT120s/{total:.6f}secs/killreaped/1queryentered0returnedALL/statsUNAVAILABLE/NOkey-suffix. '
       'Sources7138vars50639clauses165cards and6972vars53422clauses165cards. Globalsidenticalindexedjobs/NOsecondnativefits/transportUNRUN_NO_SOURCE_WITNESS. '
       'IndependentBEFOREfits45760primary23552aux8OR/32oracles19SAT13UNSAT/64Boolean128cards32native/2054physical+ALLknownbase-gaugeclauses/6damagesPASS. '
       'FinalALLformula-payload-source-RNG-gauge-runtime-process-deadline-log-result-gatechecksPASS; N212proofhashreuseNOTfresh; differentN211keysNOTcausalspeedcomparison. '
       'ALLactualfitsUNRUN/solefull1036shapehashonly/679body+9IVprefix348suffixexcluded/preexposed/no language-meaning-solution/model-exclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N213','Canonical-cycle symmetry joint-placement native capability','OBSERVED',scope,'experiments/iv_cycle_joint_gauge/RESULTS.md',
     'A substantively different calibrated direct pattern-placement inference or identifying construction evidence; not more unchanged native time, proven gauges as practical recovery, supplied cycle types as Eyes facts, UNRUN globals as fits or timeouts as exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);new=old+buf.getvalue().encode()
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True);ix=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(ix)==1;i=ix[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert new.startswith(old) and all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt=dict(status='REGISTER_N213_FAILED_SYMMETRY_NATIVE_CAPABILITY',ledger_prefix_bytes=len(old),ledger_prefix_sha256=hashlib.sha256(old).hexdigest(),ledger_sha256=sha(ROOT/'ledger.csv'),
             terminal_outcomes_observed=dict(prepare=0,runtime_driver=0,independent_preflight=0,full_driver=0,independent_final_audit=0),
             artifacts={p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'})
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Registered N213',len(rows)+1,sha(P/'audit.json'))
