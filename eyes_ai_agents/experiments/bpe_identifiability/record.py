import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and c['identifies_natural_plaintext'] is False
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N381' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEGATIVEcriteriondiagnostic/NOTcipher-plaintext-key. Exactspecifiedgreedyweightedpair-BPE/trainwordsseparate/left-rightnonoverlap/freshorderedrules/oneglobalgrammar. '
       'Frozenindependentwords a^i b i1..83/weights3^(83-i)=>83learnedchainmerges85totalvocab83finaltypes/ANY83symbolstreamreplay/algebraF>G+12toyproofs. Contrivedhugeweights-and-unarystringsNOTlanguage/historicalsource. '
       'SelftrainFULLexposedcount+1 onSAMEwords/untilsingle<=3486:actual-control-random92merges94vocab83finaltypes/allreplay; actual-controlIDENTICALcountinputsgrammarDEDUPED/notrecovery-prediction. '
       'All1036solecanonicalrawcells/phasecontrolanduniformrandom381001fullshapesincl7doubles/sameprocedures-budgets/nocorpusconditioning. '
       'IndependentALL345mergesteps-closedformcounts-markedreplacement-wordexpansion-boundaryproof6216raw269066expandedcells-sourceRNG-damagedorder-hashesPASS. '
       'ShowsgrammarcompatibilityNONIDENTIFYING/notBPEexclusion/notcontinuousselftrain-universality/naturalreadability-compactness-vocab-boundaryconstraintsstillneeded/observed83NOTtotal83. '
       'Raw0basedheaderinclusivehalfopen/allpreexposed/noholdout-LM-meaning-solution/noforbiddenholdswaprerun. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N381','Learned ordered BPE grammar replay false-success control and universal code construction','OBSERVED',scope,'experiments/bpe_identifiability/RESULTS.md','A separately specified constrained natural-language BPE inference with relevant recovery and prediction; not arbitrary learned-grammar replay as solution, this countermodel as historical text or total83/continuous-training exclusion'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N381: negative criterion control, not decryption')
