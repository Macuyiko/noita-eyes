import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and not c['gate'] and c['retained_maps']==448
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N382' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWsource-trainedORDERED56mergeBPE/English27=>83vocab/continuousfirst70cachedHolmes/noPT-vocabfact/NOTjointunknown-grammarinference. '
       'Staticraw83-tokenbijection/raw0external/token3gramLM+fixed20forbiddenparentpairpenalty/necessaryNOTfullcanon; ALLretainedtrainingmapsexpand-retokenize/freezeONLYcanonical. '
       'Freshnaturalheldoutfinal20TOKENoffset10000-14000/keys382001-2/noresampling-dedup-coveragefilter/80prefixlabelsBOTH.8x250kswapattempts/fit/start0freq+7random/T15to.5/noextras. '
       'Plant339of348+FULLcanonicalPASS; plant0of348+FULLnoncanonicalFAIL=>gateFAILactual-controlUNRUN/BPEfamilyUNKNOWNnotexcluded. Selectedtrain-1661.843vsTRUE-1663.901first/errorsremain; second-3194.914vsTRUE-1631.448searchfailure/postselectiontruth/no_refit. '
       'Independent56merges-Counter83cubeLMtable/32objective16swapdeltas448retainedmaps-and-forwardcanon/sourceRNG2072rawcells/freezes-selection-output-metrics-hashesPASS/notalltrajectories-globaloptimum. '
       'FixedN370controlstructurebound/repeat4counts-bigrams-endpoints/3gramsdiffer/noPvalue. '
       'Fullsole1036unchanged/9external1027body/train679reserve348/raw0basedheaderinclusivehalfopen/expandedcoordseparate/allpreexposed/sameauthorsource/notblind-noNoitaPT-key-language-solution/noforbiddenholdswaprerun. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N382','Natural-language trained BPE substitution recovery with exact forward tokenization','UNRESOLVED',scope,'experiments/natural_bpe/RESULTS.md','Substantively stronger grammar-constrained inference or independently identifying tokenizer evidence; not more swaps-starts-temperature changes, supplied-vocabulary failure as all-BPE exclusion, or actual fitting despite gate failure'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N382')
