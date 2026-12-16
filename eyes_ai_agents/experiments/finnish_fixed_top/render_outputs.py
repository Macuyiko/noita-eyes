"""Retain complete audited target bodies, with no added spaces or corrections."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'review.json').read_text());assert a['status']=='PASS_FINNISH_FIXED_TOP_IV_AUDIT' and r['audit_sha256']==sha(P/'audit.json');raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];out={}
    for mode,record in r['modes'].items():
        if not record['frozen_body_text']:continue
        target=record['target'];text='Frozen Finnish fixed-top/IV model output; NOT recovered plaintext.\nBody b=fullpos-1; fullpos0 used as IV swap output.\nNormalized decoder key SHA256 '+target['decoder_key_sha256']+'\n\n'
        for name,body in record['frozen_body_text'].items():
            assert len(body)==len(raw[name])-1;text+=f'{name}: IV raw h={raw[name][0]}\n{body}\n\n'
        path=P/('TARGET_OUTPUT_'+mode+'.txt');path.write_text(text,encoding='utf8');out[mode]={'file':path.name,'sha256':sha(path),'body_cells':sum(len(x) for x in record['frozen_body_text'].values())}
    manifest={'outputs':out,'audit_sha256':sha(P/'audit.json'),'review_sha256':sha(P/'review.json'),'renderer_sha256':sha(Path(__file__))};(P/'output_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest))
if __name__=='__main__':main()
