import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N356' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('THEOREMonly/fullvisibleCTstate/fixedI-O83bijections/allactivecodesavailableeveryreachedstate/fixedmeanings-aliasesallowed/noalphabetcap. '
       'O(next)=a_jI(prev)+b_j F83 incla0: differentslopesintersectonce=>sameplaintextmeaning/crossslopecollisiongraphconnected=>2ormoremeaningsrequireSHAREDslope. '
       'NumericI=O=idreducesN123/sameunknownqreducesuniformslope/independentI-Ostilldistinct; NO priorheuristicfailure-timeout-orconditionalpremiseupgradedtofamilyexclusion. '
       'All83predecessorvalueswitnessedon670internalprefixpairs/currentraw[2:floor2n/3); coverageNOTuniversalavailability-actualkey-or-PTcollision. '
       'Stateavailabilityrestrictedtoy+10statefullyreversiblehiddenbit-and-flushcounterexampleproveboundary/futurecanrepairHIDDENstate-onlycollision/notEyeskey. '
       '19764tinyinactive-A-Bassignments/6806F83normalizedintersections/8freshknownkeys55112transitions/shared-or-independentI-O/37meaningaliases PASS. '
       'Independentoutputbucketcollisiongraphs-allflags/forwardallrootstates/keys-transitions/sourcepairs-boundaries-hashesPASS/globalrenamecoverageinvarianceNOTnull-replication. '
       'No optimizer-keyfit-language-PTsearch-timeout-forecast; solefull1036unchanged/670namedpairsused/allpreexposed/raw0basedheaderinclusivehalfopen. '
       'ModelreductionNOTactualmechanism-exclusion-decryption-solution. ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N356','Visible-state affine input-code reversibility forces a common slope','OBSERVED',scope,'experiments/affine_reversibility/RESULTS.md','Independent identifying feedback/visibility/availability/key evidence; not input-dependent slope sweeps already reducible here, universal availability inferred from state coverage, or this theorem as a hidden-state/GAK/language exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N356')
