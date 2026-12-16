import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert a['result_sha256']==sha(HERE/'result.json')and a['checker_sha256']==sha(HERE/'check.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    control=json.loads((HERE/'control.json').read_bytes());actual=json.loads((HERE/'actual.json').read_bytes());table=[]
    for summary,case in zip(a['outcomes'],[control,actual]):
        table.append(f"| {summary['tag']} | {summary['status']} | {summary['sweeps']} | {summary['removed_head_bits']} | {summary['removed_root_bits']} | {case['seconds']:.3f} |")
    text=f'''# Shared-head card propagation remains too weak to identify a key

The exact83D33RIGHTS8K41/full83publicfirst/commoninitialroot case remains
UNRESOLVED. Both unchanged source899000and actual corpus reach a nonempty
necessary-relaxation fixedpoint after two sweeps. No key, plaintext or
compatibility witness was found, and no exclusion follows. Older native
UNKNOWNresults for this slice are unchanged.

| Case | Result | Sweeps | Removed head values | Removed root positions | Propagation seconds |
|---|---|---:|---:|---:|---:|
{chr(10).join(table)}

Actual retains42759of42854initial head-domain values. Only12of1027body
cells are narrowed:10have32choices,1has38,1has39; remaining1015have41.
All9firstheads retain83choices. No head is fixed. For initial card slots,
ONLYcard66narrows from83to74possibilities; all82other cards retain83.
Matching remains possible. That arbitrary domain matching is NOTa physical
deck witness. These are unary-domain counts, not an entropy estimate or
count of full compatible keys. This result does not justify another
unchanged large Painless recovery run.

The new calculation shares the SAMEinput-head domain at a cell across
all83card trajectories. Each card's full observed/not-observed stream
has forward/backward position-state support. A head value is retained
only if that card admits a full path using it. Initial card domains are
intersected across9panels, then checked for a perfect matching. No guessed
word, language, plaintext equality, keypin, firstheadoutside restriction,
long-reference assumption, branch/search or arbitrary completion.

The underlying one-card principle is old (N884/N907). N500repeat endpoint
graphs/initial-slot matching were inspected: intermediate passive-capture
head requirements were existential independently for each card. This
experiment exposes those supports to the other cards via shared head
domains and reaches its actual fixedpoint, not a timeout. It still loses
higher-order correlations and did not materially narrow this instance.
No blanket all6806parameter screen was repeated.

Control899000is byte-identical to the earlier full1036source with one
different secondbody input and a later matching current input. Every true
initial card position and every true input remain after every sweep;
the independent final audit verifies every true position on every source
card's forward/backward path. Control key/words are used ONLYfor checking,
not initialization or worker requests. All initial domains are unrestricted.
This necessary-condition method never attempted raw-key recovery, and
the source certificate is not described as such.

Preflight: ALL9216n3F/B/H/D/S/observedbit support specifications against
literal physical permutations, plus10000seeded n5arbitrary subsets. All
15360complete tiny root permutations checked with all true physical
root/head unions preserved throughout propagation, including headerdouble,
bodydouble, current-head resync and duplicate-nonce fixtures. N905known
card62negative correctly has no path. IncludesD0/S0local boundary cases.

Sixteen process workers configured for full-size Jacobi sweeps, all using
the SAMEold snapshot. The entire run is short; no claim of16sustained busy
CPUs follows. Frozen64sweep/600s percase budgets were not approached;
both stop at genuine fixedpoints. Complete old/new domains and every
removed bit's card/panel cause are recorded. No key hints, timer changes,
native SAT run, retries, parameter tuning or new source selection.

Independent audit enumerates individual physical head swaps/rotations,
not the producer's two-destination shortcut. Every removal reason is
recomputed from its old snapshot; matching witnesses checked. All747
card/panel constraints in EACHfinal fixedpoint are independently recomputed,
agree with the compact formulas, and support all remaining head/root values.
Small controls independently checked using full-array permutations and a
stationary physical decoder. Audit{a['seconds']:.3f}s; no invalid pruning.

Full sole data/corpus.json1036loaded; all actual data previously exposed.
No blind holdout, pvalue, language/key/plaintext or solution established.
Coordinates raw0based/header-inclusive/half-open. Corpus/source/code/key/
word/domain/removal hashes in manifest/result/audit. Other parameter scopes
untouched. The puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_shared_heads/preflight.py, run.py, check.py, report.py.
'''
    (HERE/'RESULTS.md').write_text(text)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N908,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N909','Shared-head regular-constraint support and common-root matching on unresolved D33S8nonce slice','UNRESOLVED',
         '83D33RIGHTS8K41/full83first/commonroot/full1036/noPTtiescriblanguagepins. NEWJacobi fullsinglecard F/B head-support at EVERYcell shared across83cards; rootinitialB0intersection across9panels+perfectmatching/no edgepruning. NotN500endpoint-only orN884rootDFS. Source899000BYTEIDENTICAL/GTnotrequests/allinitialdomainsfree; sourceANDactualOPEN_RELAXATION fixedpoint2sweeps, no caps. Actual95headvalues+9rootpositions removed:12bodycells32/38/39choices,1015body41,9first83; ONLYcard66root83->74/allother82full83. Source36head+9root removals/ALLtrueheadrootANDfinalF/Bpositions retained. NOkey/witness/exclusion/recovery and oldernativeUNKNOWNunchanged; domaincountnotkeyentropy. Complete9216n3physicalF/B/Hsupport+10000n5subsets;15360tinyphysicalroots/trueunionpreservation;N905no-pathnegative. Everyremoval reason independentperhead swap audit; all747constraints EACHfinalfixedpoint compact/literal equality+allremainingvalues supported; sourcephysicalreplay/matchingchecked.16processworkers configured shortsubsecondprop/no16sustainedCPUclaim/64sweep600snotapproached. Allsole1036/preexposed/raw0coords/no forecastpvalueplaintextlanguagekeysolution. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_shared_heads/RESULTS.md',
         'Do not add these few domains to another unchanged Painless timeout or redoN500sweep. Seek demonstrably stronger multi-card correlations, with a tiny strict-strength witness/recovery control before investing in full83scope.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    rec=dict(id='N909',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
if __name__=='__main__':main()
