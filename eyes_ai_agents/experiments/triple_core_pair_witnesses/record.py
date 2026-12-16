import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def get(folder,name='result.json'):return json.loads((ROOT/'experiments'/folder/name).read_text())


def main():
    folders=['triple_word_subsets','incremental_triple_words','triple_three_word_core','triple_core_pair_witnesses']
    results={f:get(f) for f in folders};audits={f:get(f,'audit.json') for f in folders}
    for f in folders:assert audits[f]['status']=='PASS' and audits[f]['result_sha256']==sha(ROOT/'experiments'/f/'result.json')
    assert audits[folders[2]]['actual_verdict']=='CERTIFIED_THREE_WORD_GEOMETRY_EXCLUSION'
    assert audits[folders[3]]['core_proven_inclusion_minimal']
    conventions='''All actual analysis uses sole data/corpus.json, all1036symbols retained.
The selected partial-map constraints are a necessary projection, not substituted
corpus data or a full physical cipher model. Coordinates raw0based/header-inclusive/
half-open. Word0:E2[40:71)~E2[75:106); word1:E4[58:90)~E5[59:91);
word2:E4[69:102)~W4[72:105); word3:E1[34:50)~W1[34:50).
All are equal-input-word HYPOTHESES, not observed plaintext. Shared initial
tile/blank board on84three-subsets of9cards, initialq0=012, rawfirst symbols
ordinary emissions. Relative card actions inS9. No language, inputalphabetcap,
physicalhead histories, 80move legality or common initialhead order enforced.
All data exposed; no blind prediction or statistical confidence claim.
'''
    r=results[folders[0]];a=audits[folders[0]]
    table='\n'.join(f"|{p['name']}|"+'|'.join(p['groups'][str(i)] for i in range(4))+f"|{p['seconds']:.3f}|" for p in a['phases'])
    text=f'''# N729: generic delete-one geometry search is inconclusive

**No target subset resolved. No minimality or exclusion follows from timeouts.**

Remove each word hypothesis in turn; all remaining card actions are unknown.
Root-preserving S3xS6 relabeling places q1 in one of345/034/013, the three
intersection0/1/2orbits of sizes20/45/18. Complete anchor coverage checked;
no column ordering or canonical-action gauge also imposed.12cases/dataset.

|Dataset|Delete0|Delete1|Delete2|Delete3|Phase seconds|
|---|---|---|---|---|---:|
{table}

Maximum16parallel Glucose4case processes, fresh2/8/32/128s rounds, nominal180s
per actual/control dataset. Actual phase211.893s and controls251.691/210.271s
include process startup, model construction and native shutdown overruns.
Driver {r['seconds']:.3f}s. No undisclosed escalation, hints or true keys in
unknown fits. Cold free-action search fails to resolve even many true-source
subsystems; it cannot justify native/conditional exclusions.

Independent audit:320tiny semantic cases ({a['tiny_semantic_oracles']}), complete
anchor classification, both full source assignments for all four deletions,
and three controlSAT models allclauses/actions/originalmaps PASS. True full
source physics validation is reused through its unchanged hash-pinned N728
audit; current three-generator clauses checked afresh. No actual layout found.

The wrapper reported exit1 after complete receipts were written; independent
audit exits0 and validates those artifacts. No clean native-driver-exit claim.

{conventions}
ResultSHA256 `{a['result_sha256']}`; auditor `{a['auditor_sha256']}`;
independent regenerator `{a['independent_cnf_regenerator_sha256']}`.
Exact corpus/source/code/CNF/model hashes in result.json/per-case receipts.
Read PLAN.md. Subsequent N730 changes inference, not this frozen outcome.
'''
    (ROOT/'experiments'/folders[0]/'RESULTS.md').write_text(text,encoding='utf-8')
    r=results[folders[1]];a=audits[folders[1]]
    table='\n'.join(f"|{p['name']}|"+'|'.join(p['groups'][str(i)] for i in range(4))+f"|{p['seconds']:.3f}|" for p in a['phases'])
    text=f'''# N730: surviving delete1 geometry and a smaller native core

**A verified actual geometry exists for words0/2/3 after deleting word1(E4–E5).
This is not a full physical key, recovered plaintext or historical mechanism.**

Retain canonical stutter cases from N727 (actual9; controls their own214),
guard each word's map clauses with a selector. One solver per case/round checks
full then delete0/1/2/3 using assumptions, retaining learned clauses across
those contexts. Fresh solvers in later rounds; no cross-round learned-state
retention claimed. If stutter is disabled, its fixed dummy action constrains
nothing; all cases then contain the same unrestricted three-long-word problem.

|Dataset|Delete0|Delete1|Delete2|Delete3|Phase seconds|
|---|---|---|---|---|---:|
{table}

Actual case7/round32/delete1 gives a complete84triple-chart and relative card
actions satisfying original maps0/2/3. Every Boolean clause/assumption and
direct original-map image is independently checked. Witness:
`actual_case007_t32_ctx1.model.json.witness.json`. A chart does not enforce
prefix head histories or legal physical commands, so no decryption is claimed.

Allnine actual cases natively reject delete2; native cores contain0/1/3.
These are diagnostic only. No incremental UNSAT proof was saved/checked here;
N731 separately rebuilds unguarded0/1/3 formulas and fresh proofs. Histograms
of repeated core reports are not independent replications or minimality proofs.

Source1full geometry is recovered in case174, which also supplies all its
delete-one witnesses. Source0onlydelete3resolves. Native budgets180s/dataset,
max16workers, fresh2/8/32/128s per context with one global deadline. Same
case/context order/selection policy; no true-chart hints. Driver {r['seconds']:.3f}s,
including1280small context-switch checks and ten source-context clause checks.
Full wrapper and independent audit exit0. Source geometry is not a physical key.

Independent regenerator checks guarded clauses/selectors, direct action images,
SAT models, native-core scope and cumulative stats showing within-case reuse.
1280tinycontext oracle calls plus320all-disabled contexts and both true source
charts in all five contexts PASS; seven recordedSAT witnesses checked.

{conventions}
ResultSHA256 `{a['result_sha256']}`; auditor `{a['auditor_sha256']}`;
regenerator `{a['independent_regenerator_sha256']}`. Exact hashes in receipts.
Read PLAN.md. Earlier N729 failure is unchanged; this uses a different gauge
and retained assumption learning rather than more time for the same model.
'''
    (ROOT/'experiments'/folders[1]/'RESULTS.md').write_text(text,encoding='utf-8')
    r=results[folders[2]];a=audits[folders[2]]
    table='\n'.join(f"|{p['index']}|{p['original_lines']}|{p['additions_lines']}|{p['seconds']:.3f}|" for p in a['proofs'])
    text=f'''# N731: certified geometry conflict for words0/1/3

**Words0(E2repeat),1(E4–E5),3(E1–W1stutter) are jointly impossible in the
shared-board nine-card triple geometry. Word2(E4–W4) is not needed.**

Fresh unguarded CNFs use only these three maps. N727 encoder copied byte-for-
byte: two unknown card permutations and one fixed canonical stutter action.
The stutter-alone cycle restriction still gives the same nine complete cases.
No selector clauses, learned clauses, four-word proof, extra gauge or added
cipher assumption transferred. A SAT case would have falsified the proposed
smaller core; every case instead returnsUNSAT with a fresh saved DRUP proof.

Every actual CNF22206variables/116611clauses. Nativephase {r['phase']['seconds']:.3f}s,
whole driver {r['seconds']:.3f}s, max16caseprocesses,180s nominal total cap and
fresh2/8/32/128s rounds. Native work started after N730 phases finished.

|Case|Original proof lines|Checked additions|Verification seconds|
|---|---:|---:|---:|
{table}

Allnine pass independent regenerated-CNF and N728compiled-RUP checks, within
500000additions/300s per case.730004original lines reduce to375172additions
after removing deletion instructions. This is sound because retaining already
entailed clauses can only strengthen unit propagation. Original compressed
proof/hash and separately hashed addition-only proof are both retained.
The fresh formulas, not the old four-word formulas, are the proof premises.

Unchanged320tiny encoder fixtures rerun; independent prior semantic checks
bound to identical encoder bytes. Both full physical true-source charts satisfy
every new clause. An additional preexisting unknown-source1 geometry witness
is projected into this three-word model and every clause checked. These are
calibration, not new blind key recovery. There is no timing/statistical claim.

Native driver wrapper reports exit1 after full proof receipts; independent
proof/semantics auditor completes allnine checks and exits0. No reliance on
native return status alone. No physical key or actual plaintext recovered.

{conventions}
Only words0/1/3 are imposed here; word2absent. ResultSHA256
`{a['result_sha256']}`; auditor `{a['auditor_sha256']}`;
independent regenerator `{a['independent_regenerator_sha256']}`;
RUPchecker `{a['rup_checker_sha256']}`. Canonical-case/CNF/proof/input hashes
in receipts. Read PLAN.md. Inclusion-minimality additionally needs proper-pair
witnesses, supplied separately by N732; native cores alone do not establish it.
'''
    (ROOT/'experiments'/folders[2]/'RESULTS.md').write_text(text,encoding='utf-8')
    r=results[folders[3]];a=audits[folders[3]]
    text=f'''# N732: every proper pair of the certified three-word core is feasible

**The conflict among E2repeat, E4–E5 and E1–W1stutter is inclusion-minimal:
each proper pair has an exact geometry witness; all three cannot coexist.**

|Retained words|Evidence|
|---|---|
|0/1 (E2repeat + E4–E5)|Fresh SAT model, pair01case0|
|1/3 (E4–E5 + stutter)|Fresh SAT models in cases0/4/7/8; one is sufficient|
|0/3 (E2repeat + stutter)|Project the verified N730actual0/2/3witness|

Fresh pair-search driver {r['seconds']:.3f}s. Maximum16caseprocesses,
180s total budget; only first2s round needed. Same unchanged N730 guarded
encoder/regenerator, selector assumptions choose a pair. Pair1/3exhaustive
canonical space has nine cases; for pair0/1stutter is inactive, so a single
dummy case is the unrestricted pair problem. No chart-column or anchor gauge.
Every SAT model checked against all Boolean clauses, selector assumptions,
chart bijection and direct images of the original maps.32source selector-mask
assignments also pass. Multiple SAT certificates are not statistical replications.

Independent auditor exits0. `pair03.witness.json`, `pair01_case000.witness.json`
and `pair13_case*.witness.json` contain the actual chart/card images. N731's
fresh nine-case RUP certificate proves the three-way contradiction. No proper
pair of THAT core is inconsistent, proving inclusion-minimality. This does
not claim no other minimum conflict involving word2exists.

Separately, N730's deletion of word1 admits geometry for all remaining0/2/3,
so one whole-word-hypothesis deletion is enough to remove the four-word
GEOMETRIC obstruction. It is not a single-letter equality repair, unique
policy selection, full physical cipher key or evidence for the historical
mechanism. Different pair witnesses use different charts, as existential
proper-subsystem witnesses are allowed to do. No common chart for all three.

{conventions}
No inputs or equalities are silently changed after evaluation. These results
locate a conflict between MODEL-CONDITIONAL hypotheses; they do not refute
the observed isomorphs or establish any particular plaintext interpretation.
Further work must test the surviving chart's complete physical histories
before any decryption claim, and must not silently promote the dropped word
choice to fact.

ResultSHA256 `{a['result_sha256']}`; auditor `{a['auditor_sha256']}`;
three-word core auditSHA256 `{a['core_audit_sha256']}`.
Exact code/corpus/CNF/model/witness hashes in receipts. Read PLAN.md.
Baseline verify passes. Eyes remains unsolved.
'''
    (ROOT/'experiments'/folders[3]/'RESULTS.md').write_text(text,encoding='utf-8')
    entries=[('N729',folders[0],'Generic delete-one triple geometry with three anchor cases',
              'All actual4delete-one policies UNKNOWN; both fullN718controls someSATgeometry only, failedglobal recovery. OnehotallS9actions q0=012 q1threeH-orbits20/45/18 complete.16caseprocesses2/8/32/128 nominal180dataset phase actual211.893/control251.691/210.271 overhead.320tiny202SAT118UNSAT/sourceclauses/3controlSATimages independentPASS. No exclusion/minimality/actuallayout.',
              'Different identifying inference, e.g. canonical stutter plus retained assumption learning; no cold-budget escalation or UNKNOWN as incompatibility.'),
             ('N730',folders[1],'Incremental guarded word policies find actual delete1 geometry',
              'SameS9triplecommonboard; canonicalstutteractual9/controls214. Selectorfull/deletecontexts within-case nativelearning; freshroundsolvers budgets18016workers. Actualdelete1(E4E5)SATcase7t32 direct84chart/actions0/2/3PASS; delete2all9nativeUNSATcores0/1/3 unverifiedhere;delete0/3UNKNOWN. Source0delete3SAT;source1fullSATcase174impliesallsubsets.1280tinycontextswitch+10sourcecontexts+7SATmodels/regeneratedclauses/stats/core-scopeauditPASS. No physicalkey/plaintext.',
              'Fresh certified0/1/3core and independent physical replay of surviving0/2/3layout; no nativecores as proof or geometry as decryption.'),
             ('N731',folders[2],'Fresh certified triple geometry conflict for words0/1/3',
              'CERTIFIED sharedboard84triples9cards incompatiblewithE2repeat,E4E5,E1W1stutter; E4W4unused. N727encoderBYTEIDENTICAL two unknownS9actions+fixedstutter9canon cases; freshCNFs22206vars116611clauses allUNSAT native85.959phase max16. Fresh730004DRUPlines/375172additions all9independentCNF+RUP checked <=500kadditions/300sec (max120.219s).320unchangedtiny+2physicaltrue+1reusedunknowngeometryclause witnessesPASS; auditexit0. No selectors/oldprooftransfer/physicalkey/PT.',
              'Establish proper-pair witnesses before inclusion-minimality; then physical replay under explicit repaired hypothesis. Not generalXGAK exclusion or isomorphs-as-PT.'),
             ('N732',folders[3],'Proper-pair witnesses establish inclusion-minimal three-word core',
              'N731core0/1/3( E2repeat/E4E5/stutter) everyproperpairSATgeometry: fresh0/1case0 and1/3cases0/4/7/8;0/3projectedN730actual0/2/3witness.2.162s drivermax16first2sround; unchangedguardedencoder all32source masks, everySATCNF/assumption/bijection/directrawmapimage independentPASS. Inclusionminimalnotglobalminimumclaim. Removingword1 admitsremaining0/2/3geometry, notsingleletterrepair orfullphysicalkey. No plaintext/language.',
              'Full physical replay/entry-head constraints for explicitly hypothetical surviving policy; do not silently promote droppedword to truth or continue same impossiblecore.')] 
    ledger=ROOT/'ledger.csv';old=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig'))));known={r['id'] for r in old}
    for ident,folder,title,scope,revisit in entries:
        if ident in known:continue
        stream=io.StringIO(newline='');csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerow([ident,title,'OBSERVED',scope+' ResultSHA256='+audits[folder]['result_sha256'],f'experiments/{folder}/RESULTS.md',revisit])
        with ledger.open('a',encoding='utf-8',newline='') as f:f.write(stream.getvalue())
        print(ident,audits[folder]['result_sha256'])
    manifest=ROOT/'SHA256SUMS.txt';content=manifest.read_text();content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',sha(ledger),content);assert count==1
    manifest.write_text(content,encoding='utf-8',newline='\n')


if __name__=='__main__':main()
