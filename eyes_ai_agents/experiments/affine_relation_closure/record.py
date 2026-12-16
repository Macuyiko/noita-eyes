import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and not c['actual_rejected'] and c['actual_survivors']==105
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(ROOT/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N376' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWjointaffineDEPENDENCYrowspaceclosure/notN310literalworddepthretry. SameUNESTABLISHEDH1H2H3+stutterSsameoperationsANDheads/commonconjugatehistorypremises/AGL4F3on81plus2extras; known68componentinside81conditional. '
       'Domain-onlyonesixseed[3,18,22,26,42,57]/9intersectionH2H3H1inverse. ALL121projectivesum0dependencies/closureALLrowspan-domainintersections-under8partialmaps-inverses/exactfinite. '
       '105SURVIVE=>UNKNOWNembeddingNOTcompatibility-key/cipherexclusion.15trivialpaircollapse+1nontrivialcollinearity18+26+42=0forces54=65/finalranks1to9. '
       '12known83affinefixturesretain15validcoordinatecases/S7negativeREJECT/32tinycompleteoracles. Independentforbidden-coordinateeliminationvscoefficientnullspace/ALL1694cases14sets-finalspaces-ranks-collisions-sourcekeys-seedsPASS. '
       '16wholecorpusglobalrenamestransportIDENTICALinternalarrays/duplicateclosurecallsDEDUPED/not16replications-null-significance. '
       'Fullsole1036unchanged/allpreexposed/raw0basedheaderinclusivehalfopen/noholdout-forecast-LM-fit-PT-language-key-meaning-solution. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N376','Exact six-point affine dependency closure on conditional81plus2 action','UNRESOLVED',scope,'experiments/affine_relation_closure/RESULTS.md','Independent mechanism evidence or substantively different identifying constraint/recovery; not surviving dependencies as affine embedding, extra seed/field/dimension sweeps or literal-word depth after inconclusive closure'])
new=old+buf.getvalue().encode();(ROOT/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=ROOT/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N376')
