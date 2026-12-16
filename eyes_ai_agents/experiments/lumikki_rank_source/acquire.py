import datetime,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;URL='https://www.gutenberg.org/ebooks/45046.txt.utf-8'
request=urllib.request.Request(URL,headers={'User-Agent':'NoitaEyesSourceAudit/1.0 (read-only)'})
with urllib.request.urlopen(request,timeout=45) as response:
    data=response.read(2097153);assert len(data)<=2097152,'SOURCE_CAP_EXCEEDED;noanalysis';receipt={'requested_url':URL,'final_url':response.url,'status':response.status,'headers':dict(response.headers),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'protocol_sha256':hashlib.sha256((P/'PROTOCOL.md').read_bytes()).hexdigest(),'pre_acquisition_amendment_sha256':hashlib.sha256((P/'PRE_ACQUISITION_AMENDMENT.md').read_bytes()).hexdigest()}
(P/'raw_collection.txt').write_bytes(data);(P/'source_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='headers'}));print(data[:1800].decode('utf8'))
