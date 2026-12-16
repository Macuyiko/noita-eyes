import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
    cases={r['tag']:r for r in audit['outcomes']};actual=cases['actual'];control=cases['control']
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f}s |"for r in audit['outcomes'])
    if actual['status']=='UNSATISFIABLE':meaning='Actual native UNSAT is scoped evidence against this fixed setting. No independently checked proof is supplied; no formal family exclusion.'
    elif actual['status']=='SATISFIABLE':meaning='Actual SAT is a frozen full physical compatibility witness, requiring separate plaintext/key interpretation. No historical identification follows from fit alone.'
    else:meaning='Actual UNKNOWN leaves this setting unresolved; it is not excluded.'
    calibration=('Control returns a complete physically valid model. Exact root/head identity is diagnostic, not assumed unique.'if control['status']=='SATISFIABLE'else
        'Control UNKNOWN remains unresolved calibration, not a passed unknown-key recovery gate.')
    report=f'''# Proved opening-head channels at next original parameter D31/rightS10

N887 fits ALL1036ordinary first-included symbols under original83-card
Naugam D31/rightS10/K41, common arbitrary reset root. No first-head gauge,
nonce, unknown read set, plaintext ties/cribs/language or source-key hints.
The front0..40 window and delta41 supply UNIVERSAL no-doubles, an explicit
model premise. Merely observing no doubles would not justify these channels.

N874 gives equal second heads across distinct first outputs/shared second
output. N875 gives at least eight equal third heads, with at most one UNNAMED
exception offset by D or2D, when third output differs from second/all first
outputs. Added clauses encode exactly that necessary disjunction, not a
selected pair break or an imported isomorph plaintext policy. Both inputs
activate the same nine-panel group. All3372038base clauses/variables/states
remain unchanged; append90variables1919clauses to703072/3373957total.

| Full1036 case | Native result | Native resolution |
|---|---|---:|
{table}

{meaning}
{calibration}

New control887000 is prospectively seeded and constructed once: actual nine
first labels at slots0..8,66at73,5at63, remaining key shuffled; input prefix
[panelindex,0,0]then random heads to exact full lengths. It matches the actual
27-cell opening/all83labels/no doubles/lengths, not every actual repeat.
All nine third heads happen to agree in this control. All nine outlier
placements are tested separately in the preserved N875 opening witnesses.
Control construction uses the already exposed actual opening; no blind
forecast, statistical null or p-value. No resampling/seed selection occurred.

Preservation and audit: complete21360tiny root permutations match projected
SAT root sets, including positive all-equal and D-outlier fixtures. All27
abstract third-head tuples agree with the majority/offset predicate, including
2Dpossibility and forbidden multiple outliers. All10physical83/K37 opening
witnesses/27cells satisfy every augmented clause; none is substituted for
actual full data. Every old AND new actual/control/tiny clause is compared
with separately reconstructed clauses. Known and returned full physical and
stationary decks/inputs replay. New source generator/key/words/rows reproduce
independently, exact hashes in manifest/result/audit. Known fullcontrol clause
and1037state certificates pass BEFORE ANY native fitting. Source truths stay
outside read-only CNF-only native mounts.

Foundation: N886byte-identical physical core recovered an83-card key/all1036
inputs. Logical/tiny preservation justifies testing this new parameter; it
does not relabel failedN883..885methods as successful or assume this new
control recovers. Native tiny SAT/UNSAT/SAT smoke passes first. Actual/control
each16Kissat4/Horde/defaults12CPU24GiB600soft660outer concurrent, total24CPU/
48GiB on verified24CPU/~64GiBVM. No restart/seed/settings sweep/warmstarts/
budget extension. All16workers actually search; OOM/outerguard checked absent.
Changing parameter AND source/control structure means no isolated speedup
claim versus historical runs, regardless of timing.

An initial fixture adapter asked for N875's nonexistent inputs field; corrected
to its existing words field BEFORE any native fitting. Initial script and
correction record retained; no cipher/source/model/budget change.

Coverage now {coverage['actual_status_counts']}, remainingUNRUN
{len(coverage['remaining_order'])}; next is {coverage['remaining_order'][0]if coverage['remaining_order']else None}.
UNKNOWN attempts remain separate. Maximum41slice does not cover every smaller
37-input/nonextendable read-set model. All data exposed, full fit/no holdout;
no established key, plaintext, language, mechanism or puzzle solution.
Raw0-based/header-inclusive/half-open. Commands:

uv.exe run --no-project python -B experiments/naugam_opening_s10/run.py
uv.exe run --no-project python -B experiments/naugam_opening_s10/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N886,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    row=['N887','Proved second-head equality and third-head majority channels at next D31S10','UNRESOLVED'if actual['status']=='UNKNOWN'else'OBSERVED',
        'NEW N874/N875 explicitSATchannels: observed distinctfirst/sharedsecond =>equalraw1heads; sharedthirdnotfirst/second =>>=8of9raw2same+unnamed<=1exception common-minus-head D/2D. Original83D31rightS10K41/commonroot/ordinaryraw0/UNIVERSALnodouble/fixedfront/noPTties/gauge/nonce/hints. AllN886basevarsopsclausesstates unchangedPREFIX+90vars1919clauses=703072/3373957.21360tinyroots completeSATsets/27abstracttuples/all10N87583K37openingonlywitnesses inclnine2DoutliersPASS. NEWfrozenseed887000root/words exactactual27opening/all83/no doubles/full1036, allknownclauses1037statesBEFOREnative, noresampling. Sourceopeningmatch notallrepeats/null/holdout.16Kissat4Horde12CPU24GiB600soft660outer concurrent afternative tinySATUNSATSAT: '+detail+'. IndependentALLold-newclauses/known-returnedphysical-stationary/sourceRNG/nativeworkerterminal-hash auditPASS. Initialfixture words-fieldadapter correctedBEFOREnative/scriptretained. N88683exactpassfoundation notfailedmethodgaterescue/speedup. Coverage'+str(coverage['actual_status_counts'])+'; no nativeUNSATascheckedproof/UNKNOWNasexclusion/PTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_opening_s10/RESULTS.md',
        'If actualSAT analyzefrozencompatibility; otherwise nextunrunD29S12 or genuinelystrongerprovedinference with calibration. No S10unchangedretry/arbitrarynamedoutlier/fullisopolicy/nonceinference, sourceprefixmatchasmatchednull or historicalspeedup, or max41asall37coverage.']
    text=io.StringIO(newline='');csv.writer(text,lineterminator='\r\n').writerow(row)
    new=old+text.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    reg=dict(id='N887',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(reg,indent=2)+'\n');print(json.dumps(reg))
if __name__=='__main__':main()
