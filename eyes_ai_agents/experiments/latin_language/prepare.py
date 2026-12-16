"""Pin a small public-domain-marked Latin resource set; no foreign code."""
import hashlib
import json
import urllib.request
from datetime import datetime,timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
COMMIT='76229acaf02efd1964ac32009408a90b6f279758'
FILES={
    'caesar/gall1.txt':'701b6757f3ee9becab3ac0087affa8a242e19ecc',
    'caesar/gall2.txt':'7d625b85b7df89d313a7c9c0657a7b84748f596c',
    'cicero/off1.txt':'ee0775a0b974a64db19656696233e11ddd47dd7a',
    'cicero/off2.txt':'9ad0a018e2641fc9e68db479a359de40fc7c5ec8',
    'ovid/ovid.met1.txt':'a35391a365a5851ef00b524dbd48b64181716cf7',
    'ovid/ovid.met2.txt':'84b39367ea97b838c542d55685e5f4cb0d07a279',
    'README.md':'4a198bc933ade86593ecb5d3a295522ee0e199c3',
    'LICENSE.md':'18d6096d4e676a4cf647c89cc8a516a651a0f92d',
}


def main():
    directory=HERE/'resources'
    directory.mkdir(exist_ok=True)
    receipt_path=directory/'receipt.json'
    receipt=json.loads(receipt_path.read_text()) if receipt_path.exists() else {
        'schema':'eyes-latin-resource-receipt-v1','commit':COMMIT,'sources':{},
        'attribution':'Classical Latin authors; The Latin Library; CLTK mirror',
        'trust_boundary':'Public-domain-marked language resources only, not Noita plaintext/authorship evidence.'}
    assert receipt['commit']==COMMIT
    for name,blob in FILES.items():
        target=directory/name
        if name in receipt['sources']:
            assert hashlib.sha256(target.read_bytes()).hexdigest()==receipt['sources'][name]['sha256']
            continue
        assert not target.exists()
        url='https://raw.githubusercontent.com/cltk/lat_text_latin_library/'+COMMIT+'/'+name
        with urllib.request.urlopen(url,timeout=60) as response:
            raw=response.read()
            record={'url':url,'resolved_url':response.geturl(),'http_status':response.status,
                    'content_type':response.headers.get('Content-Type'),'bytes':len(raw),
                    'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':blob,
                    'retrieved_utc':datetime.now(timezone.utc).isoformat()}
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(raw)
        receipt['sources'][name]=record
        receipt_path.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    for name in list(FILES)[:6]:
        text=(directory/name).read_text(encoding='utf-8-sig')
        print(name,len(text),' '.join(text.split())[:180])
    print('All8fixed sources cached/verified; no replacement or foreign-code execution.')


if __name__=='__main__':
    main()
