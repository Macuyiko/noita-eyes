import csv
import hashlib
import io
import json
import os
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()


def main():
    audit=json.loads((HERE/'audit.json').read_bytes())
    assert audit['status']=='PASS'and audit['pairwise_equalities_not_forced_by_opening']==36
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N874,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    writer.writerow(['N875','Sharp third-head majority and opening counterexamples under original37-input Naugam','OBSERVED',
        'MODEL-CONDITIONAL extendsN874/commonroot/ordinaryfirst/staticR/UNIVERSALnodoubles. Nine distinctfirstCT/sharedraw1=66/raw2=5 with5notinitialvalues imply >=8 raw2heads equal, possibleoutlier common-minus-exception D or2D; notall9 forced. Onlyoneinitialswap canpassivelytouch5, commonsecondaction preservesothers. Exact69370smallthreepanelcases9892sharpoutliers allindependentR cycles3/5/7/9/11/allSdelta1/firsttriples/sharedsecondthird/2roots, literal vsposition audit. Positive9controlsharp; negative11controlkeepsreset/univnodoubles/commonsecondhead butthirdcardequalsfirstlabel =>3differentthirdheads, exclusionpremiseessential. TEN explicit83D33rightS8K37CONTIGUOUS0..36 roots matchactual27cellopening: allthird20 OR eachchosenpanel17/others0; EVERY9outlierchoice possible, all36namedpair raw2equalities unforcedbyOPENINGalone despitejoint>=8bound. Params/constructions/keyswords frozen BEFOREALL1036tailchecks; everyrootfailsraw3EVERYpanel, zerofullcompatiblekeys, no keyselection/refit/PT/language/forecast/pvalue/solution. Beyondfirstillegal head unrestrictedtailonlycounterfactual diagnostic. Fullsolecorpus hashes/raw0basedinclusive/noSAT. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_third_head_bound/RESULTS.md',
        'Use derived disjunctive commonhead+atmostoneoutlier with offsets D/2D only inexactmodel, or further identifying deduction; no selecting arbitrary namedpair tobreak, prefixwitnessashistorickey/fullcorpuscompatibility, nonce/generalGAK/PTlanguageclaim, or fullisopolicy fromopening.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N875')


if __name__=='__main__':main()
