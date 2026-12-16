import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N359' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('N358sourcegroundedonesharedXGAKshuffle/commonreset-phase/stationaryavailableheads/ALLinputpairsautomaticnodouble conjunctionONLY. '
       'UnknownC-P-H/arbitraryMULTIcycleP/noalphabetcap-language-PTidentity: HintersectP(H)empty=>V_tintersectV_t+1empty acrossALLpanels. '
       'PREFIXcounterexampleE1[23]=W2[24]=49;52crosspanelmatchesBOTHh0andh1/same52notindependent/onlyonewitnessneeded. '
       'GeneralizesN155single83cyclelag-scopeNOToldprefixrewrite; panelIVphases-variableupdates-carrierrejection-outside. '
       'Explicit3cardvalidsharedPencoder[0-1],[1-2]hasobservednodoublesbutcrossneighborcollision: actualnodoubleOBSERVATIONdoesNOTimplyuniversalguarantee/notallsharedPexcluded. '
       'Beforetarget50360tinyallpermutations-headsubsets;6fresh37head83cardfullnine-shape knownkeys/types83 and2-4-7-29-41 and3-4x20/all12framingfixturechecksPASS/nooutputconditioning. '
       'IndependentcolumnSETS-allrawspans-values/tinyinverseperms/6216inversepositionphysicaloutputs/input-key-code-plan-sourcehashPASS/globalrenameexactinvarianceNOTnull-pvalue-replication. '
       'No keyfit-optimizer-timeout-LM-sourcehunt-forecast; whole1036solecorpusretained/prefixraw[h:floor2n3)only/noadaptivefullsuffix/allpreexposed/raw0basedheaderinclusivehalfopen. '
       'ConditionalmodelrejectionNOTactualmechanism-S83-updatecount-plaintext-language-key-solution. ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N359','Shared-update XGAK hard no-double cross-panel boundary','OBSERVED',scope,'experiments/shared_update_boundary/RESULTS.md','Independent mechanism or carrier/phase evidence; not observed no-doubles as a universal guarantee, a conditional shared-update obstruction as general XGAK exclusion, or automatically sweeping updates/phases after this result'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N359')
