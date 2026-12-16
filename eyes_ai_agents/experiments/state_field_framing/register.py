"""Register N175 mechanics without any language or key-recovery claim."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text())
    assert a['status']=='PASS_STATE_FIELD_FRAMING_MECHANICS'
    for name,h in a['hashes'].items():assert sha(ROOT/name)==h
    assert len(a['controls'])==16 and all(c['status']=='PASS_STATE_FIELD_INVARIANTS' for c in a['controls'])
    text='''# N175: state-field framing mechanically distinct; no plaintext fit

The visible-state hypothesis is internally consistent and distinct in scope
and scoring from N174. This is a conditional mechanics result, not new evidence
that Noita uses this cipher or these field roles. No unknown key, language or
plaintext has been recovered; no language search was performed.

The hypothesized common initial deck C has visible top u at full position1.
Position0 is retained external metadata, and plaintext-selected non-top swaps
start at full position2. Under initial-card slot labels, unknown order is
absorbed into an82-active-entry homophonic map F; F[u] is unused. Actual state
fields are all66, as already recorded in the baseline. This value was not
selected from a language fit. No selected N174 F or proposed letter is reused.

For metadata h different from u, the old N174 IV swap and its next output u
exchange the same two physical slots twice, restoring C. Old conditional
carriers are exactly [h]+new carriers. For h=u this equivalence does not hold:
N174 cannot emit u next, while arbitrary external metadata can equal state.
SEMANTICS.md proves both the reduction and this boundary. The new model leaves
the metadata role unexplained and predicts no doubles only from position1
onward, not the metadata boundary. These are material limits.

All161668 framed finite records for n2..5, arbitrary initial permutations,
all metadata and four non-top selector operations were enumerated. Independent
physical-list inverse and normalized recurrence agree on646672 body cells.
The two-swap equivalence holds for128906 h!=u cases; all32762 h=u cases are
correctly treated as non-equivalent to the old IV framing. Sixteen seed-fixed
83-card physical fixtures check16288 further body cells across actual panel
lengths. These are roundtrip/mechanics checks, not blind recovery calibration.
Two invalid body-top outputs are rejected under different metadata boundaries.

All16 existing N174 controls pass literal checks for this framing: same raw
prefix/suffix histograms, metadata/state fields, derived-carrier prefix/suffix
histograms, raw ANDcarrier N15 pinned contexts, per-panel equality/history and
no doubles. They are reused controls, not new independent replications. No
language ranks, pvalues, fitting/selection budget or fitted key is asserted.

All1036 actual cells remain in sole data/corpus.json. The new body contains1018
candidate plaintext cells,9 metadata and9 state fields. Original full cut is
unchanged: fit-candidate full[2:floor(2*n/3))670 and suffix348. New body b=fullpos-2
is explicitly named; other coordinates are zero-based/header-inclusive/half-open.
State is continuous through the cut. The actual/carrier arrays are retained in
audit.json and physically re-encode exactly. All actual data were previously
exposed; the hypothesis was formed after N174, not an untouched prediction.

A future language experiment would need fresh planted recovery calibration,
frozen source keys/seeds/budgets, equal control search effort and this changed
scoring boundary. N174 is unchanged. Mechanical replay supplies compatibility
only; a coherent complete interpretation and independent support remain needed
for a solution. No HTTP, game execution, external messages or old executable
framework was used.

| Artifact | SHA256 |
|---|---|
'''
    for name in ('PROTOCOL.md','SEMANTICS.md','check.py','audit.json'):
        text+=f'| {name} | {sha(P/name)} |\n'
    for name,h in a['hashes'].items():
        if not name.startswith('experiments/state_field_framing/'):text+=f'| {name} | {h} |\n'
    (P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
    assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N174'
    scope='MECHANICS_ONLY hypothesis fullpos0 externalmetadata/fullpos1 visibleinitialtopu/fullpos2+non-topphysicalswaps; actualstate66 observed not language-selected. ArbitraryC absorbedF82/unusedF[u]; noF/key/languagefit. Forh!=u N174IV+nextu undo:oldcarriers=[h]+new;h=u NOTequivalent. ALL161668tiny646672bodycells/128906equiv32762edge/16known83decks16288bodycells/twoinvalidbodytopnegativesPASS. ALL16REUSEDN174controls literalraw+newcarrierbothsplitcountsANDN15pins/metadata-state-equality-nodoublesPASS/notnewreplicates. Full1036=9metadata9state1018body/newb=fullpos-2/originalcut670prefix348suffixcontinuous/previouslyexposed. Metadatafunctionunexplained/no-doublemetadataboundaryNOTpredicted. No recovery/meaning/historicalkey-cipher-language-exclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N175','Visible initial-top state-field framing equivalence and matched-control mechanics','OBSERVED',scope,'experiments/state_field_framing/RESULTS.md','Fresh prefrozen calibrated language recovery under this exact framing, or identifying construction evidence; not mechanics as authorship, unchanged N174 scores as its test, state66 as a letter, or external metadata as explained.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
    after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):
            assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N175: conditional framing mechanics only; no plaintext fit or solution.')
if __name__=='__main__':main()
