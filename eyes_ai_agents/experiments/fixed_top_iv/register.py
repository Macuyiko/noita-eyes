"""Publish descriptive N174 artifacts and append one byte-preserving ledger row."""
import csv, hashlib, io, json
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());v=json.loads((P/'review.json').read_text())
    assert a['status']=='PASS_FIXED_TOP_IV_AUDIT'
    assert a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json')
    assert v['audit_sha256']==sha(P/'audit.json') and v['reviewer_sha256']==sha(P/'review.py')
    assert a['saved_key_head_states']==1512 and a['proposals_reported']==252000000
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']
    lines=['# N174: fixed-top IV-swap search audited; no recovered message','',
      'Both prefrozen English modes passed their synthetic recovery gates. Neither',
      'training-selected Eyes decoder produced coherent complete messages. This is',
      'a scoped heuristic result, not a cipher, language or header-role exclusion.','',
      'Model: a common arbitrary 83-card initial deck has unknown top card u.',
      'The first raw symbol h is an IV swap output, with a self-swap allowed.',
      'Each plaintext letter selects a non-top physical slot, emits its card and',
      'swaps that slot with the top. A shared homophonic slot map supplies letters.',
      'Initial order is absorbed into F except u: from the variable-pivot base',
      'carrier b, use h when b=u and otherwise b. F[u] is unused and hashed as',
      'null. SEMANTICS.md gives the model-conditional reduction and control proof.',
      'Any nonrepeat stream is mechanically compatible; replay alone proves no',
      'meaning or historical mechanism. This differs from N173 variable pivot.','',
      'Fresh calibration uses two final-20% passages per normalization of the same',
      'cached English book, offsets48000/49500, plus equivalent global relabelings.',
      'These are two source passages per mode, not four independent source texts.',
      'Workers recover unknown u and F without source truth. Known-text prefix',
      'head oracles were singleton; all selected calibration heads matched them.',
      'Recovery thresholds were >=90% prefix and suffix characters, not exact',
      'letter-map or physical-order recovery. Human truth exposure is documented',
      'in MANUAL_REVIEW.md; both pair fits froze before automated evaluation.','',
      '| Mode | Calibration prefix /679 | Calibration suffix /348 | Actual u | Controls beaten train/suffix /16 |',
      '|---|---|---|---|---|']
    for mode,x in v['modes'].items():
        assert x['gate_passed'] and len(x['calibration'])==4
        t=x['target'];rank=x['controls_strictly_outscored']
        lines.append(f"| {mode} | "+','.join(str(c['train_correct']) for c in x['calibration'])+' | '+','.join(str(c['suffix_correct']) for c in x['calibration'])+f" | {t['head']} | {rank['training']}/{rank['suffix']} |")
        out='Frozen model-conditional BODY output; NOT recovered plaintext.\n'
        out+='Body b=fullpos-1; fullpos0 used as IV swap output.\n'
        out+='Normalized decoder key SHA256 '+t['decoder_key_sha256']+'\n\n'
        for name,body in x['frozen_body_text'].items():
            assert len(body)==len(corpus[name])-1
            out+=f'{name}: IV raw h={corpus[name][0]}\n{body}\n\n'
        (P/f'TARGET_OUTPUT_{mode}.txt').write_text(out,encoding='utf8')
        lines+=['',f"{mode}: selected training score {t['training_score']}, suffix score {t['suffix_score']}; normalized key SHA256 {t['decoder_key_sha256']}."]
    lines+=['','All16 new joint controls were admitted. They preserve per-panel raw AND',
      'base-carrier prefix/suffix counts and literal pinned contexts, headers,',
      'equality/history and no doubles. Conditional carrier counts and pins are',
      'independently checked for ALL83 head choices, not just selected heads.',
      'Changed raw cells:137,130,134,106,126,119,115,112,120,110,148,110,127,124,113,130.',
      'Same12x500000-attempt search and training-only selection apply to every',
      'case. All42 fits/504 restarts/252million proposals completed; no retries,',
      'extra seeds or suffix refits. Score ranks are descriptive, not pvalues.','',
      'The independent checker imports no producer, codec, engine or worker.',
      'It replays all161668 tiny physical cases/646672 body cells and the complete',
      'producer mechanics receipt,49296 known-key related-view cells,4108 source',
      'body draws,25 input geometries with all83 head tensors, source RNG/oracles,',
      'all1512 saved initial/best/final head/map states, scalar language scores,',
      'selection/counters and continuous physical prefix/suffix decoding.',
      'Two independent512-step traces check all four move types and RNG decisions;',
      'three damaged fit artifacts are rejected. It does not replay every one of',
      'the252million compiled proposals or prove global optimization.','',
      'Sole data/corpus.json retains all1036 raw cells. Fullpos0 supplies IV state;',
      '1027 body cells remain. Fit full[1:floor(2*n/3))679, original suffix348;',
      'state is continuous at the cut. Coordinates are zero-based/header-inclusive/',
      'half-open unless body b=fullpos-1 is explicitly named. All actual data and',
      'book resources were previously exposed: retrospective evaluation only.',
      'No HTTP, game execution, foreign code or external contact occurred.',
      'No mechanism, historical key, plaintext, language or solution is established.','',
      '| Artifact | SHA256 |','|---|---|']
    names=('PROTOCOL.md','SEMANTICS.md','codec.py','engine.py','worker.py','prepare.py','mechanics_receipt.py','mechanics_receipt.json','run.py','inputs.json','en_letters_model.npz','en_space_model.npz','en_letters_trace.npz','en_space_trace.npz','preflight_audit.json','report.json','check.py','audit.json','review.py','review.json','MANUAL_REVIEW.md','TARGET_OUTPUT_en_letters.txt','TARGET_OUTPUT_en_space.txt')
    for n in names: lines.append(f'| {n} | {sha(P/n)} |')
    lines.append('| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |')
    (P/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
    before=ledger.read_bytes();pins=manifest.read_bytes()
    assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N173'
    scope='Ordinary fixedphysicaltop0/firstIVswap model with unknown common initialhead u; C absorbed exceptu/F82->26or27; NOTN173variablepivot. Bothfresh2passages+globalconjugates gatesPASS exactknowntextprefixhead/674..678of679train341..347of348suffix; limitedsamebook/notgeneral-exactmaprecovery. ActualbothmodesNOcoherent9messages:letters u77/train-1704.6684/suffix-1476.9933 beats13/16train2/16suffix;space u10/train-1979.2428/suffix-1741.1907 beats1/16train6/16suffix. ALL16NEWcontrols preservefourraw+basecounts-pins ANDall83conditionalheadcounts-contexts. 42fits504restarts252mproposalsALLcomplete; independent1512savedstates/161668tiny646672cells/49296known4108source/2x512ALLtraces3damagesPASS/notallproposals-globalopt. Full1036/679prefix348suffixcontinuous/previouslyexposed/humanNOTblind pairfreezeautomatic. ReplaycompatibilityONLY/nohistoricalkey-meaning-language-familyexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N174','Fixed-top IV-swap unknown-head homophonic English recovery and joint controls','OBSERVED',scope,'experiments/fixed_top_iv/RESULTS.md','Independent construction or framing evidence, or separately prefrozen justified model with fresh recovery calibration; not head/letter fragments as cribs, more unchanged seeds, compatibility as meaning, or failed heuristic fits as exclusion.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
    after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):
            assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated))
    print('Registered N174; no recovered plaintext or solution.')
if __name__=='__main__':main()
