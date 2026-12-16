import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());v=json.loads((P/'review.json').read_text());p=json.loads((P/'phase_audit.json').read_text())
assert a['status']=='PASS_BAG_LANGUAGE_RECOVERY_AUDIT' and a['gate_passed'] and a['actual_control_fits']==17 and a['damage_cases']==3 and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['report_sha256']==sha(P/'report.json')
assert a['proposals_reported']==42000000 and a['all_saved_key_states_checked']==504 and len(a['summary'])==21 and all(x['status']=='COMPLETE' for x in a['summary']) and all(x['passed'] for x in a['summary'][:4])
assert p['status']=='PASS_INDEPENDENT_SEGMENTATION_PHASE_DOMAINS' and p['damage_cases']==3 and p['report_sha256']==sha(P/'report.json') and p['checker_sha256']==sha(P/'phase_audit.py')
assert v['audit_sha256']==sha(P/'audit.json') and v['reviewer_sha256']==sha(P/'review.py') and v['controls_strictly_outscored']=={'training':16,'suffix':15} and not v['target_full_bag_encoder_compatible'] and v['target_legacy_smallest_phase_violations']==129
assert sha(P/'engine.py')==sha(P.parent/'bag_language/engine.py') and sha(P/'worker.py')==sha(P.parent/'bag_language/worker.py')
target=next(x for x in a['summary'] if x['name']=='target');assert target['decoder_key_sha256']==v['target_decoder_key_sha256']
text='''# N171: fresh text recovery passes; no actual plaintext lead

Two fresh English-letter passages and their global relabellings pass the newly
frozen character-recovery gate:686/688 and688/688prefix characters,348/348suffix
characters on every fit. The actual nine-panel output is incoherent, despite
outscoring16/16matched controls on training and15/16on suffix language score.
The selected actual letter map is also incompatible with the full bag encoder:
some frozen prefix phase domains have NO survivors after the suffix. This is
an exact statement about this selected map, not an exclusion of the family.

The N170strict gate remains failed. This experiment prospectively addresses
observed-character recovery with new passages/keys rather than arbitrary
smallest-phase or absent-glyph identification. The engine ANDworker are byte
identical to N170, as checked before preparation and by the independent audit.
Language resource, model, score, fitting seeds, initializer, operators, budgets
and selection rules are unchanged; no evaluated N170key is a supplied start.

The hypothesis/regularizer is a fixed83->26English-letter map, ordinary first
symbols, with every inverse-image letter pool admitting shuffle-bag rounds on
prefix. Empty letter classes and arbitrary per-panel initial partial rounds
are allowed. English, homophony, bag drawing and the first-symbol interpretation
remain hypotheses. No plaintext/isomorph alignment or creator clue is assumed.

Generic cached Gutenberg1661first70%trains the N06interpolated order3Markov
logscore minus monogramKL. Fresh calibration passages are final20%offsets30000/
31500, length1036each; source keys171001/171002, globalrenamings171101/171102.
The resource has previously been used; these are not independent authors or
unseen historical data. There are TWOdisjoint passages, not four independent
samples. All synthetic source choices are recorded; no coverage/no-double
conditioning, carrier rejection or passage replacement was used.

| Case | Prefix correct /688 | Suffix correct /348 | Exact map entries /83 | Full bag encoder compatible |
|---|---:|---:|---:|---|
'''
for c in a['summary'][:4]:text+=f"| {c['name']} | {c['train_correct']} | {c['suffix_correct']} | {c['exact_glyph_map_matches']} | {c['full_encoder_compatible']} |\n"
text+='''
Each source pair was fitted/frozen before either truth or suffix comparison.
All four meet the >=90%train/suffix CHARACTER threshold before the actual fit.
Map agreement below83is explicitly not exact key recovery; source0also has two
misdecoded prefix characters and its selected LM score exceeds truth by0.477nats.
The new gate does not establish population-wide recovery or historical meaning.
Bag encoder compatibility is independently reported, not hidden or made part of
character accuracy. No N170result was relabelled as a strict-gate pass.

All21fits complete all8restarts x250000attempts:168restarts,42million proposals.
The21first-partition initializers are prefix-derived at cap26, not true pools.
Moves are60%glyph reassignment,20%glyph swap,20%whole-letter-pool swap; exact bag
validity is hard and every admissible trial receives a complete LM score.
Temperature15->0.5and strict highest training score/earliest restart selection
are frozen. No timeout, retry, extra seed, new header/language variant or
suffix-based key selection was used. No full-data refit followed evaluation.

The actual map has training score-2362.9163754993233 and suffix score
-1434.8666338508735. The matched control5has better suffix score
-1372.719065863133. All16controls preserve full prefix/suffix per-label
histograms, pinned contexts, per-panel equality patterns and no doubles;
their per-panel bijections disagree globally. They receive identical fitting
and selection budgets. The rank is DESCRIPTIVE: no calibrated pvalue, no
independent-window replication, no automatic meaning or cipher identification.
All17actual/control selected maps have empty full bag phase domains somewhere.

All nine complete actual decoded strings were read and no coherent complete
English text identified. They are retained without fragment cherry-picking
in TARGET_OUTPUT.txt and report.json. That manual meaning assessment is not
a mathematical impossibility proof. A wrong heuristic key can be incoherent;
the model/language/other headers remain unresolved rather than excluded.

For every frozen letter map, ALLprefix-admissible phases are fixed as domains.
Suffix observations filter those fixed domains; no suffix-selected phase or
map update occurs. The legacy minimum-prefix-phase point choice is separately
reported (actual129duplicate violations). Empty full domains refute the frozen
map under the bag model, regardless of which prefix phase might have been
chosen. A surviving domain only proves encoder compatibility, not a recovered
historical phase/key. Source character success and encoder-state uncertainty
therefore remain distinct.

Independent main audit verifies504saved initial/best/final keys, every saved
score/selection, literal prefix-only NPZ layout and histograms, initializer
witnesses/first path, source RNG/physical draws2072cells, control provenance and
invariants, input/model/key/code/runtime hashes,1024map/stream fixtures and
ALL256new trace moves/scores/temperatures/RNGdecisions. Trace attempts153/63/40;
outcomes10noops,108hard rejects,78Metropolis rejects,60acceptances. Three damaged
fit artifacts are rejected. It does NOT replay all42million compiled attempts.

The producer and main audit share N169's occurrence/block-index helper for
phase reporting. A separate independent segmentation audit therefore rebuilds
all21prefix/full phase-domain sets and legacy violations from literal blocks,
verifies monotone suffix filtering and rejects3damaged domain artifacts. It
imports no solver/producer. The descriptive review binds complete actual text,
decoder hash and comparison to audited scores; no new fitting or selection.

Full1036actual symbols remain unchanged in sole data/corpus.json. All analysis
coordinates are zero-based/header-inclusive/half-open. Search uses
full[0:floor(2*n/3))688; original348suffix cells are absent from workers and
all actual cells had previously been exposed. This is retrospective validation,
not an untouched historical forecast. Other encodings/languages, dynamic maps,
external-header interpretation or general bag models are not ruled out.

No meaningful plaintext, historical key, established language/mechanism or
solution is claimed. All public resource bytes are cached; no HTTP, external
code execution, game execution or contact occurred. Core code/data unchanged.
Baseline verification follows ledger registration.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','engine.py','worker.py','prepare.py','run.py','inputs.json','model.npz','preflight_audit.json','trace.npz','report.json','check.py','audit.json','phase_audit.py','phase_audit.json','review.py','review.json'):
    text+=f'| {name} | {sha(P/name)} |\n'
output='Frozen decoder output; NOT recovered plaintext.\nDecoder SHA256 '+v['target_decoder_key_sha256']+'\n\n'
for name,row in v['complete_actual_text'].items():output+=name+'\n'+row+'\n\n'
(P/'TARGET_OUTPUT.txt').write_text(output,encoding='utf8');text+='| TARGET_OUTPUT.txt | '+sha(P/'TARGET_OUTPUT.txt')+' |\n| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N170'
scope='FRESH prospective CHARACTERgate passes2bookpassages+equivalentglobalrenamings:686/688and688/688prefix,348/348suffix EACH; NOTexactencoderkey/generalrecovery/N170strictgatechange. Engine+workerBYTEidentical/LM-seeds-budget unchanged. Actual9panelsINCOHERENT; frozenmapFULLbagphase domainsEMPTY/129legacyphaseviolations. TargetLMbeats16/16train15/16suffixmatchedcontrols/DESCRIPTIVE NOTpvalue/plaintext; ALL17actualcontrolsfullencoderincompatible. 4cal+17actualcontrolfits/168restarts42m attempts/allcomplete/no retries/no suffixselection. Independent504savedkeys-scores-selection/1024fixturesALL256trace/2072physical/16controlinvariants3fitdamagesPASS/notall42m proposals. SeparateindependentsegmentationALL21domains3damagesPASS/sharedreporthelperlimitationexplicit. Solefull1036/688prefix348suffix/previouslyexposed/nocipher-language-otherheaderexclusion/nohistoricalkey-meaning-solution. AuditSHA256'+sha(P/'audit.json')+';PhaseAuditSHA256'+sha(P/'phase_audit.json')+'.'
entry=['N171','Fresh character validation and actual English shuffle-bag constrained homophonic search','OBSERVED',scope,'experiments/bag_text_recovery/RESULTS.md','Independently justified surviving mechanism/header/language or identifying construction evidence; not strong LM/control rank as meaning, failed frozen map as family exclusion, more unchanged seeds as calibrated general recovery, or N170gate retroactively passed.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N171: fresh decoder calibration passes; actual no plaintext lead; goal unsolved.')
