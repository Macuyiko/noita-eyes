"""Receipt integrity and independent reduction of the recorded decisions."""
import hashlib
import json
import math
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    names = ['result', 'suffix', 'natural', 'phrases', 'profiles', 'stride']
    data = {}
    for name in names:
        j = json.loads((D/f'{name}.json').read_bytes()); data[name] = j
        for path, digest in j['hashes'].items():
            p = ROOT/path.replace('\\','/')
            assert sha(p if p.exists() else D/path) == digest, path
    for name, num in [('result',4),('suffix',4),('natural',2)]:
        assert len(data[name]['cases'])==num
        for case in data[name]['cases']:
            for key, entry in case['runs'].items():
                width=int(key.split('/')[-1]);a=entry['stats']; assert [r[0] for r in a]==list(range(1,len(a)+1))
                for t,legal,admitted,kept,rank,tests in a:
                    assert 0<=admitted<=legal and kept==min(width,admitted) and 0<=rank<=admitted
                    if t<len(a):assert 0<rank<=kept
                assert entry['status']==('lost' if rank==0 or rank>kept else 'survived' if t==160 else 'capped')
    p=data['profiles']; assert len(p['records'])==len(p['scores'])==275
    for r,s in zip(p['records'],p['scores']):
        w=max(range(16),key=lambda i:s[4*i]);assert w==r['winner']; runner=max(s[4*i] for i in range(16) if i!=w)
        assert r['strong']==(s[4*w]>=runner+3 and s[4*w]>=max(s[64::4])+3 and s[4*w+2]>max(s[66::4]))
    assert sum(r['winner']==r['actual'] for r in p['records'][:192])==169 and not p['records'][242]['strong']
    z=data['stride'];assert len(z['controls'])==448 and not z['target_and_controls'];assert sum(z['recovery'])==44
    for r in z['controls']:
        a,b=r['scores']; assert r['winner']==a.index(max(a[:20]))
        ratios=[]
        for x in (a,b):
            m=max(x);ratios.append(math.log(sum(math.exp(t-m) for t in x[:20])/sum(math.exp(t-m) for t in x[20:])/10))
        assert all(abs(x-y)<1e-8 for x,y in zip(ratios,r['ratio'])) and r['family']==(ratios[0]>=3 and ratios[1]>0)
    q=data['phrases']['cases'];assert len(q)==8
    assert all(x['correct'] for case in q[:4:2] for x in case['primary'])
    assert all(x and not x['correct'] for case in q[4::2] for x in case['primary'])
    manifest={f'{n}.json':sha(D/f'{n}.json') for n in names}; manifest['audit.py']=sha(Path(__file__))
    (D/'audit.json').write_text(json.dumps(manifest,indent=2)+'\n');print('Hashes and decision checks pass')


if __name__=='__main__':main()
