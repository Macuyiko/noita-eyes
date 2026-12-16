import hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
url='https://dspace.ut.ee/bitstreams/c2e6dc31-5d2a-4245-949c-e26aa2a514be/download'
try:
    request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(request,timeout=30) as response:
        data=response.read();receipt=dict(url=url,final_url=response.url,status=response.status,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),content_type=response.headers.get('Content-Type'))
    assert data.startswith(b'%PDF-');(P/'paper.pdf').write_bytes(data)
except Exception as error:receipt=dict(url=url,status='UNOBSERVED_HTTP_SUCCESS',error_type=type(error).__name__,error=str(error))
(P/'fetch_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
