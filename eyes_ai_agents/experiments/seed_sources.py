import re,urllib.request as u,tarfile,concurrent.futures as cf,hashlib,json
from pathlib import Path
src=Path(__file__)
repos=dict(re.findall(r'^\| ([\w.\-]+) \| ([a-f0-9]{7}) \|',Path('docs/RS02_creator_code_other.md').read_text(encoding='utf8'),re.M))
repos['poro']='217562cf79fab3b9263bddef0f11ad5b4b40a8d9'
for name in 'auto_tumblr.py devlogger email_mom.php gummiblog license_add netposti.py'.split():repos[name]='HEAD'
repos['devlogger']='c456a679d596cf35b80f139d9b28ed9b02dccc4b'
rx=re.compile(rb'hash|crc32|checksum|\bcrc\b|\bmd5|sha1|sha256|djb2|fnv1|234899046|e004666|16777619|2166136261|\b5381\b',re.I)
def scan(pair):
 name,ref=pair;hits=[];n=0;h=hashlib.sha256()
 try:
  with u.urlopen('https://codeload.github.com/gummikana/'+name+'/tar.gz/'+ref,timeout=45) as f,tarfile.open(fileobj=f,mode='r|gz') as tree:
   for item in tree:
    path=item.name.split('/',1)[-1]
    if not item.isfile() or not re.search(r'\.(?:[ch]pp|c|h|cc|hpp|inl|lua|as|cs|py|rb|php|js|mm|m|java|swift|sh)$',path,re.I):continue
    if re.search('thirdparty|external|vendor|boost|tinyxml|stb_|box2d|jquery|swiftmailer|lua/src|luasrc|libs/|libraries/',path,re.I):continue
    data=tree.extractfile(item).read();n+=1;h.update(hashlib.sha256(data).digest())
    for i,line in enumerate(data.splitlines(),1):
     if rx.search(line):hits.append([path,i])
  print(name,n,len(hits),flush=True)
  return dict(ref=ref,files=n,sha=h.hexdigest(),hits=hits)
 except Exception as e:print(name,str(e));return dict(error=str(e))
with cf.ThreadPoolExecutor(5) as pool:
 result=dict(zip(repos,pool.map(scan,repos.items())))
src.with_suffix('.json').write_text(json.dumps(result,indent=2))
