import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()+b'\n').hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());result=json.loads((HERE/'result.json').read_bytes());actual=json.loads((HERE/'actual_consequences.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    keys={str(n):values for n,values in result['source_key_hashes'].items()}
    controls={c['tag']:[digest(k)for k in c.get('keys',[c.get('key')]*len(c['words']))]for c in result['negative_controls']}
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),source_key_sha256=keys,control_key_sha256=controls,
        canonical_key_serialization='compact JSON arrays + LF, no whitespace',coordinates='zero-based/header-inclusive/half-open',
        all_actual_data_exposed=True,actual_cells_loaded=1036,theorem_sha256=sha(HERE/'THEOREM.md'),actual_consequences_sha256=sha(HERE/'actual_consequences.json'))
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    report=f'''# Forced common opening before wraparound

N895 proves a MODEL-CONDITIONAL opening result for the original fixed-window
Naugam emit/swap/right-rotate rule, common root before distinct ordinary first
inputs. Require integer K<=D+S<=n-K, S>0, WITHOUT wrapping D+S. Set

    L = floor((n-D-K)/S).

Whenever ciphertext openings agree after raw0, all their input heads agree
in raw[1:L+1), up to their common prefix's end. No header-label exclusion is
needed. With D>0 no label touched by either initial swap can appear in that
shared interval. Proof: a changed card's upper position cannot be read or
passively captured before wraparound. Untouched cards stay at equal positions
under the common earlier updates. Full proof and boundaries in THEOREM.md.

Both frozen claims pass: original prefix-avoids-headers version and the
separately declared stronger version. Finite complete continuation checks:
{audit['configurations']} parameter/first-head-pair configurations n5/7/9/11,
{audit['canonical_prefix_cases']} canonical prefixes through EVERY full safe
horizon, including{audit['repeated_label_cases']} repeated-label cases.
Header labels were never filtered out of candidate generation. Entire
reverse-labelled-root traces match identity-root canonical traces. Independent
stationary card-location audit repeats all{audit['physical_prefix_replays']}
physical prefixes and separately enumerates parameter domains. Label-renaming
equivariance covers arbitrary root label permutations mathematically; this
is not brute enumeration of every83-card root.

Controls: an existing N87583-card D33/S8/K37 outlier at raw2 refutes extending
its L1 horizon by one. A different-root n7D2S1K3 control refutes dropping the
common-root premise while keeping distinct first outputs and a nonheader
shared second output. Both fully stationary-replayed with exact state hashes.

Initial producer code mistakenly used T=L+1 as maximum included raw position.
The n5D1S1K2 shared[4,3,1] trace failed only at raw3=T, expressly outside
the frozen[1:T) claim. Corrected maximum to floor((n-D-K)/S)=T-1 in producer
and extraction. Plan/model/claims/budget unchanged; initial script, exact
failure and correction retained. Independent auditor uses a while-before-
wrap bound and replays that boundary counterexample separately.

At next unrun front37/delta37 setting D35/S2/K37, L5: the A3 and B6 matching
five-cell openings each require identical five-input words within their
groups. This is stronger than the previous B6 bound of two surviving panels.
It does not identify named letters or establish the mechanism. Actual full
corpus extraction yields{len(actual['pair_cell_equalities'])} overlapping pair/cell
equalities (equivalently{actual['star_cell_equalities']} spanning-star cell ties)
and{len(actual['partner_exclusions'])} conditional first-swap partner exclusions.
They come from shared prefixes, not arbitrary later isomorph/PT assumptions.
No header-return contradiction was found. These are logical consequences of
one model, not independent statistical replications or a full key count.

Full actual1036 loaded from sole data/corpus.json; no actual key fit or native
SAT run in this experiment. All data exposed/no holdout/p-value/language/
historical-key/PT/solution. N894nativeUNSAT remains an exact-scope prior result,
not proof of this theorem or all37-card-window models. Producer{result['seconds']:.6f}s,
independent audit{audit['seconds']:.6f}s, each frozen45s guard, no hidden depth cap,
sampling/seed search/budget increase. Exact corpus/root/control hashes and
coordinate convention in input_hashes.json. No statistical null fitted.

Commands: uv.exe run --no-project python -B
experiments/naugam_opening_horizon/run.py, then check.py and report.py.
Next possible action: independently validated redundant horizon channels on
the unchanged physical encoder at D35/S2, gated by full planted recovery.
No such new native test is claimed here.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N894,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N895','Common opening input-word equality before first possible wraparound','OBSERVED',
        'MODEL-CONDITIONAL commonroot/distinctordinaryfirst/frontR0..K-1/emit-swapD-rightS/integerK<=D+S<=n-K S>0 NOdeltaWrap. L=floor((n-D-K)/S): sharedCTopening =>ALLheads equal raw1:L+1. Headerexclusionunneeded; D>0initialswap-touchedlabels cannotappear. Proofchangedcarduppercopyneverread/passivelycapturedbeforewrap; label-renaming equivariance. Complete560param-firstpairconfigs n5/7/9/11,4475canonicalprefixes111repeats/8950physicalidentity-reverse traces; independentstationarydomain+fulldepthhashauditPASS/no83!claim.2premise-boundarycontrols inclN875outlierraw2beyondL1. InitialproducerincludedT boundary; fixed maxT-1 toALREADYfrozeninterval/no modelclaimbudgetchange; n5counterretained. NextD35S2K37 actual126paircells=37starcells/45partnerexclusions conditionalonly/noheadercontradiction; sixB6whole5inputsequal strongerthan2survivors. Full1036loaded/hash; noactualkeyfit/native/holdout/pvalue/language/historicalPTkey/solution. AuditSHA256='+sha(HERE/'audit.json')+'; TheoremSHA256='+sha(HERE/'THEOREM.md'),
        'experiments/naugam_opening_horizon/RESULTS.md',
        'Encode redundant horizon head-equality/root-partner cuts with complete tinyphysicalkeysets, planted83 recovery and fullactualprotocol at firstunrunD35S2. No modular-offset overextension, boundaryT inclusion, arbitrarymiddleisomorph/fullPTpolicy, finitecountsas83keyenumeration or symbolictiesasdecipheredletters.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N895',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
