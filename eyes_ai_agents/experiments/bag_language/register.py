import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());d=json.loads((P/'phase_diagnostic.json').read_text());da=json.loads((P/'phase_diagnostic_audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_BAG_LANGUAGE_RECOVERY_AUDIT' and not a['gate_passed'] and a['actual_control_fits']==0 and a['damage_cases']==3 and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['report_sha256']==sha(P/'report.json')
assert da['status']=='PASS_POSTFIT_PHASE_IDENTIFIABILITY_DIAGNOSTIC' and da['diagnostic_sha256']==sha(P/'phase_diagnostic.json') and da['checker_sha256']==sha(P/'phase_diagnostic_check.py') and da['damage_cases']==3
assert [(x['train_correct'],x['suffix_correct'],x['suffix_bag_violations']) for x in a['summary']]==[(688,348,42),(688,348,49)] and all(not x['passed'] for x in a['summary'])
assert all(x['wrong_entries_all_absent_full'] and x['oracle_supplied_true_map']['smallest_prefix_phase_suffix_violations']==32 and not x['selected_map']['all_full_phase_domains_nonempty'] for x in d['cases'])
text='''# N170: perfect synthetic character recovery; strict structural gate fails

The first fresh English-letter source and its global relabelling both recover
all688prefix and348suffix characters correctly. The combined preregistered
gate nevertheless FAILS: the frozen smallest-prefix bag phases produce42/49
suffix duplicate violations. The remaining source pair and all17actual/control
fits are UNRUN. No Eyes plaintext, key, language or mechanism is recovered.

This is new inference, not a longer N06/N169 run: language search keeps every
letter pool bag-valid on the prefix and includes whole-pool letter swaps.
N169's arbitrary20pool actual witnesses are not treated as true or supplied
to this experiment. Initial pools come from the first N169-style direct
partition of EACH new prefix at cap26; they are arbitrary data-derived starts.

Model hypotheses are one83->26English-letter map, ordinary first symbols,
without-replacement homophone pools with arbitrary refills/initial partial
rounds per panel/pool. Empty letter classes are permitted. The LM/score is
the unchanged cached N06 en_letters Markov3 minus monogram KL, trained on the
first70% of generic Gutenberg1661. The new passages are from final20% offsets
24000/25500. The generic book was already exposed in other tests; it is not
an Eyes crib or a genuinely unseen independent language resource.

Eight restarts x250000attempts per fit, two completed fits:4million attempts.
Moves are60%single-glyph reassignment,20%two-glyph swap,20%whole-letter-class
swap. Each valid proposal receives a complete LM recomputation. Prefix-valid
pools are a hard constraint; removal validity uses the hereditary bag lemma.
Temperature15->0.5, strict best training score/earliest restart selection.
Both fit files were frozen before either truth/suffix comparison. All restarts
complete within the600s between-restart safety, with no native timeout/retry.
The global relabelling is equivalent, not a second independent source or a
negative statistical control. One independent source success does not establish
general recovery for English, shuffled homophony or the actual puzzle.

Each selected decoder agrees with the generated map on EVERY observed raw
glyph in the complete synthetic messages. Original map81/83 entries match;
conjugate80/83. There are exactly3raw labels absent from both prefix and full
sample. Every incorrect entry is among them. Both selected training scores
equal the true-map score. These perfect text results do not identify absent
glyph assignments or the encoder's bag state.

Post-evaluation diagnostic, explicitly NOT a gate repair:
even supplying the TRUE generated letter map and then fixing the smallest
prefix-admissible phase produces32suffix violations. The prefix does not
uniquely identify all phases, so that arbitrary phase selection can reject
a correct decoder. A tiny counterexample is pool{0,1}, prefix[0]: phases0and1
both fit. Full[0,0,1] requires phase1; arbitrarily choosing0fails.
All true-map full phase domains remain nonempty as required by construction.

The selected maps also have empty full phase domains in some pools because
their frozen assignments of never-observed glyphs alter pool sizes. Thus this
is not merely a harmless phase reindexing or a verified full encoder key.
No alternative phase/key was selected, no fitting rerun, no actual fit launched,
and the strict failed gate remains unchanged. A prospective experiment can
separately calibrate observed-character recovery and report encoder-state
identifiability; it must use freshly frozen validation, not rename this gate.

Independent audit imports neither engine, worker nor producer. Scalar Counter
LM checks all48saved initial/best/final maps, every saved score, selection,
exact pool validity, initializers, generated physical bag draws2072cells,
RNG/source/key/model/input/runtime bindings.1024small map/stream bag checks
and ALL256short-trace moves, trial/current states, scores, temperatures and
Metropolis decisions agree. Trace attempts152/56/48; outcomes19noops,
95hard rejects,77Metropolis rejects,65acceptances. Three damaged fitted
artifacts are rejected. This does NOT replay all4million compiled proposals.
The independent post-fit checker uses direct block segmentation instead of
the occurrence/block-index predicate, reproduces both phase diagnostics,
checks the tiny counterexample and rejects3damaged diagnostic artifacts.

Sole actual corpus remains data/corpus.json/full1036 unchanged. Its values
were used only for full shape/integrity, never to fit this experiment. Search
uses synthetic full[0:floor(2*n/3))688; original348suffix cells are absent from
worker NPZ inputs. All positions are zero-based/header-inclusive/half-open;
projected bag positions/initial partial lengths are separate named coordinates.
No public-source fetch, external code/game execution, creator contact or solution.

Main commands use uv run --no-project --with numpy==2.5.4 --with numba==0.68.1
python -X utf8 -B followed by prepare.py, check.py --preflight, run.py, check.py.
Post-fit diagnostic scripts and registration use stdlib Python. Baseline
python -B verify.py is required after ledger registration.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','prepare.py','engine.py','worker.py','run.py','inputs.json','model.npz','trace.npz','preflight_audit.json','report.json','check.py','audit.json','phase_diagnostic.py','phase_diagnostic.json','phase_diagnostic_check.py','phase_diagnostic_audit.json'):
    text+=f'| {name} | {sha(P/name)} |\n'
text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N169'
scope='FirstfreshEnglish source+equivalentglobalrename BOTH688/688train348/348suffixCHARACTERS correct; STRICTgateFAIL42/49frozen-smallest-phase suffix violations/secondpair+17actualcontrolsUNRUN. Hardbag-valid F83->26 LM search/60reassign20glyphswap20wholepoolswap/8x250kEACH4m attempts/allcomplete/48savedstates audited. qmap81/83and80/83; ALLwrong entries among3rawABSENTfull; truth-selectedTRAINscore0difference. POSTfitTRUE-map oracle ALSO32phasefailures:prefix phaseunidentified/tiny{0,1}:prefix0 phases0,1/full001 requires1. Selected full bagphase domains EMPTY fromunobserved-label assignments/NOTfullencoderkey. GateUNCHANGED/nofitrepair; characterrecoveryonlyONEindependentsource. Independent1024fixtures256ALLtrace48keys-scores/RNG2072physical/3fit+3diagnostic damagesPASS/notall4m proposals. Full1036same/noactualplaintext-language-mechanism-solution. AuditSHA256'+sha(P/'audit.json')+';PhaseAuditSHA256'+sha(P/'phase_diagnostic_audit.json')+'.'
entry=['N170','Hard shuffle-bag constrained homophonic English recovery and phase-identifiability diagnostic','OBSERVED',scope,'experiments/bag_language/RESULTS.md','Fresh prospective observed-character recovery validation with encoder-state identifiability assessed separately; not arbitrary smallest phase as necessary decoder test, perfect one-source text as full key or population recovery, absent glyphs as identified, or retroactive strict-gate pass.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N170 perfect synthetic text and failed strict phase gate; Eyes unsolved.')
