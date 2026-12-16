"""Frozen cross-author Latin language resource model, not a target crib."""
import hashlib
import unicodedata
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
TRAIN=('caesar/gall1.txt','caesar/gall2.txt','cicero/off1.txt','cicero/off2.txt')
CALIBRATION=('ovid/ovid.met1.txt','ovid/ovid.met2.txt')
MODES=('la_space','la_letters')


def normalized(path,mode):
    text=unicodedata.normalize('NFC',Path(path).read_text(encoding='utf-8-sig')).lower()
    if mode=='la_space':
        text=' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in text).split())
    else:
        assert mode=='la_letters'
        text=''.join(c for c in text if 'a'<=c<='z')
    alphabet='abcdefghijklmnopqrstuvwxyz'+(' ' if mode=='la_space' else '')
    lookup={c:i for i,c in enumerate(alphabet)}
    return text,np.array([lookup[c] for c in text],dtype=np.int64)


def build_model(mode):
    alphabet='abcdefghijklmnopqrstuvwxyz'+(' ' if mode=='la_space' else '')
    size=len(alphabet)
    sources={name:normalized(HERE/'resources'/name,mode) for name in TRAIN+CALIBRATION}
    counts=[None]+[np.zeros(size**width,dtype=float) for width in range(1,5)]
    for name in TRAIN:
        values=sources[name][1]
        for width in range(1,5):
            codes=values[:len(values)-width+1].copy()
            for shift in range(1,width):
                codes=codes*size+values[shift:len(values)-width+1+shift]
            counts[width]+=np.bincount(codes,minlength=size**width)
    p1=(counts[1]+.5)/(counts[1].sum()+.5*size)
    previous=p1
    for width in range(2,5):
        values=counts[width].reshape((size,)*width)
        previous=(values+20*previous[None,...])/(values.sum(axis=-1)[...,None]+20)
    quad=np.log(previous).ravel()
    return {'mode':mode,'alphabet':alphabet,'size':size,'unigrams':p1,'quad_scores':quad,
        'calibration_values':[sources[name][1] for name in CALIBRATION],
        'source_normalized_hashes':{name:hashlib.sha256(text.encode()).hexdigest() for name,(text,_) in sources.items()},
        'source_character_counts':{name:len(text) for name,(text,_) in sources.items()},
        'train_chars':int(counts[1].sum()),
        'model_sha256':hashlib.sha256(quad.astype('<f8').tobytes()+p1.astype('<f8').tobytes()).hexdigest()}
