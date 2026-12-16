"""Frozen language resources/scoring; never reads the Eye ciphertext itself."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODES = ('en_space', 'en_letters', 'fi_space', 'fi_letters')
URLS = {'en': 'https://www.gutenberg.org/ebooks/1661.txt.utf-8',
        'fi': 'https://www.gutenberg.org/ebooks/10481.txt.utf-8'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def alphabet(mode):
    letters = 'abcdefghijklmnopqrstuvwxyz' + ('äöå' if mode.startswith('fi_') else '')
    return letters + (' ' if mode.endswith('_space') else '')


def normalized(mode):
    language = mode[:2]
    raw = (HERE / 'resources' / (language + '.txt')).read_bytes()
    text = raw.decode('utf-8-sig')
    start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.MULTILINE)
    end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.MULTILINE)
    if start is None or end is None or start.end() >= end.start():
        raise ValueError('missing Gutenberg body boundaries')
    body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
    symbols = alphabet(mode)
    if mode.endswith('_space'):
        body = re.sub(' +', ' ', ''.join(c if c in symbols[:-1] else ' ' for c in body)).strip()
    else:
        body = ''.join(c for c in body if c in symbols)
    lookup = {symbol: i for i, symbol in enumerate(symbols)}
    return body, np.array([lookup[c] for c in body], dtype=np.int64)


def build_model(mode):
    body, values = normalized(mode)
    train = values[:7 * len(values) // 10]
    size = len(alphabet(mode))
    c1 = np.bincount(train, minlength=size).astype(np.float64)
    c2 = np.bincount(train[:-1] * size + train[1:], minlength=size ** 2).reshape(size, size)
    c3 = np.bincount((train[:-2] * size + train[1:-1]) * size + train[2:],
                     minlength=size ** 3).reshape((size,) * 3)
    c4 = np.bincount(((train[:-3] * size + train[1:-2]) * size + train[2:-1]) * size + train[3:],
                     minlength=size ** 4).reshape((size,) * 4)
    p1 = (c1 + 0.5) / (np.sum(c1) + 0.5 * size)
    p2 = (c2 + 20 * p1[None, :]) / (np.sum(c2, axis=-1)[:, None] + 20)
    p3 = (c3 + 20 * p2[None, :, :]) / (np.sum(c3, axis=-1)[:, :, None] + 20)
    p4 = (c4 + 20 * p3[None, :, :, :]) / (np.sum(c4, axis=-1)[:, :, :, None] + 20)
    assert np.allclose(np.sum(p4, axis=-1), 1)
    scores = np.log(p4).ravel()
    return {'mode': mode, 'alphabet': alphabet(mode), 'size': size, 'unigrams': p1,
            'quad_scores': scores, 'values': values,
            'normalized_sha256': hashlib.sha256(body.encode('utf-8')).hexdigest(),
            'model_sha256': hashlib.sha256(scores.astype('<f8').tobytes() + p1.astype('<f8').tobytes()).hexdigest(),
            'train_chars': len(train)}


def windows(segments):
    return np.array([segment[i:i + 4] for segment in segments for i in range(len(segment) - 3)],
                    dtype=np.int64).reshape(-1, 4)


def score_segments(segments, model):
    size = model['size']
    sequence = np.concatenate([np.asarray(s, dtype=np.int64) for s in segments])
    grams = windows(segments)
    codes = ((grams[:, 0] * size + grams[:, 1]) * size + grams[:, 2]) * size + grams[:, 3]
    markov = float(np.sum(model['quad_scores'][codes]))
    counts = np.bincount(sequence, minlength=size)
    present = counts > 0
    kl = float(np.sum(counts[present] * np.log(counts[present] / (len(sequence) * model['unigrams'][present]))))
    return {'total': markov - kl, 'markov': markov, 'monogram_prior': -kl,
            'chars': len(sequence), 'windows': len(grams), 'per_character': (markov - kl) / len(sequence)}


def monogram_table(length, probabilities):
    counts = np.arange(length + 1, dtype=np.float64)
    table = np.zeros((len(probabilities), length + 1), dtype=np.float64)
    table[:, 1:] = -counts[None, 1:] * np.log(counts[None, 1:] / (length * probabilities[:, None]))
    return table
