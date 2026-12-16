import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and not c['gate'] and c['mechanics']['forbidden_pairs']==299
for file,key in [('result.json','result_sha256'),('check.py','checker_sha256'),('mechanics_check.py','mechanics_checker_sha256')]:assert sha((H/file).read_bytes())==c[key]
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N383' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWexactordered-passBPEcanonicaloutputPAIRLANGUAGE/learnedreachablefreshsymbols/inductivepullback+parentban+selfmergeuzban. FrozenN38227base83vocabgrammarFULL299forbiddenpairsvs56priorparents. '
       'Independentintermediateprojection+literalreencode35exhaustive2base0to2merge+32random3to5mergegrammars18937cases/ALL6889naturalpairs448EXPOSEDN382mapsPASS/notfreshpredictions. '
       'SameN382tokenLM+penalty20/native8x250kswapsT15to.5/fullcanonselection/ONLYmaskandoutputdirchange. Freshprosetokenoffset18000-22000/keys382003-4/noresampling. '
       'RecoveryFAIL2-55of348/BOTHfullnoncanonical/actualcontrolUNRUN. Selectedtrain-3133.193-3174.281vsTRUE-1740.669-1673.351postselection=>optimizationfailure/NOTBPE-vocab-languageexclusion. '
       'IndependentCounter56mergesLMtables/32objective16swapdeltas448NEWretainedmaps-forwardcanon/sourceRNG2072cells/freezes-output-gates-code-helper-inputhashPASS/notalltrajectories-globaloptimum. '
       'Fullsole1036unchanged/9external1027body/train679reserve348/raw0basedheaderinclusivehalfopen/expandedcoordseparate/allpreexposed/noPT-key-language-mechanism-solution/noforbiddenholdswaprerun. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N383','Exact ordered-BPE canonical pair language and full-grammar fresh recovery','UNRESOLVED',scope,'experiments/bpe_pair_language/RESULTS.md','Genuinely different global graph/grammar inference or identifying tokenizer evidence; not extra local swaps/temperatures, exact known-grammar graph as unknown Eyes key, or failed recovery as BPE exclusion'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N383')
