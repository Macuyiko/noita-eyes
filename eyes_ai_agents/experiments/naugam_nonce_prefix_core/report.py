import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()+b'\n').hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),tiny_root_key_sha256=r['source_key_hashes'],
        sharp83=[dict(tag=c['tag'],key_sha256=c['key_sha256'],words_sha256=digest(c['words']),rows_sha256=digest(c['rows']),actual_raw_interval=c['actual_raw_interval_fitted'],actual_cells_fitted=c['actual_cells_fitted'])for c in r['sharp83']],
        negative_controls=[dict(tag=c['tag'],key_sha256=c['key_sha256'],words_sha256=digest(c['words']),rows_sha256=digest(c['rows']))for c in r['negative_controls']],
        key_serialization='compact JSON array + LF',coordinates='zero-based/header-inclusive/half-open',theorem_sha256=sha(HERE/'THEOREM.md'),full_actual_key_fitted=False)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    report=f'''# Safe opening cores for public full-domain nonce initialization

N897 establishes the weaker opening constraints needed for a distinct
initialization hypothesis: raw0 selects any card in a common root, applies
the same fixed-offset swap/rotation, then body heads use the fixed window.
No nine free decks, ordinary-first restrictions, crib/PT equality policy,
language, or header-role assertion. N869's bare D33/S8/K41 nativeUNKNOWN
remains valid; this is new identifying inference, not its retry or exclusion.

For m distinct nonces and a common body prefix excluding their nonce labels,
nested nonempty sets share the ENTIRE input word. Lose at most one panel
per NEW CT label INCLUDING THE FIRST, none on repeats. Bound=max(1,m-distinct).
Each nonnonce card was initially passively touched in at most one panel;
common subsequent permutations preserve the other positions. Full proof
in THEOREM.md. No universal no-double or unwrapped-offset condition required.
The ordinary-first bound m-distinct+1/all-first-body-heads-equal is invalid here.

Two explicit83-card D36/S1/bodyK37 constructions make that distinction
concrete. Eight versus one different first body heads fit all actual first
labels plus66 (18cells). Seven(36,36),one(36,0),one(0,36) fit first labels
plus[66,5] (27cells). Largest whole-word classes8 and7 attain the weaker
bounds. These are deliberately exposed raw[0:2)/[0:3) PREFIX FIXTURES,
not full1036 replays or historical keys. Remaining root labels filled once
in sorted order, no seed search/repair. Independent stationary replay,
all root/word/state hashes and source-prefix coordinates are recorded.

Complete finite validation:{audit['configurations']} parameter/nonce-group
configurations at n5/7/9, ALL D/S, specified complete first-head groups,
body continuations through fixed depth4. {audit['canonical_prefixes']}
canonical prefixes/{audit['repeated_label_cases']} repeated-label cases;
{audit['first_body_outlier_cases']} first-body outlier cases. Reverse-labelled
roots have equal canonical traces. Independent stationary-location/maximal-
subset auditor checks all{audit['physical_prefix_replays']} physical prefixes,
domains/counts/trace hashes. Label-renaming equivariance and induction, not
83! enumeration, support the general theorem. Producer{r['seconds']:.6f}s,
auditor{audit['seconds']:.6f}s, frozen90s guards; depth4 explicit, no hidden cap.

Three independently replayed premise-negative controls isolate allowing
nonce labels in the shared body prefix, different roots, or repeated nonce
labels. Each breaks the stated bound while keeping the other premises.
All use universal-no-body-double parameters. Header-to-body doubles remain
legal and occur in the first control; no wrong ordinary-header ban.

Full sole actual data/corpus.json1036cells loaded, no substituted benchmark.
Symbolic extraction gives2eligible whole-word blocks: global9 raw[1:3)
with bounds8/7; B6 raw[1:5) with bounds5/4/3/2. Which panels survive and
which input indices/letters occur remain unknown. All data exposed, no full
actual key fitting/native run/heldout prediction/pvalue/statisticalnull/
language/historical plaintext/solution. This is a construction and proof
needed before a separately frozen nonce recovery attempt, not recovery itself.

Initial script had two conditional-expression whitespace syntax errors;
it never executed experiment code. Syntax-only correction retained with
initial file/setup record; plan/model/budget/constructions unchanged.

Commands: uv.exe run --no-project python -B
experiments/naugam_nonce_prefix_core/run.py, check.py, then report.py.
Exact input/key/word/CT hashes in input_hashes.json; raw0-based,
header-inclusive, half-open coordinates.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N896,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N897','Safe whole-input-word cores after full-domain public nonce with sharp83 prefixes','OBSERVED',
        'NEWcommonroot/fullnonce0..n-1 thenfixedbodyR/emit-swapD-rightS/unique nonces/sharedbodyprefix avoidsnonce labels. Nestednonemptywholewordcores lose<=1perNEW CT INCLUDINGFIRST/0onrepeat; size>=max1,m-distinct, notordinarym-distinct+1. No universalnodouble/offsetnowrap assumption. Proofpassivetouch<=1/commonsubsequentpermutation. Complete10609n5/7/9configs ALLD,S/fullspecifiedfirstgroups depth4;284342canonicalprefixes110707repeats3148firstbodyoutliers/568684independentstationary-subset physicalreplays/label-equivariance PASS. TwoEXPOSED83D36S1K37prefixfixtures fitactual18/27cells ONLY:8samefirstheads/7samewhole2headwords sharp vsordinary9/8false; full1036loadedNOTfullfit.3isolatedpremisecontrols headerlabel/differentroot/duplicatenonce incllegalHEADERdouble PASS. Actual2blocks global9raw1:3=>8,7 /B6raw1:5=>5,4,3,2 unknownmembership. No native/keyrecovery/actualcompatibility exclusion/PTlanguage solution; N869UNKNOWNunchanged. Initialsyntaxonlyfixbeforeanyexecution/recordretained. AuditSHA256='+sha(HERE/'audit.json')+'; TheoremSHA256='+sha(HERE/'THEOREM.md'),
        'experiments/naugam_nonce_prefix_core/RESULTS.md',
        'Use independently proved nonce-specific inference on bareN869physicalcore with complete tinyprojections/full83recovery before targetfit. Do not inheritordinaryN874/N875/N889/N895clauses, prefixfixturesas1036fit, nonceROLEasfact, majoritycolumnaswholeword, or UNKNOWNasexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N897',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
