import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['checked_restart_maps']==128 and all(check['gates'].values())
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N364' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('Latentone-register z=currentraw-previouszmod83; sharedF83homophonic, NOTN07N25N123previous-Cfeedback. '
       'h0reset0allraw/h1raw0transmittedlatentprimer; no unknownprimer-order-clock-coefficients-variantsearch. '
       'Usermagician-simplemachineprior motivationNOTrecipefact; EN37FI40digits-space notlanguageevidence. '
       'Eightfreshfullnineplants/fixed21k24kfinal20exposedprose/maps-carrierseeds/all90pctgatesPASS343-345-342-347-338-346-321-347of348. '
       'Plantnodoublesbycarrierchoice/min2aliases/notuniversaldecoderproperty/no coverageconditioning-resample-retry. '
       'All16fits128starts32mnominalmovescomplete/freezeTRAINthen348reserve/ALL72actual-controlstrings8252charsINCOHERENT/manualnotformalexclusion. '
       'Actualsuffixscorebeatsonecontrolall4NOTmeaning-pvalue; nonlinearrawrenamefix0preservesALLrawcopies-isos-countmultiplicities-nodoubles/notallderivednuisances; scalarmultiplicationGAUGEexcludedfromcontrol. '
       'All83latentIDsseenTRAIN/no unseenreservefill; h0train688h1train679/reserve348/statecarries/raw0basedheaderinclusivehalfopen/fullsole1036/allpreviouslyexposed. '
       'Independentalternatingsum27671tinycases/8288fixturecells/sourceseeds-keys-carriers-offsets/pinnedCounterALLdenseLMhashes/ALL128mapscalar-selection-freeze-fulloutputs/controlnongaugePASS/notallproposals-globalopt. '
       'No mechanism-key-PT-language-solution. ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N364','One-register additive latent-code feedback recovery','OBSERVED',scope,'experiments/latent_additive/RESULTS.md','Independent new construction/representation evidence; not arithmetic/reset/alphabet/order retuning, score edge or word fragments as plaintext, or latent feedback conflated with previous-ciphertext tests'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N364')
