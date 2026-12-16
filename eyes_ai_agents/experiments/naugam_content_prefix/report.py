import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());b=json.loads((HERE/'source_audit.json').read_bytes())
    assert a['status']==b['status']=='PASS'and r['status']=='COMPLETE'
    assert sha(HERE/'result.json')==a['result_sha256']and sha(HERE/'check.py')==a['checker_sha256']
    assert sha(HERE/'source.json')==b['source_sha256']and sha(HERE/'source_check.py')==b['checker_sha256']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    config=json.loads((HERE/'config.json').read_bytes());ps=r['canonical_profiles'];rows=[];diagnostic=[]
    for w in r['accepted']['actual']:
        p=ps[w['profile']];aliases=p['aliases'];Ks='/'.join(str(v)for v in sorted({x['K']for x in aliases}));layouts='/'.join(str(x['layout'])for x in aliases)
        rows.append(f"| {w['profile']} | {aliases[0]['B6']!r} | {layouts} | {Ks} | {w['D']} | {w['S']} | {len(w['bindings'])} |")
        delta=(w['D']+w['S'])%83
        for alias in aliases:
            if alias['K']<=delta<=83-alias['K']:diagnostic.append(dict(profile=w['profile'],D=w['D'],S=w['S'],delta=delta,**alias))
    (HERE/'actual_prefix_witnesses.json').write_text(json.dumps(dict(corpus_sha256=sha(ROOT/'data/corpus.json'),coordinates=r['coordinates'],profiles=ps,witnesses=r['accepted']['actual'],conditional_root_ambiguity=a['conditional_root_ambiguity'],historical_plaintext_or_key_established=False),indent=2)+'\n')
    (HERE/'postscreen_diagnostic.json').write_text(json.dumps(dict(post_selection=True,pre_registered_filter=False,rule='K <= (D+S)%83 <= 83-K',surviving_complete_layout_aliases=diagnostic,full_alphabet_layout_assumption_required=True),indent=2)+'\n')
    table='\n'.join(rows);minfree=min(v['arbitrary_remaining_slots']for v in a['conditional_root_ambiguity']);minbits=min(v['root_completion_lower_bound_log2']for v in a['conditional_root_ambiguity'])
    report=f'''# Conditional opening words: nine prefix fits, no decryption

An exact finite screen found9compatible phrase/layout/offset profiles,
covering6distinct(D,S)pairs. They are explicit PREFIX witnesses under extra
hypotheses, not a historical key or established English plaintext. All
survivors use the guessed A3opening `this is the `; that is a fitted guess,
not recovered text. No survivor uses D33S8 under this frozen guess list.

Frozen choices: A3(E1,W1,E2) one of `this is the ` / `those who seek `;
B6other six one of `the ` / `there` / `their` / `thus `. Exact spaces and
endpoints are in config.json. Eight fixed complete alphabet orders, sizes
31/37/63, also listed there. Alphabet order, language and nonce semantics
are hypotheses. Phrases were chosen AFTER seeing the common-prefix shape.
No word completion, new phrases, layout edits or rescoring followed.

64raw phrase/layout cases merge into56different used-head-word pairs.
Each was tested at ALL6889D/S values, including zero, WITHOUT a no-doubles
filter:385784profiles per dataset. Same selection budget for actual,
one supplied-key full-shape source, and affine-renamed actual. Each dataset
was loaded full1036; only declared prefix intervals enter this screen.

| Profile | B6guess | Layout index | Complete alphabet K | D | Right S | Body root bindings |
|---|---|---|---|---:|---:|---:|
{table}

Every table row has a bijective root and9distinct nonce heads that physically
replay all its assigned prefix cells. `actual_prefix_witnesses.json` stores
the conditional body bindings separately from chosen nonce positions and
arbitrary root completion. Only12or13root positions are forced by the body
words under these hypotheses. Even AFTER fixing the chosen nonce positions,
at least{minfree}! (~2^{minbits:.1f})root completions preserve each shown
prefix. This lower bound says nothing about how many extend to all1036cells.
Unused alphabet characters do not identify K from these short phrases;
exactly identical used-head words were merged even when complete-layout
aliases have different K. No full key or plaintext has been recovered.

Why the screen is exact for these prefixes: within each class, identical
HYPOTHESIZED input words and shared CT avoiding all its nonce labels imply
no passive partner was read (N898first-encounter theorem). The root-rotated
reference therefore emits that whole known word. Its origin positions
q_t depend only on D/S and the known head word, binding root[q_t]=CT_t.
Both directions of the root bijection are enforced. A complete matching
assigns distinct nonce positions, respecting existing Hbindings and keeping
their +Dpartner origins outside the protected body origin set. Any unused
root labels may then be permuted freely. This is necessary AND sufficient
for the STATED prefixes, not for the full messages.

Actual:385775binding conflicts,0matching failures,9accepted. The whole
affine renaming c->(7c+11)%83 gave the same decision for EVERYcandidate.
That preserves all equality/prefix/nonce structure and checks label
invariance; it is not a statistical null or independent evidence for English.
Source:339389binding conflicts,2612matching failures,43783accepted,
including the planted trueD33S8/profile7. Different source/actual hit counts
are NOT a significance result: actual repeated-card structure influenced
the selected phrases and the source is a correctness/recovery control.

One seed904000, no resampling: known sourceD33S8/K37; nine-panel lengths
match full corpus. Fixed A3`this is the `/B6`there` heads, shared random
extensions retain A3length24/B6length5/B4length9/last3length20 opening
structure. Nonce/partner avoidance is constructed, remaining key and suffix
inputs seeded once. All83BODYlabels and37BODYheads occur, with no body
doubles. Root and ALL1027body inputs independently regenerated; full1036
physical replay checked. This control retains true parameters but does not
recover its original arbitrary root from the partial crib.

Independent audit recalculates EVERYcandidate using rotated arrays instead
of the producer's stationary origin array. Accepted prefix keys are all
replayed with independent stationary card positions:43801witnesses across
three datasets. Matching failures have deficient Hall sets; the producer
matching routine also agrees with brute force on all4096graphs on3left/
4right vertices. Hashes in result/audit/source_audit.json. Screen runtime
{r['seconds']:.3f}s, below frozen120s; no native solver or tuning.

Post-screen diagnostic, explicitly NOT a pre-registered selection filter:
the known sufficient no-doubles condition K<=(D+S)%83<=83-K holds for one
of the LISTED complete-layout aliases: profile5/D49S72/K31, alphabet
`abcdefghijklmnopqrstuvwxyz.,!? `. It does not hold for the other listed
complete layouts at their listed K. This does not establish that condition
as the explanation of observed no-doubles, K31, this alphabet, these phrases
or this mechanism. Truncating/extending/rekeying alphabets would be NEW
hypotheses; no claim that other head mappings are excluded. Any full-message
test of a selected alias needs a separate frozen recovery/evaluation plan.

Full sole corpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data previously exposed; raw0based/header-inclusive/half-open.
A necessary/sufficient prefix match is compatibility only, no heldout
prediction or solution. Full puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_content_prefix/run.py, check.py, source_check.py, report.py.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N903,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N904','Frozen conditional opening phrase and ordered-alphabet prefix compatibility','OBSERVED',
         'NEWcontent route original83emit-swap-right/commonroot/fullnonce; 2A3phrases x4B6phrases x8fixedlayouts31/37/63=64raw/56exact-used-head profiles; ALL6889D/S each385784/dataset no no-double filter. N898conditional identicalPT+sharedCT avoidingH =>Pabsent/ref root origin binding. Bijective bindings+complete9nonce-position matching exact for STATEDprefixes. Actual9prefixwitnesses/6offsetpairs allA3this-is-the/noD33S8;385775bindingfails/0noncefails. 12or13bodybindings, >=61!rootcompletions evenfixedchosen9nonce slots, no full1036keyclaim. Affine7c+11 fullCTrenaming everycandidate invariant, NOTstatnull. Seed904000source full1036/all83bodylabels37heads/prefixshape24/5/9/20, key/all1027inputs independentregen/fullreplay; trueD33S8profile7retained among43783prefixfits, NOTrawkeyrecovery. EVERYcandidate independentrotated-origin+stationary physicalwitness audit43801accepted; Hallnegativecerts/all4096matchinggraphs PASS. Runtime8.157s<120 no native/tuning/extra words. Exactphrases/alphabet/nonce hypotheses/alltargetexposed/fullsolecorpus/raw0coords/no languagePTkeysolution. PostscreenNOTpreregisteredfilter: only LISTEDcomplete-layoutalias p5D49S72K31 satisfies universalnodouble; no broader alphabet exclusion. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_content_prefix/RESULTS.md',
         'Separately frozen full-message/source-recovery test of an explicitly selected conditional candidate if justified. Do not promote prefix English to PT, rawcompletion to key, aliasselection to statisticalevidence, or expand failed phrase lists.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    rec=dict(id='N904',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,
             previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
if __name__=='__main__':main()
