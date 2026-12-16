import hashlib,io,json,tarfile,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent
URLS=['https://kaino.kotus.fi/sanat/nykysuomi/kotus-sanalista-v1.tar.gz','https://www.grammaticalframework.org/lib/src/finnish/kotus/src/kotus-sanalista_v1.xml']
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    attempts=[];selected=None
    for index,url in enumerate(URLS):
        o={'url':url};attempts.append(o)
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Eyes-readonly-dictionary-check'}),timeout=30) as response:raw=response.read();o.update(status=response.status,final_url=response.url)
            name=f'download{index}.bin';assert not(P/'source'/name).exists();(P/'source'/name).write_bytes(raw);o.update(file=name,bytes=len(raw),sha256=sha(raw))
            if index==0:
                with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
                    members=[m for m in archive.getmembers() if m.isfile() and m.name.endswith('/kotus-sanalista_v1.xml')];assert len(members)==1;xml=archive.extractfile(members[0]).read();member=members[0].name
            else:xml=raw;member=None
            root=ET.fromstring(xml);assert root.findall('.//s');selected={'attempt':index,'member':member,'xml_file':'words.xml','xml_bytes':len(xml),'xml_sha256':sha(xml)};(P/'source/words.xml').write_bytes(xml);break
        except Exception as error:o['error']=type(error).__name__+': '+str(error)
    r={'attempts':attempts,'selected':selected,'fetch_sha256':sha(Path(__file__).read_bytes()),'plan_sha256':sha((P/'PLAN.md').read_bytes())};(P/'source_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
