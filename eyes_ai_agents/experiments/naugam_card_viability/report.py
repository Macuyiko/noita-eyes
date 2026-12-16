import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    rows=[]
    for v in r['records']:
        z=v['word_free'];p=z['parameter'];c=z['certificate']
        rows.append(f"| {v['profile']} | {p[1]} | {p[2]} | {p[3]} | {c['panel']} | {c['card']} | {c['first_empty_raw']} | {len(z['failed_panel_card_pairs'])} |")
    table='\n'.join(rows)
    report=f'''# Remaining opening candidates fail even without word guesses

All four N906remaining complete-layout aliases are impossible in a
necessary single-card projection, WITH OR WITHOUT the guessed input words.
The word-free failures therefore do not depend on English, alphabet order,
nonce label meanings, shared plaintext or a common initial key. They DO
depend on the exact listed D/S/front-window/update semantics and arbitrary
initial position for each tracked card. This is not a general Naugam-family
exclusion or proof that the rest of the puzzle has been solved.

| Profile | D | Right S | K | First failing panel index | Card | Raw position | Failing panel/card pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
{table}

Panel order is E1,W1,E2,W2,E3,W3,E4,W4,E5. Thus the certificates are
W3card37at82forD71S37K37andD61S37K37; W2card62at66forD71S37K31;
E1card48at45forD15S37K37. These are deterministic empty-set certificates,
not independent statistical replications (some share the same passage).
All9panels and ALL83labels, including unobserved-per-panel labels, checked
at their full corpus lengths. No truncated analysis corpus or key fit.

Single-card projected model: initial card position q can be ANYof83slots.
Raw0may read ANYhead0..82; later heads are0..K-1 (or the separately guessed
singleton when conditioned). At each observed symbol equal to the tracked
card, h=q is required. Otherwise h=q is forbidden; h=q-D can move the card
passively, and any other allowed head leaves its slot unchanged. Apply the
swap then RIGHTrotation. Forward sets enumerate all possible positions in
this EXACTbinary observation projection. An empty set means no physical
deck path can exist, even if each panel had an unrelated starting deck.
Nonempty sets would have been only necessary viability, never a key witness.

At every step, word-conditioned sets are subsets of word-free sets. Both
fail for every tested alias. This closes ALLfrozen N904phrase/layout/offset
cases when combined with its exact prefix screen and N906transport checks.
It does not reject English generally, keyed alphabets, different phrases,
input homophones, arbitrary read sets or other mechanisms. Do not start a
larger arbitrary phrase list to replace these failed guesses.

The underlying one-card suffix principle was already used in N884inside
rootDFS. That old test had ordinary first heads and no guessed words, and
did not run an actual full83key search. N907does NOTclaim a new cipher
mechanism or repeat its root search; it applies a fresh explicit first83/
word-conditioned and word-free parameter scope without native solving.

Controls: ALL64800n5K2length4binary observation/head-domain specifications,
allD/S, all first-domain singleton/full choices, later singleton/full choices,
and all initial positions, checked at EVERYprefix against brute head-sequence
paths. IncludesD0/S0. Full1036N905supplied-source paths survive with its own
60known inputs ANDwithout; actual source positions remain in every domain.
N905negative reproduced (E1card62emptyraw13). No raw-key recovery claim.

Independent audit constructs explicit full physical swap/rotation arrays
for every possible head, then enumerates heads to build transition bitmasks.
It recomputes EVERYforward set/hash/failure/certificate rather than using
the producer's scalar two-destination shortcut. No checker imports the
producer. Source true paths retained. Runtime{r['seconds']:.3f}s<90s;
independent audit{a['seconds']:.3f}s. No native solver, selection tuning or
retry. Initial missing whitespace caused a parser error before execution;
whitespace-only fix/initialfile retained, model/input/budget unchanged.

Fullsolecorpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data previously exposed; no blindforecast/pvalue/language/key/
solution. Exact input/source/code/domain hashes and position-set certificates
in result.json/audit.json. Coordinates zero-based/header-inclusive/half-open.

Commands: uv.exe run --no-project python -B
experiments/naugam_card_viability/run.py, check.py, report.py.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N906,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N907','Whole-row one-card viability closes remaining N904opening profiles without word assumptions','OBSERVED',
         'N884onecardsuffix principle NEWexplicit actual full83noncefirst/allinitialq/bodyfrontK scope, no rootDFS/native. ALL4N906remainingaliases all9panels83cards complete1036, conditionedA3/B6knownwords ANDwordfree. ALLwordfree PROJECTED_IMPOSSIBLE: D71S37K37 W3card37raw82(1failedpair); D71S37K31 W2card62raw66(5); D15S37K37 E1card48raw45(9); D61S37K37 W3card37raw82(1). Forward exact binarysinglecard paths allow arbitrary unrelatedinitialpaneldecks; emptysets excludeonlythoseparams/windows/semantics without English/key/nonce-label premises. Conditioned subsetfree checked. N904finitephrase-layout-alloffset budget nowclosed via N904prefix+N906+N907, notEnglish/mechanismfamilyexclusion. ALL64800n5K2length4indicator/HSspecs/bruteallheadpaths everyprefix incD0S0; suppliedN9051036truepositionpaths retained with/without60knownheads; N905negativecard62raw13 reproduced. Independent physicalarray/headenumeration transitions recomputeEVERYdomainhash/certificate PASS. Runtime21.323<90/audit7.263/no solver/recovery/tuning. Parserwhitespacefixbeforeexecution retained/modelunchanged. Solefull1036/allpreexposed/raw0coords/no blindprediction/pvalue/PTkeylanguage/solution. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_card_viability/RESULTS.md',
         'Do not expand failed arbitrary English phrases. New identifying scope could scan allD/S maximal guaranteednodouble windows with free83first using validated bitset projection; calibrate first and independently audit exclusions. Passing projection remains not a full key.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    rec=dict(id='N907',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
if __name__=='__main__':main()
