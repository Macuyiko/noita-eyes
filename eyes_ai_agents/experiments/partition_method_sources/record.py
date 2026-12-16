import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['toy_type_cases']==388 and check['exact_fraction_crp_cases']==96
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N368' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('BoundedMETHODreviewafterN367notcreatorhunt/3queries3primarypaperpageopens/twoACLpapersmethodsread/2025bigramrepositoryTIMEOUT-UNREVIEWED/notnegative. '
       'RaviKnight2011typesampling-wordLM-boundarysampler many-to-one butNOTpaired83uniqueinventorysolver; HauerHaywardKondrak2014wordmutations pattern-equiv+lettertranspositions preservebijection/notendpointpartitionlearner. '
       'ConcreteNEXTadaptation homophone-awarewordspan/alltypeoccurrences/onewayequalitynotbiconditional+optionalglobalpairuniquenesscheck/NOTimplementedcalibratedorEyeskey. '
       'Exactfullbodyexpansionrawc->2c,2c+1/1027blocks2054occurrences166types; distinctpairinventoryEXTRAassumption/duplicatepairscanbehomoencryption/no modelestablished. '
       '388tinyfullcodebookoracles220typeconsistent194distinctpair204validfailbijectivepattern/noon=(no,on)validbutrawrepeat0-0cannotnoon. '
       '96FractiondeterministictypeCRPchecks/channelnumeratorassignmentindependent/denominatoronlyaggregatecharcounts=>samecountsregroupingchannelindistinguishable/NOTfullLM-beta-irrelevance. '
       'Independentcodebookenumeration-vsendpointassignment/row-eventCRP-vsglobalproduct/sourceanchors/fullcorpus-expansion-inverse/inputcodeplansnapshothashesPASS/toolrenderedtextNOTrawPDF-authenticatedrevision/no sourceperformance replication. '
       'No actual-controlfit-LM-crib-key-search-forecast-cipherexclusion-solution; fullsole1036retained/9externalIV1027body/raw0basedheaderinclusivehalfopen/expanded2*(rawpos-1)+parity/allpreexposed. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N368','Primary word/type decipherment methods and exact partition-transfer checks','OBSERVED',scope,'experiments/partition_method_sources/RESULTS.md','Separately frozen calibrated homophone-aware word/type inference; not literal bijective solver port, source-reported success or toy compatibility as Eyes recovery, beta as all-grouping remedy, or inaccessible paper as rejection'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N368')
