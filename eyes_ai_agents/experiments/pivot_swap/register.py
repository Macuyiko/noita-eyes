import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());v=json.loads((P/'review.json').read_text());s=json.loads((P/'inputs.json').read_text());receipt=json.loads((P/'mechanics_receipt.json').read_text())
assert a['status']=='PASS_PIVOT_SWAP_AUDIT' and a['gate_passed'] and a['actual_control_fits']==17 and a['admitted_controls']==16 and a['damage_cases']==3 and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['report_sha256']==sha(P/'report.json')
assert (a['saved_key_states_checked'],a['proposals_reported'],a['tiny_words'],a['tiny_body_cells'],a['known_mechanics_body_cells'])==(504,42000000,161668,646672,49296)
assert len(a['summary'])==21 and all(c['status']=='COMPLETE' for c in a['summary']) and [(c['train_correct'],c['suffix_correct']) for c in a['summary'][:4]]==[(676,345),(676,346),(676,347),(676,347)]
assert v['audit_sha256']==sha(P/'audit.json') and v['reviewer_sha256']==sha(P/'review.py') and v['controls_strictly_outscored']=={'training':16,'suffix':8} and all(c['admitted'] for c in s['controls'])
assert receipt['rolling_sha256']=='644d343a1f14fd71186502b4b6c91a535e71b7163ad39fec7e2291f78eb9efc8'
text='''# N173: fixed-pivot swap reduction verified; no complete plaintext recovered

The hypothesized variable-pivot swap cipher reduces exactly to a stateful
carrier transform followed by one83->26letter map. Unknown initial deck order
is absorbed into that map under this precise pivot/absolute-slot rule. The
reduction is verified by induction and independent physical-deck checks. This
is a model-conditional deduction, not an observation about Noita's mechanism.

Fresh character-recovery tests pass. The actual frozen map yields wordlike
fragments but no nine coherent English body messages. It beats all16joint
controls on training language score, only8/16on suffix. The ordinary fixed-top/
first-IV-swap model is distinct and was NOT fitted in this experiment.

Model: a displayed first raw card h identifies pivot position C^-1(h) in one
shared arbitrary initial deck C. Each body output selects a nonpivot physical
slot r, emits its card and permanently swaps it with the pivot. A homophonic
slot map H(r) gives the letter. This mechanically forbids adjacent outputs
being equal, including header->firstbody, but MANYother models can do so too.
No authoring hint, language, homophones, plaintext alignment or crib is assumed.

For each card c, track its current slot's INITIALcard label R(c). Initially
R(c)=c. For next output c, carrier x=R(c), update R(head)=x,R(c)=h,head=c.
Then F(x)=H(C^-1(x)) is the decoded letter. SEMANTICS.md proves the invariant,
inverse and relabelling covariance for arbitrary size/order. The canonical key
description is83*log2(26)bits plus complete algorithm/header/language/resource/
selection specification. Physical C is a gauge, NOTa recovered83!parameter.
Homophonic carrier choices remain encoder randomness. Any nonrepeat stream has
some compatible carrier sequence; re-encoding alone never establishes meaning.

Mechanics: ALL161668 n2..5deck-permutation/pivot/length4selector cases,
646672bodycells, plus forbidden pivot/output negatives. The producer's complete
tiny decoded/re-encoded output is bound by a rolling receipt. The independent
auditor reconstructs every record with actual physical tuple/list decks rather
than importing codec/producer; its hash matches exactly. Preparatory/receipt/
auditor executions repeat this SAMEfinite universe, not independent samples.
Sixteen fresh83card known-key original/global/per-panel covariance fixtures
check49296bodycells across those three related views; these are mechanics,
not blind key recovery or statistical negative controls.

Fresh source bodies come from cached N06Gutenberg1661en_letters final20%offsets
42000/43500,1027characters each, keys173001/173002. Each letter has>=2of83carrier
labels in the SOURCEdesign; remaining labels are frequency-weighted. Physical
C is independently shuffled, H derived, header h chosen, and selectors drawn
uniformly from the letter's carriers except h. No carrier retries, coverage or
no-double conditioning. Source construction automatically prevents doubles.
No total-encoder/min2constraint is imposed on fitted F. Globalrelabellings use
173101/173102and are equivalences, not two more independent passages.

| Source | Training correct /679 | Suffix correct /348 | Map entries /83 | Prefix/full carrier coverage |
|---|---:|---:|---:|---|
'''
for c in a['summary'][:4]:text+=f"| {c['name']} | {c['train_correct']} | {c['suffix_correct']} | {c['map_entries_matching']} | {c['prefix_carrier_coverage']}/{c['full_carrier_coverage']} |\n"
text+='''
Both members of each pair were fitted/frozen before either truth or suffix
comparison. Allfour exceed90%character thresholds, permitting target fitting.
This is limited prediction ability on two passages from one previously used
book, not general/exact key recovery. Unknown carrier labels and rare errors
remain. Selected training LM scores beat truth by12.759/5.008nats; higher LM
score is not synonymous with a correct key, even in these known-source tests.

Inference: N06cached English-letter Markov3-minus-monogramKL, trained first70%,
679mass table, unigram-weighted starts,8restarts x250000attempts,60%reassign/
20%glyphswap/20%wholeletter-class swap,15->0.5temperature, full LM per non-noop
trial, strict best TRAINscore/earliest restart. No bag constraints. The initial
head is specified by h in this model; no83alternative common heads were searched.
All21fits/168restarts/42million attempts complete; no timeout/retry/extra seed,
language/header variant, suffix-based reselection or full-data refit occurred.

All16joint controls are distinct, non-global and admitted by the frozen rule.
They change116..143raw cells and preserve raw full/body prefix and suffix
per-label histograms ANDderived-carrier prefix/suffix histograms, literal raw
ANDcarrier pinned contexts, local headers, within-panel equality/history and
no doubles. Per-panel codec covariance and all RNG permutations are verified
independently. No looser fallback was needed. Same inference/selection budgets
apply to all17actual/control fits; score ranks are descriptive, not pvalues or
independent replication from overlapping windows.

The selected actual decoder has training score-1716.554910820043 and suffix
score-1399.4013567799484; all83carrier labels occur in its fitted prefix and full
body. All nine complete outputs were inspected (MANUAL_REVIEW.md). Fragments
were not promoted to cribs/letters or edited into a proposed reading. The
wordlike output, median control suffix rank and mechanical replay do not
establish meaningful plaintext or this cipher. A heuristic miss remains
possible; no cipher/English/header family exclusion is claimed.

Independent audit imports no codec, engine, worker or producer. Besides the
complete physical mechanics receipt, it checks source RNG/2054physical source
body draws, scalar Counter LM/model/sanity, all504saved initial/best/final
states and scores/selection/counters, full-history prefix/suffix continuity,
prefix-only NPZ arrays, joint controls, key/input/code/runtime hashes, ALL256
new proposal trace steps and3damaged fitted artifacts. Trace kinds163/51/42,
outcomes9noops/169Metropolis rejects/78acceptances. It does NOT replay all42m
compiled proposals or prove global optimization. A nonidentity physical deck
independently reproduces every source/actual/control carrier stream; this checks
the gauge/codec, not plaintext or a recovered physical initial ordering.

All1036actual raw symbols remain in sole data/corpus.json. First symbols are
used as model state, not thrown away. Search is original-full[1:floor(2*n/3))
679carrier cells; original348suffix cells are never worker fitting inputs.
State is NOTreset at suffix boundary. Wholebody1027, bodyb=fullpos-1; all
coordinates default zero-based/header-inclusive/half-open. All actual data
were previously exposed, so evaluation is retrospective. No corpus fixture
substitution, HTTP, game/foreign-code execution or external contact occurred.

NEXT_FIXED_TOP_NOTE.md contains a separate UNTESTEDconditional reduction for an
ordinary fixed top and first IV swap: a common initial head u remains unknown.
No selected u, new fit, inferred letter value or plaintext is supplied there.
It needs new mechanics and fresh unknown-key calibration; N173stays unchanged.
No historical mechanism/key, language, complete meaning or solution is claimed.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','SEMANTICS.md','codec.py','engine.py','worker.py','prepare.py','mechanics_receipt.py','mechanics_receipt.json','run.py','inputs.json','model.npz','trace.npz','preflight_audit.json','report.json','check.py','audit.json','review.py','review.json','MANUAL_REVIEW.md','NEXT_FIXED_TOP_NOTE.md'):
    text+=f'| {name} | {sha(P/name)} |\n'
output='Frozen variable-pivot decoder BODY output; NOT recovered plaintext.\nBody b=fullpos-1; headers used as model pivots.\nNormalized F SHA256 '+v['target']['decoder_key_sha256']+'\n\n'
actual=json.loads((ROOT/'data/corpus.json').read_text())['full']
for name,body in v['frozen_body_text'].items():output+=f'{name}: model pivot raw h={actual[name][0]}\n{body}\n\n'
(P/'TARGET_OUTPUT.txt').write_text(output,encoding='utf8');text+='| TARGET_OUTPUT.txt | '+sha(P/'TARGET_OUTPUT.txt')+' |\n| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N172'
scope='VARIABLEpivot p=C^-1(header) absolute-slot persistent swaps/H83homophonic; exact Cgauge absorbedF83->26/NOTordinaryfixedtop-IV. MechanicsALL161668tiny646672cells/completeproducerreceiptindependentphysicalhash+49296knownrelatedviewcells PASS. Fresh2Englishbodypassages+globalconjugates CAL676/679train EACH,345..347/348suffix/limitedNOTexactmap-generalrecovery. ActualwordlikefragmentsNOcoherent9texts; LMbeats16/16train8/16suffix/no pvalue. ALL16jointcontrols116..143rawchanges/fourraw+carrierhists-pins-bothcontexts-history-headers-nodoublespreserved. 21fits168restarts42m attemptsallcomplete/noretry-refit. Independent504savedstates/scalarLM/all256trace2054sourcecells3damagesPASS/notall42mproposals; replaycompatibilityONLY. Full1036/679prefix348suffix/statecontinuous/previouslyexposed/nohistoricalkey-meaning-language-familyexclusion-solution. Fixedtopu-noteUNTESTED. AuditSHA256'+sha(P/'audit.json')+'.'
entry=['N173','Persistent header-selected pivot swaps with initial-order gauge and English homophonic recovery','OBSERVED',scope,'experiments/pivot_swap/RESULTS.md','Separately calibrated ordinary fixed-top/IV unknown-head model or identifying evidence; not this pivot assumption as fixed-top coverage, word fragments as cribs, physical replay as meaning, initial order as recovered, or more unchanged seeds as a solution.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N173: model-conditional gauge verified, current actual output not meaningful; goal unsolved.')
