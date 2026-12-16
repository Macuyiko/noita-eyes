import collections,hashlib,re,string,unicodedata
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent.parent
def build(lang):
    source=(ROOT/'experiments/homophonic_language/resources'/f'{lang}.txt').read_bytes();text=source.decode('utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    lower=string.ascii_lowercase+('äöå' if lang=='fi' else '');alphabet=lower.upper()+lower+string.digits+' '
    body=unicodedata.normalize('NFC',text[start.end():end.start()])
    body=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in body)).strip()
    lookup={c:i for i,c in enumerate(alphabet)};values=np.array([lookup[c] for c in body],dtype=np.int64);train=values[:7*len(values)//10];s=len(alphabet)
    c1=np.bincount(train,minlength=s).astype(float)
    c2=np.bincount(train[:-1]*s+train[1:],minlength=s*s).reshape(s,s)
    c3=np.bincount((train[:-2]*s+train[1:-1])*s+train[2:],minlength=s**3).reshape((s,)*3)
    c4=np.bincount(((train[:-3]*s+train[1:-2])*s+train[2:-1])*s+train[3:],minlength=s**4).reshape((s,)*4)
    p1=(c1+.5)/(len(train)+.5*s);p2=(c2+20*p1[None,:])/(c2.sum(axis=-1)[:,None]+20)
    p3=(c3+20*p2[None,:,:])/(c3.sum(axis=-1)[:,:,None]+20);p4=(c4+20*p3[None,:,:,:])/(c4.sum(axis=-1)[:,:,:,None]+20)
    quad=np.log(p4).ravel();sha=lambda b:hashlib.sha256(b).hexdigest()
    return dict(alphabet=alphabet,size=s,quad_scores=quad,unigrams=p1,values=values,source_sha256=sha(source),normalized_sha256=sha(body.encode()),model_sha256=sha(quad.astype('<f8').tobytes()+p1.astype('<f8').tobytes()))
