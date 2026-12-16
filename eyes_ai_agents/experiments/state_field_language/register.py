"""Publish N176 result and byte-preserving ledger append."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());v=json.loads((P/'review.json').read_text())
    assert a['status']=='PASS_STATE_FIELD_LANGUAGE_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json') and v['audit_sha256']==sha(P/'audit.json') and v['reviewer_sha256']==sha(P/'review.py')
    assert a['gate_passed'] and a['actual_control_fits']==17 and a['saved_key_states']==504 and a['proposals_reported']==42000000
    assert v['controls_outscored']=={'training':12,'suffix':14} and (P/'MANUAL_REVIEW.md').exists()
    text='''# N176: state-field English recovery passes calibration, no coherent Eyes text

The independently gated English search does not recover nine coherent target
messages. All four calibration views pass the frozen character threshold. This
is a scoped heuristic result, not a mechanism, framing or language exclusion.
N174 and N175 remain unchanged. No historical key, plaintext or solution is found.

Model: fullpos0 is external metadata, fullpos1 is visible initial top u of a
common arbitrary reset deck C, fullpos2+ emits a plaintext-selected non-top slot
and swaps it with top. Initial order is absorbed into homophonic map F, with
F[u] unused and hashed as null. English without spaces is hypothesized. State66
comes from the explicit field interpretation, not fitted language selection.
Metadata remains unexplained; raw no-doubles at its boundary is not predicted.
N175 contains the independent finite mechanics proof and edge-case scope.

Fresh source passages use cached N06 English final20% offsets54000/55500,
1018 characters each, random keys176001/176002 and global relabelings176101/176102.
These are two source passages from one book, not four independent source texts.
The visible state is supplied as a field, not recovered as an unknown parameter.
The letter map is unknown to the worker. Truth/original physical key/plaintext
hashes are retained in inputs.json. No coverage, metadata or no-double conditioning.
F[u] is computationally present but zero-count; its value is not identified.

| Source view | Prefix /670 | Suffix /348 |
|---|---|---|
'''
    for c in v['calibration']:text+=f"| {c['name']} | {c['train_correct']} | {c['suffix_correct']} |\n"
    t=v['target'];text+=f'''
Selected actual score is {t['training_score']} training and {t['suffix_score']}
suffix, beating12/16 and14/16 matched controls respectively. Normalized key
SHA256 {t['decoder_key_sha256']}. The complete unchanged1018-character body
output is retained in TARGET_OUTPUT.txt. Manual review finds no coherent nine
messages; no substrings became cribs or fitted letters. These descriptive ranks
are not a pvalue or evidence of meaning, especially after many exploratory
families. Reused controls are not new independent replications.

All16 N174 joint controls preserve raw and new carrier prefix/suffix counts,
literal raw ANDcarrier N15 contexts, metadata/state fields, equality/history
and no doubles; independently rechecked physically. Each target/control receives
the same8x250000 attempts and strict training-only/earliest-restart selection.
All21 fits/168 restarts/42million attempts completed. No extra seeds, retries,
suffix refit, mode switch or gate changes occurred.

The native engine is byte-identical to N173; worker changes only seed domains.
The standalone independent checker imports neither producer nor native engine.
Its physical card lists independently reconstruct sources/RNG and all21 prefix
arrays, model mass/probabilities/sanity, both-split controls and full decoding.
It checks all504 saved initial/best/final map states and scalar scores/selection,
ALL256 new trace steps including RNG decisions, and rejects3 damaged fit artifacts.
Trace moves159/48/49; outcomes10 noops/166 rejects/80 accepts. It checks2036
independently generated source body cells; conjugate views are related. The
trace/fit validation source is copied explicitly from N173 with new seeds,
while physical decoding/input/boundary validation is specific to this framing.
It does not replay all42million native proposals or establish global optimality.
N175 finite mechanics is a hash-bound dependency, not a newly repeated result.

All1036 raw symbols remain in sole data/corpus.json:9 metadata,9 state fields,
1018 body cells. Fit original full[2:floor(2*n/3))670, suffix348. New body
b=fullpos-2; otherwise zero-based/header-inclusive/half-open. State is continuous
through the cut, never reset. Workers receive no suffix or source truth.
All actual data/book resources were previously exposed; human blinding is not
claimed. Both calibration pair fits froze before automated evaluation.
No HTTP, game execution, foreign code or external messaging occurred.

| Artifact | SHA256 |
|---|---|
'''
    for n in ('PROTOCOL.md','prepare.py','engine.py','worker.py','run.py','check.py','inputs.json','model.npz','trace.npz','preflight_audit.json','report.json','audit.json','review.py','review.json','MANUAL_REVIEW.md','TARGET_OUTPUT.txt'):
        text+=f'| {n} | {sha(P/n)} |\n'
    for n in ('data/corpus.json','experiments/state_field_framing/audit.json','experiments/fixed_top_iv/inputs.json'):text+=f'| {n} | {sha(ROOT/n)} |\n'
    (P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N175'
    scope='N175stateframe/fullpos0metadata1visibleinitialtop2+swapbody; Englishunspaced hypothesis. Fresh2passages+equivalentglobalviews charactergate668/670train345/348suffix(firstpair),670/670348/348second BOTH. SourcevisibleuSUPPLIED/nothiddenheadrecovery; Funknown/noexactmapclaim. ActualALL9incoherent; score-1718.9590811778596train/-1378.3041900191354suffix; beats12/16train14/16suffixREUSEDmatchedcontrols/descriptiveNOTmeaning-pvalue. EngineBYTEsameN173/workerseeddomainonly;21fits168restarts42mcomplete/noretry-extra-seeds-suffixrepair. Independentphysicalsources2036cells/all21prefixarrays/raw+carrierbothcounts-pins/504savedstates/scalarLM/ALL256trace3fitdamagesPASS/notall42mproposals-globalopt. N175finiteproofboundNOTrepeated. Full1036/9metadata9state1018body/670prefix348suffixcontinuous/b=fullpos-2/allpreviouslyexposed/humanNOTblind. No historicalkey-plaintext-language-familyexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N176','Visible-state framed homophonic English recovery with matched joint controls','OBSERVED',scope,'experiments/state_field_language/RESULTS.md','Independently justified different surviving model/language or identifying construction evidence; not higher control ranks or fragments as plaintext, more unchanged seeds, supplied state as recovered, or failed heuristics as exclusion.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N176: recovery calibrated, no coherent target text; unsolved.')
if __name__=='__main__':main()
