import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());v=json.loads((P/'review.json').read_text());phase=json.loads((P/'phase_audit.json').read_text());s=json.loads((P/'inputs.json').read_text())
assert a['status']=='PASS_BODY_BAG_TEXT_AUDIT' and a['gate_passed'] and a['actual_control_fits']==17 and a['damage_cases']==3 and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['report_sha256']==sha(P/'report.json')
assert len(a['summary'])==21 and all(x['status']=='COMPLETE' for x in a['summary']) and a['saved_key_states_checked']==504 and a['proposals_reported']==42000000 and a['body_prefix_cells']==679 and a['original_suffix_cells']==348 and a['actual_full_symbols_loaded']==1036
assert phase['status']=='PASS_BODY_LITERAL_SEGMENTATION_AUDIT' and phase['damage_cases']==3 and phase['report_sha256']==sha(P/'report.json') and phase['checker_sha256']==sha(P/'phase_audit.py')
assert v['audit_sha256']==sha(P/'audit.json') and v['reviewer_sha256']==sha(P/'review.py') and v['controls_strictly_outscored']=={'training':16,'suffix':11} and not v['target']['full_encoder_compatible'] and v['target']['legacy_phase_violations']==126
assert [(x['train_correct'],x['suffix_correct']) for x in a['summary'][:4]]==[(678,346),(678,346),(678,348),(678,348)]
assert sha(P/'engine.py')==sha(P.parent/'bag_text_recovery/engine.py') and sha(P/'worker.py')==sha(P.parent/'bag_text_recovery/worker.py')
text='''# N172: external-first-symbol English bag search yields no plaintext lead

Treating each initial symbol as unmodelled metadata does not produce a coherent
actual decoded text in this run. The selected map beats16/16new matched controls
on training language score and11/16on suffix, but all nine complete body strings
are incoherent. Some frozen bag-phase domains are empty on the full body, so
this selected map cannot be its full83label bag encoder. That is not an exclusion
of the general family, metadata interpretation, English or other mechanisms.

This was frozen separately from N171ordinary-first. No N171key/result is changed
or relabelled. The observed common full[1:3] opening motivates testing a distinct
first-cell policy; it establishes neither a header function nor any plaintext.
The model is one shared83->26English-letter map, shuffled homophone bags,
arbitrary initial partial rounds per panel/pool, and NOcipher action for the
external first symbol. A header driving cipher state remains outside this test.

The source corpus remains all1036symbols. Body1027, search EXACT full
[1:floor(2*n/3))679, original suffix348. The split is NOT recalculated after
omitting ninefirst cells. Default coordinates are zero-based/header-inclusive/
half-open; internal bodyb=fullpos-1. Independent literal full-position filters,
wrong-cut negative and nine header-only mutation checks agree. Synthetic raw
arrays remain full-length; their plaintext arrays are explicitly body-only.

Fresh reserved final20% generic Gutenberg1661body passages at36000/37500,
1027characters each, are encrypted under new keys172001/172002. Each panel
gets an independent raw metadata value before its body. The same26letter
frequency-based83homophone allocation and arbitrary partial/permutation-refill
construction are used, with no no-double/coverage conditioning or retries.
Global renamings172101/172102are invariances, not independent sources.

| Calibration | Body-prefix correct /679 | Suffix correct /348 | Exact map entries /83 |
|---|---:|---:|---:|
'''
for c in a['summary'][:4]:text+=f"| {c['name']} | {c['train_correct']} | {c['suffix_correct']} | {c['map_entries_matching']} |\n"
text+='''
All four pass the frozen90%character thresholds, with both members of each pair
fitted/frozen BEFOREeither truth/suffix comparison. This limited success on two
passages from one previously used book is not general or exact key recovery.
Selected scores exceed true-map scores by4.239/5.100nats; rare-letter errors
remain. All four frozen synthetic encoder maps fail full bag compatibility,
despite high character accuracy. No exact encoder-state recovery is claimed.

N170/N171engine ANDworker bytes are unchanged. LM is the cached N06English-letter
Markov3minusmonogramKL trained on first70%; the monogram table uses679mass as
required by this input. Same prefix-derived cap26partition initializer,
8restarts x250000attempts, seeds170700+r/170900+r,60%reassignment/20%glyphswap/
20%wholepoolswap, hard bag validity, full LM scoring,15->0.5temperature and
best TRAINscore/earliest-restart selection. All21fits/168restarts/42million
attempts complete, no timeout, retry, extra seed or suffix-selected map.

The16controls are NEW N44-style per-panel bijections, not the old N44hashes.
They additionally fix every raw header value, preserving literal initial
symbols, full ANDbody-prefix per-label histograms, suffix histograms, pinned
contexts, within-panel equality patterns and no doubles. Every permutation,
RNG seed and invariant is independently regenerated; each differs globally.
Changes range174..204cells. Identical fitting budgets apply to all17actual/
control cases. Control ranks are descriptive, not pvalues or meaning evidence.
The selected actual score is-2359.562506682676prefix and-1468.871483913559suffix.
No causal comparison to N171scores/ranks is made: counts and controls differ.

All17actual/control selected maps have empty full phase domains. For each F,
all prefix-admissible phases were frozen as a domain and filtered by suffix
observations without choosing a new phase/F. Actual legacy smallest-prefix
point choice has126duplicate violations, but the stronger selected-map failure
is emptiness even after allowing ALLprefix-admissible phases. This rules out
only that frozen map under the declared83label bag model, not all possible keys.
No full-data refit, new alphabet/header variation or guessed prose followed.

Independent main audit verifies504saved initial/best/final key states, scores,
selection/counters, prefix-only NPZ layout, known-source RNG/physical2054body
draws, initial partition witnesses, controls, all input/model/key/code/runtime
hashes,1024mechanics fixtures and ALL256new trace steps. Trace attempts146/64/46,
outcomes21noops/101hard rejects/85Metropolis rejects/49acceptances. Three damaged
fit artifacts are rejected. Not all42million compiled attempts are replayed.
The producer/main audit share an occurrence-index phase-report helper; a
separate independent literal-block segmentation audit verifies all21body phase
domains and original-full-coordinate suffix failures, rejecting3domain damages.

All nine actual body outputs were manually read and retained in TARGET_OUTPUT.txt,
with raw initial values separately labelled unmodelled metadata. This manual
incoherence assessment is not a mathematical impossibility result. All actual
data were already exposed, so suffix evaluation is retrospective. No historical
key, plaintext, language/mechanism or solution is established. No HTTP, foreign
code, game execution or creator contact occurred. Core code/data unchanged;
ledger registration and baselineverify complete the bounded record.

An untested stateful fixed-pivot swap idea is separately described in
NEXT_MODEL_NOTE.md; it is not evidence or part of this experiment. It needs a
new protocol, mechanics/recovery checks and suitable state-preserving controls.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','engine.py','worker.py','prepare.py','run.py','inputs.json','model.npz','trace.npz','preflight_audit.json','report.json','check.py','audit.json','phase_audit.py','phase_audit.json','review.py','review.json','NEXT_MODEL_NOTE.md'):
    text+=f'| {name} | {sha(P/name)} |\n'
actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];output='Frozen decoder BODY output; NOT recovered plaintext.\nFull coordinates[1:n), body b=fullpos-1. Initial values below are UNMODELLED.\nDecoder SHA256 '+v['target']['decoder_key_sha256']+'\n\n'
for name,body in v['frozen_body_text'].items():output+=f'{name}: external raw first={actual[name][0]}\n{body}\n\n'
(P/'TARGET_OUTPUT.txt').write_text(output,encoding='utf8');text+='| TARGET_OUTPUT.txt | '+sha(P/'TARGET_OUTPUT.txt')+' |\n| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N171'
scope='External-first h1hypothesis; FULL1036retained/9external/body1027/EXACTfull[1:floor2n/3)679/original348suffix/notfloor2body/3. Fresh2bodypassages+equivalentrenamings CALpass678/679train EACH,346/348or348/348suffix; NOTexactmap-encoder/generalrecovery. Actual9bodiesINCOHERENT; selectedFfullphase domainsEMPTY/126legacyfail. LMbeats16/16train11/16suffixNEWheaderfixedmatchedcontrols/174..204changes/full+bodybothsplithists-contexts-equality-nodoublesfixed/nopvalue. EngineworkerBYTEidentical/N171unchanged/21fits168restarts42m attemptsALLcomplete/no refit-retry. Independent504savedstates1024fixturesALL256trace2054physical/coordinatewrongcut+9headermutants3fitdamagesPASS/notall42m. SeparateALL21literalphase3damagesPASS. Allactualpriorseen/noheadersfunction-language-cipherexclusion/historicalkey-meaning-solution. AuditSHA256'+sha(P/'audit.json')+';PhaseAuditSHA256'+sha(P/'phase_audit.json')+'.'
entry=['N172','External first-symbol English bag-constrained homophonic text recovery','OBSERVED',scope,'experiments/body_bag_text/RESULTS.md','Distinct stateful mechanism/header action or identifying construction evidence; not metadata-only failure as proof no headers/English/bags, more unchanged static-map seeds, score rank as meaning, or untested fixed-pivot note as evidence.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N172; external-metadata version gives no plaintext lead; goal remains unsolved.')
