import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N101'
entry=['N102','Complete83state totality-coupled fixed factoradic H2coset language inference','OBSERVED',
 'NOCOHERENTPLAINTEXT/all4frozen36bodies4108charsinspected. Newhardtotalityvalidkeysearch/31maxfeasibleN101/notfixedpairpartition. All8FRESH83stateplantsPASS671-678/679train343-348/348suffix/noresourcefamilyblindness/noallclasscoverageconditioning. Actualsuffix-5.128917/-4.126545/-4.399797/-3.618669;controls>=actual14/12/11/2of16/notexceptional/globalpvalue. SAME16globalrawpatterncontrols/4mproposals8restartsfit;76fits608restarts304m/allnormalexit0reaped/no600or660timeout/4.514-7.893processs/sum420.039NOTwholewallCPU. All608winnersliteralTOTAL/scalarCounterLM/8216givenkeysourcecells128multichangedelta+2realpayloadnegatives+3damagedartifactauditPASS8b0d2df1;noallrejectedproposal/initializerindependentproof/globalopt. Full1036/hashretained/679prefix348suffix/retrospective/N99no-leadunchanged/nohistoricalkey/language/solution.',
 'experiments/factoradic_valid_language/RESULTS.md','Independent construction or identifying evidence, or substantively different body consequence with fresh recovery/structure controls; not more seeds/runtime, incidental fragments, toyvalidity, or retrospective fit as plaintext/family exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N102 registered; prior ledger bytes and other manifest pins preserved.')
