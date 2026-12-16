import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert a['status']=='PASS'and a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    rows=[]
    for v in r['records']:
        first=v['panels'][0];info='needs head'+str(first['rejection']['head'])if first['rejection']else'conditional '+repr(first['additional'][0]['conditional_character'])
        rows.append(f"| {v['profile']} | {v['alias']['layout']} | {v['parameter'][1]} | {v['parameter'][2]} | {v['parameter'][3]} | {v['status']} | {info} |")
    table='\n'.join(rows)
    text=f'''# Exact transport leaves three frozen opening profiles unresolved

Six of N904's ten complete-layout aliases fail at the first uncribbed read.
Four aliases, representing three used-head profiles, survive this necessary
test. No new words, alphabet changes, offset tuning or key fitting occurred.
This is NOT recovered plaintext or full-corpus compatibility.

| Profile | Layout index | D | Right S | K | Outcome | E1raw13 |
|---|---|---:|---:|---:|---|---|
{table}

All candidates guessed A3`this is the ` through raw12. Observed E1/W1/E2
raw13=62repeats raw4. Once a card is emitted at a guessed head, every
subsequent guessed position permutation fixes that card's position. The
next observed repeat forces a head; out-of-window heads are impossible.
This proof requires no initial deck, nonce framing, B6guess or other panel.
Each of the six rejections has an independent small physical-array witness
in audit.json. N905profile5requires head51, agreeing with its separate proof.

Survivors p7D71S37(layout0/K37or layout6/K31), p8D15S37(layout1/K37),
p11D61S37(layout4/K37) force one additional A3head, interpreted respectively
as `h`, `7`, `7` under their HYPOTHESIZED charts. These are conditional
consequences, not grounds to complete a word or promote a candidate for
looking English. A3raw14=32is unseen in the tracked prefix, so transport
stops there. B6panels are treated with the same rule and stop at their own
first unseen card. All four extended nine-panel prefix witnesses replay.

The complete listed survivor alphabets permit ciphertext doubles; actual
plaintext could still avoid the input bigrams producing them. Universal
no-doubles was NOT a filter here, and its sufficient rule is not an
established property of the puzzle. Remaining aliases must not be discarded
merely for allowing doubles. Unknown-frontier stops are not exclusions.

Calibration: ALL75000local transport cases (ALL120five-card roots x5heads
x5trackedcards x5D x5S) agree with independent full-array updates. Complete
N905source1036true inputs checked by transport and independently encrypted.
Independent audit checks every observed repeat in every known/forced word,
the next-read rejection certificates, true unknown-card boundaries and all
surviving extended prefix keys. No solver, new seeds or raw-key recovery
claim. Runtime{r['seconds']:.3f}s<30s budget. No selection changes/retries.

Full sole data/corpus.json1036 retained; all actual data previously exposed.
This is retrospective inference under fitted hypotheses, no blind forecast,
statistical score, language identification or solution. Corpus/key/code/
prior results hashes in result.json/audit.json. Coordinates raw0based,
header-inclusive, half-open. Other guessed-word/alphabet/mechanism scopes
remain untouched. Root ambiguity from N904persists after these forced reads.

Commands: uv.exe run --no-project python -B
experiments/naugam_known_transport/run.py, check.py, report.py.
'''
    (HERE/'RESULTS.md').write_text(text)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N905,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N906','Exact one-card transport of every frozen N904opening alias','OBSERVED',
         'ALL9N904profiles/10complete-layout aliases, NO new words/layouts/offsets/keyfits/nodoublefilter. Given head emits card then fixed swaps/RIGHTS determine next observed repeat without root/nonce/B6 assumptions. A3raw13=62 repeatsraw4:6aliases require unavailable heads43/53/51/44/44/70 and fail. Fouraliases/3profiles survive: p7D71S37K37or31/layout0or6 forced8->conditionalh; p8D15S37K37/layout1 forced34->conditional7; p11D61S37K37/layout4 forced8->conditional7. StopfirstunseenA3raw14=32/no wordcompletion. All9panels tested; allsurvivingextendedprefixkeys replay. ALL75000fivecard local physical transport cases/sourceN905full1036trueinput+independentphysical replay PASS; everyrejection repeatedcard arraycertificate/unknownfrontier independently audited. No native/recovery/language/plaintext/solution; fullsole1036/allpreexposed/raw0coordinates/no blindforecast/pvalue. Otheralphabetswordsmechanisms unresolved; allows-doubles survivors not excluded. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_known_transport/RESULTS.md',
         'If full-message test justified, freeze remaining3profiles with equal selection/recovery budgets and controls preserving no-CTdoubles via inputbigram exclusion. No language-based survivor choice, newphrase completion or wideralphabet rescue after failures.']
    out=io.StringIO(newline='');csv.writer(out,lineterminator='\r\n').writerow(row);after=before+out.getvalue().encode();newhash=hashlib.sha256(after).hexdigest()
    newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    rec=dict(id='N906',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
if __name__=='__main__':main()
