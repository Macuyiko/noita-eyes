import hashlib,json,urllib.parse,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;receipt=json.loads((P/'metadata_receipt.json').read_bytes());tree=json.loads((P/'tree.json').read_bytes());commit=receipt['commit'];by_path={x['path']:x for x in tree['tree']}
selection=[('README.md','README_source.md'),('AZdecrypt/Source/AZdecrypt/AZdecrypt.bas','AZdecrypt.bas'),('AZdecrypt/N-grams/Spaces/English/5-grams_english+spaces_jarlve_reddit_v1912.ini','model.ini'),('AZdecrypt/N-grams/Spaces/English/5-grams_english+spaces_jarlve_reddit_v1912.gz','model.gz')]
records=[]
for source,destination in selection:
    item=by_path[source];assert item['type']=='blob' and item['size']<=(350*1024**2 if destination=='model.gz' else 2*1024**2)
    url='https://raw.githubusercontent.com/doranchak/azdecrypt/'+commit+'/'+urllib.parse.quote(source,safe='/');request=urllib.request.Request(url,headers={'User-Agent':'Eyes-local-method-review'})
    with urllib.request.urlopen(request,timeout=30) as response:
        data=response.read(item['size']+1);status=response.status;final=response.url
    assert len(data)==item['size'];blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();assert blob==item['sha'];(P/destination).write_bytes(data)
    record=dict(source_path=source,local_file=destination,url=url,final_url=final,status=status,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),git_blob_sha1=blob);records.append(record);print(json.dumps(record),flush=True)
(P/'download_receipt.json').write_text(json.dumps(dict(commit=commit,files=records),indent=2)+'\n',encoding='utf-8')
