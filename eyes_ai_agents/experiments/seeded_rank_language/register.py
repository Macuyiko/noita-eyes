import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N110'
entry=['N111','Finite PMdraw initial-deck seed and full homophonic MTF language joint recovery','OBSERVED',
 'FIRST2EnglishspacegateFAILED41/679+24/348and38/679+18/348;selected3734/0,21815/1vstrue23805/0,53561/1.6otherplants+68actual/controlUNRUN/notexcluded/noNoitafit. NEWconditional83drawseed1..65535/reversal/MTF/rank1..82map/header-metadatahypothesisNOTPetricodeEyesfacts(N109actual11cards/dice/clock).4restarts4warm250k+16fullqscansfit;2fits8mletterproposals3780992candidateevals121569/114743validkeys;normalexit0reaped12.315/12.424s/no600or660timeout. Truekeysbettertrain+suffixpostfreeze=>missedknownsolutionsnotobjectiveidentification.65535allPMdecks/bothorients41140tinytraces70863codec cells128delta+smallscans2realpayloadnegatives/8plants8216cells/2FULLcandidatecodetables64phaseCounterLM32vectorargmax8256scalarvectorsamples3damagedartifactauditPASS87239ff5. Notallfullvectors/rejectedmoves/globalopt;full1036retained679bodyprefix348suffix/noactualkey/meaning/solution.',
 'experiments/seeded_rank_language/RESULTS.md','Distinct calibrated joint inference or independently identifying source/known-plaintext evidence; not more macrosteps/seeds/runtime as N111success, native conditional max as joint optimum, or source draw style as actual seed/update fact.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N111 registered; original failures and source assumptions preserved.')
