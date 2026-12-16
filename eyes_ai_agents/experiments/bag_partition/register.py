import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());s=json.loads((P/'inputs.json').read_text())
assert a['status']=='PASS_COUPLED_BAG_PARTITION_AUDIT' and a['damage_cases']==3 and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['producer_report_sha256']==sha(P/'report.json')
assert r['gate_passed'] and len(a['summary'])==10 and all(x['status']=='SAT' for x in a['summary']) and all(not x['exact_source_partition'] for x in a['summary'][:4]) and all(x['suffix_duplicate_violations']>0 for x in a['summary'])
assert [(x['pool_count'],x['suffix_duplicate_violations']) for x in a['summary'][4:]]==[(20,129),(20,129),(22,126),(20,128),(20,128),(22,123)]
text='''# N169: complete prefix partitions found; frozen suffix consistency fails

The actual prefix admits an explicit partition of all83 raw labels into20
shuffle-bag homophone pools, under either first-symbol policy. This proves
prefix compatibility for this model at cap30. It does not recover plaintext,
establish homophones, minimize the pool count, or establish full-corpus model
compatibility. Both frozen witnesses fail on the reserved suffixes.

This is a different algorithm/question from N120: direct joint partition search
rather than exhaustive enumeration of every valid pool followed by a count dual.
N120's incomplete family enumeration remains incomplete; its scope/results are
unchanged. The new witness resolves the prefix existence question at cap30,
not the old enumeration/maximum-pool question or full-corpus feasibility.

Model: static disjoint pools, without-replacement draws, arbitrary permutation
each refill, arbitrary initial partial round independently per panel/pool.
No letter identities, alignment, language, numerical alphabet order, fixed
pool size or no-double guarantee is assumed. Singletons are allowed.

| Case | First cell | Found pools | Suffix duplicate violations /348 draws |
|---|---|---:|---:|
'''
for item in a['summary']:
    text+=f"| {item['name']} | {'included' if item['h']==0 else 'external'} | {item['pool_count']} | {item['suffix_duplicate_violations']} |\n"
text+='''
For each returned partition, the smallest admissible initial partial length
for each panel/pool was fixed by the prefix, under the rule frozen before
generation/search. The checker then streamed the original suffix using those
same phases. Each counted violation is a second occurrence of the same raw
label within one projected pool block. This tests bag consistency; it predicts
neither a particular next ciphertext symbol nor an unknown plaintext letter.
The first actual failure is E1 full[73]raw74 under both header policies.
Failure rejects each selected partition/phase witness, not every phase or all
possible model keys. No alternative phase, partition, cap or full-data refit
was attempted after evaluation.

All four fresh mechanics sources satisfy their generated pools and phases
over the complete messages. The feasibility searches find8/9/11/13pool
alternative prefix partitions instead of their26/30source partitions. None is
the true partition; recovered complete source-pool counts are0/1/0/2. All four
selected alternatives fail suffix consistency (99..124violations). The frozen
gate required checked SAT compatibility, not exact key recovery; all four
passed that limited gate before actual fitting. They do NOT calibrate recovery
or justify interpreting an actual fitted partition as a historical key.

All10 main cases finish along the first84-state path, with no backtracking,
no closed main proof nodes, and no time/state/predicate/query limit. Their
times total less than2seconds, excluding generation, serialization and audit.
Frozen per-case budgets:50000states,200000new pool predicates including3403
pair prechecks,10million total queries,120seconds between-node safety.
Counters/timings are receipts, not independent re-execution of every cache hit.
The independent checker reconstructs the entire first-path selection by
literal admissible pools, degrees and tie rules for all10 witnesses.

The global control is an exact label-renaming invariance, not an independent
negative. The unchanged N44 matched control preserves full prefix/suffix
per-label histograms, pinned contexts, within-panel equality patterns and no
doubles, using per-panel bijections that disagree globally. This also preserves
equality patterns after omitting a first cell; exact body-only per-label count
agreement is not assumed. Both controls receive the same fit/selection budget
under both policies. All produce compatible prefix witnesses and failed frozen
suffixes. Differences in returned pool counts/violations have no calibrated
significance; no p-value or target-versus-control discovery claim is made.

The preflight uses an independent equal-occurrence block-index oracle over
all permitted partitions of34 tiny instances (512 partitions total), including
explicit impossible/ambiguous examples. The separate checker repeats the
partition oracle and validates all32 closed tiny proof nodes with complete
branch coverage, disjointness, remaining-label state and root reachability.
It imports neither solver nor producer. It checks every main partition/phase,
frozen key hash and suffix failure, source RNG/physical draws (4126cells),
control provenance/invariants and artifact/code/input hashes. Damaged actual
pool coverage, phase and proof-status artifacts are independently rejected.

All1036 actual symbols are loaded from data/corpus.json, unchanged. h0 uses
full[0:floor(2*n/3))688prefix cells; h1 uses full[1:floor(2*n/3))679. The original
348suffix cells never enter search. Positions are zero-based, header-inclusive,
half-open; projected bag indices and initial partial lengths are named separately.
Every actual cell was previously exposed, so this is retrospective evaluation.

Commands: run prepare.py, run.py, check.py, register.py in this directory via
uv run --no-project python -X utf8 -B; baseline python -B verify.py afterward.
No external code, game execution, HTTP, language fitting or historical solution.
Next evidence must identify pools beyond permissive prefix feasibility; these
witnesses and this failed selection rule should not become starting facts.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','prepare.py','solve.py','inputs.json','run.py','preflight.json','report.json','check.py','audit.json'):
    text+=f'| {name} | {sha(P/name)} |\n'
text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N168'
scope='Direct joint partition DFS finds explicit20pool actual PREFIXwitnesses atcap30 for h0(688) and h1(679); SATcompatibilityONLY/notminimum-fullcorpus-key. Frozen smallest prefixphase then original348suffix:129/128duplicate-block violations/firstE1[73]raw74 BOTH. Four fresh sourcecompatibilitygatesSAT but ALLwrongpartitions8/9/11/13 vs26/30 and99..124suffixviolations; NOTcalibratedkeyrecovery. Global witnesses20pools/129-128fail; matched22pools/126-123fail; invariance/non-global bothsplithists-contexts-equality-nodoubles controls/no significance. All10first84state paths/no mainclosednodes/limits; independentliteralpaths-pools-phases-suffix/source4126cells/34tiny512partitions32proofnodes/3damagesPASS. N120enumerationUNKNOWNunchanged; NEWprefixexistencequestionresolved/NOrescuefullrefit. Full1036same/allpreviouslyexposed/noletters-language-mechanism-solution. AuditSHA256'+sha(P/'audit.json')+'.'
entry=['N169','Direct shared shuffle-bag homophone partition feasibility and frozen suffix consistency','OBSERVED',scope,'experiments/bag_partition/RESULTS.md','Independent pool-identifying information or calibrated predictive recovery; not prefix-compatible pools as plaintext, more suffix-selected phases/partitions, lower fitted count as minimum, or failed frozen witnesses as family exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N169 compatibility and failed frozen suffix checks; puzzle unsolved.')
