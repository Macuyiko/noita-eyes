"""Record the scoped Finnish fixed-top experiment; preserve baseline bytes."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());v=json.loads((P/'review.json').read_text());out=json.loads((P/'output_manifest.json').read_text());cp=json.loads((P/'copy_audit.json').read_text())
    assert a['status']=='PASS_FINNISH_FIXED_TOP_IV_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json') and v['audit_sha256']==out['audit_sha256']==sha(P/'audit.json') and out['review_sha256']==sha(P/'review.json') and v['reviewer_sha256']==sha(P/'review.py')
    assert cp['status']=='PASS_EXPLICIT_COPY_LANGUAGE_BINDINGS' and cp['mapping_sha256']==sha(P/'copy_map.json') and cp['checker_sha256']==sha(P/'check_copy.py') and (P/'MANUAL_REVIEW.md').exists();assert a['saved_key_head_states']==1512 and a['proposals_reported']==252000000
    for m,x in out['outputs'].items():assert x['sha256']==sha(P/x['file']) and x['body_cells']==1027
    text='''# N182: Finnish fixed-top recovery calibrated; no coherent target messages

Both predeclared Finnish modes pass their limited synthetic character/head
recovery gates. All planned actual/control fits complete, but neither selected
target decoder yields nine coherent Finnish messages. This does not exclude
Finnish, the cipher family or other framings, and supplies no recovered key or
plaintext. Complete frozen outputs and manual scope are retained separately.

The mechanism is EXACTLY N174 ordinary fixed physical top/first IV swap with
unknown common initial top u, normalized82-active-entry homophonic F. Engine,
codec and mechanics receipt producer are BYTEidentical. Finnish with/without
spaces is a hypothesis; earlier English outcomes do not establish language.
No English key, head, crib or plaintext identity was inherited. SEMANTICS.md
is the same conditional reduction/control proof, not a Noita construction claim.

Cached N06 Finnish Rautatie/Gutenberg10481 resource supplies the unchanged
Markov3-minus-monogram-KL model(first70%). New source passages are normalized
final20% offsets12000/13500,1027characters each. Source keys182001/182002 for
letters and192001/192002 for space, corresponding global relabelings182101/2
and192101/2. This is two passages per mode from ONEbook; related views and
normalizations are not independent new source replications. All source/actual
values were previously exposed; human truth exposure is documented.

| Mode/source view | Prefix /679 | Suffix /348 | Selected/true initial head |
|---|---:|---:|---|
'''
    for mode,record in v['modes'].items():
        assert record['gate_passed'] and len(record['calibration'])==4
        for c in record['calibration']:text+=f"| {c['name']} | {c['train_correct']} | {c['suffix_correct']} | {c['head']}/{c['true_head']} |\n"
    text+='''
Each source prefix known-text head oracle is singleton; selected heads match.
This does not identify unused/absent letter entries or the physical deck order.
In particular letters passage0 meets90% but misses52 fitted and31 suffix
characters, and scores88.5354nats BETTERthan truth under the frozen objective.
This limitation precludes treating the gate as generally reliable text recovery.
No post-evaluation threshold, score, source replacement or parameter repair.

| Mode | Actual selected u | Training score | Suffix score | Controls beaten train/suffix /16 |
|---|---:|---:|---:|---|
'''
    for mode,record in v['modes'].items():
        t=record['target'];rank=record['controls_strictly_outscored'];text+=f"| {mode} | {t['head']} | {t['training_score']} | {t['suffix_score']} | {rank['training']}/{rank['suffix']} |\n"
    for mode,record in v['modes'].items():text+=f"\n{mode} normalized decoder-key SHA256 {record['target']['decoder_key_sha256']}.\n"
    text+='''
All18complete bodies were read, without inserting spaces/correcting letters.
Training-book vocabulary in the output is not an independent source clue;
MANUAL_REVIEW.md records this post-fit observation and its limits. No literal
fragment became a crib. Score ranks are descriptive, not pvalues or corrections
for the whole campaign's model selection. Mechanical replay is compatibility.

New16joint controls use N182 salt; all admitted, raw changes143,126,129,116,118,
114,122,141,131,137,131,125,130,136,136,142. They preserve both-split raw ANDbase
carrier histograms, raw ANDcarrier N15literal contexts, headers, equality/history
and no doubles. Conditional-carrier counts/pins hold for ALL83initial-head
candidates and are independently checked physically, not only for selected u.
Each target/control receives identical12x500000attempts/strict prefix selection.
All42fits/504restarts/252million proposals finish without timeout/retry/extension.

Independent physical-list/scalar Counter audit imports no producer/nativefitter.
It validates the complete161668tiny/646672bodycell codec receipt (SAMEfinite
universe as N174, not independent new evidence),49296 known related-view cells,
4108 original source body cells,25geometries/ALL83head prefix tensors, source
RNG/key/text hashes and head oracles, controls and continuous full decoding.
All1512saved initial/best/final head/maps and scalar scores/selection/counters
are checked, both512step new traces replay every proposal/RNG decision, and
3damaged fits fail. It does not replay every252million native proposal or prove
optimality. Explicit copy audit checks every declared code change/source hash
and the Finnish resource; no silent English-resource substitution occurs.

All1036 actual symbols remain sole data/corpus.json:9IV state fields plus1027
candidate body characters. Fit full[1:floor(2*n/3))679, original suffix348;
b=fullpos-1, otherwise zero-based/header-inclusive/half-open. Physical state is
continuous at cut, not reset. Native jobs contain no suffix or true key/head.
F[u] unused/null in key hashes; remaining initial-order gauge is not recovered.
No corpus fixture substitution, HTTP, game/foreign cipher code execution or
contact. No historical mechanism/key, plaintext, language or solution established.

| Artifact | SHA256 |
|---|---|
'''
    names=('PROTOCOL.md','SEMANTICS.md','setup.py','copy_map.json','check_copy.py','copy_audit.json','codec.py','engine.py','worker.py','prepare.py','mechanics_receipt.py','mechanics_receipt.json','inputs.json','fi_letters_model.npz','fi_space_model.npz','fi_letters_trace.npz','fi_space_trace.npz','preflight_audit.json','run.py','report.json','check.py','audit.json','review.py','review.json','render_outputs.py','output_manifest.json','MANUAL_REVIEW.md','TARGET_OUTPUT_fi_letters.txt','TARGET_OUTPUT_fi_space.txt')
    for n in names:text+=f'| {n} | {sha(P/n)} |\n'
    for n in ('data/corpus.json','experiments/homophonic_language/resources/fi.txt'):text+=f'| {n} | {sha(ROOT/n)} |\n'
    (P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N181'
    scope='N174fixedtopIV/uunknown/F82 modelEXACT; engine-codec-receiptBYTEsame. NEWFinnishletters29/space30 hypotheses/freshsameRautatie2passagespermode+globalviews; ALLheadoraclessingleton recovered/gatesPASS:letters627/679317/348(firstpair)679/679348/348second;space673/679343/348first662/679344/348second. LimitedNOTfullF-generalrecovery; lettersp0selectedscore88.5354natsbetterthantruth/52train31suffixerrors. ActualBOTHmodesNOcoherent9messages;lettersu63beats7/16train14/16suffix,spaceu58beats12/16train2/16suffix/descriptiveNOTpvalue-meaning. TrainingbookvocabNOTEvidence/NOcrib-repair. ALL16NEWjointcontrols preservefourcounts-pinsANDall83conditionalheadcounts/pins;42fits504restarts252mcomplete. Independent1512savedstates/161668samefinite646672cells49296known4108source/25geoms83heads/2x512ALLtrace3damages/copybindingsPASS/notallnativeproposals-globalopt. Full1036/679prefix348suffixcontinuous/previouslyexposed/humanNOTblind/no family-Finnish-exclusion/historicalkey-plaintext-language-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N182','Fixed-top IV-swap homophonic Finnish recovery and joint controls','OBSERVED',scope,'experiments/finnish_fixed_top/RESULTS.md','Independently justified surviving mechanism or identifying evidence; not training-book words as source proof, control ranks as meaning, more unchanged seeds, inaccurate character gate as general recovery, or heuristic incoherence as family/language exclusion.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N182: limited Finnish recovery passes, no coherent target text; unsolved.')
if __name__=='__main__':main()
