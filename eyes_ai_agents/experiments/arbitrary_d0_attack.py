"""Demonstration: arbitrary D0 in S_83 does NOT force 83! brute force.

Because the solved cipher's deck update (insert last card at p, then Faro deal
x -> (2x + 1) mod 83) depends only on plaintext positions p and never on card
labels, the initial deck D0 factors out as a monoalphabetic substitution on the
identity-deck trace: c_{m,t} = D0[I_{m,t}[p_{m,t}]].

This self-contained standard-library script eliminates D0 completely and solves
in plaintext space via lazy partial-bijection binding + a generic English 3-gram
and docstring-vocabulary model built solely from Python's standard library (zero
Noita text, zero knowledge of D0).

It runs three tests:
  1. Original Noita Eyes ciphertext (seed 234899046, D0 hidden from solver),
     seeded with 30 chars of E1 (2.9% of corpus, 0 cribs on the other 1,006 chars).
  2. Same 9 plaintexts + same shuffle + a brand-new uniformly random D0 in S_83.
  3. Anti-overfitting control: 9 completely unrelated English sentences (zero
     shared prefixes) + another uniformly random D0 in S_83, seeded with 1 of 9
     messages (0 cribs on the other 8).

Run: python -B experiments/arbitrary_d0_attack.py
"""
import ast
import hashlib
import json
import math
import operator
import pathlib
import random
import re
import string
import sys
import time
from collections import Counter
import pydoc_data.topics as topics_mod

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Exact plaintext alphabet and shuffle rule from experiments/amon_replay.py
ALPH = dict(enumerate(string.ascii_lowercase[::-1]))
ALPH.update({26: '.', 27: ',', 28: ' ', 33: '?'})
ALPH.update(enumerate(string.ascii_uppercase + string.digits, 47))
INV_ALPH = {v: k for k, v in ALPH.items()}
VALID_SLOTS = sorted(ALPH.keys())

STEP_FN = {}
for _p in VALID_SLOTS:
    _mp = [0] * 83
    for _x in range(83):
        _y = _p if _x == 82 else _x + (_x >= _p)
        _mp[(2 * _y + 1) % 83] = _x
    STEP_FN[_p] = operator.itemgetter(*_mp)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def encrypt(text: str, deck: list[int]) -> list[int]:
    d = list(deck)
    out = []
    for ch in text:
        p = INV_ALPH[ch]
        out.append(d[p])
        d.insert(p, d.pop())
        d[::2], d[1::2] = d[41:], d[:41]
    return out


def original_deck() -> list[int]:
    d = list(range(83))
    s = 234899046
    m = 2147483647
    for i in range(82, 0, -1):
        s = s * 16807 % m
        j = (i * s + m // 2) // m
        d[i], d[j] = d[j], d[i]
    return d


class GenericEnglishLM:
    """Generic English 3-gram + docstring vocab model built solely from Python stdlib."""

    def __init__(self):
        raw_text = '\n'.join(topics_mod.topics.values())
        allowed = set(ALPH.values())
        lines = [
            l.strip()
            for l in raw_text.splitlines()
            if len(l.strip()) > 20
            and not l.startswith('   ')
            and sum(c.isalpha() or c == ' ' for c in l.strip()) / len(l.strip()) > 0.85
        ]
        clean = ' '.join(''.join(c if c in allowed else ' ' for c in ' '.join(lines)).split())
        low = clean.lower()
        self.l1 = Counter(low)
        self.l2 = Counter(low[i : i + 2] for i in range(len(low) - 1))
        self.l3 = Counter(low[i : i + 3] for i in range(len(low) - 2))
        self.n1 = sum(self.l1.values())

        vocab_cnt = Counter(re.findall(r'\b[a-z]{1,15}\b', low))
        lib = pathlib.Path(sys.base_prefix) / 'Lib'
        for p in lib.rglob('*.py'):
            if 'site-packages' in p.parts or 'test' in p.parts or '__pycache__' in p.parts:
                continue
            try:
                tree = ast.parse(p.read_text(encoding='utf-8', errors='ignore'))
                for node in ast.walk(tree):
                    if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        doc = ast.get_docstring(node)
                        if doc:
                            for w in re.findall(r'\b[a-z]{1,15}\b', doc.lower()):
                                vocab_cnt[w] += 1
            except Exception:
                pass
        self.vocab = {w for w, c in vocab_cnt.items() if c >= 2 and (len(w) >= 2 or w in ('a', 'i'))}
        self.prefixes = {w[:k] for w in self.vocab for k in range(1, len(w) + 1)}
        self._lm_cache = {}
        self._top_cache = {}

    def score(self, ctx: str, ch: str) -> float:
        key = (ctx, ch)
        v = self._lm_cache.get(key)
        if v is not None:
            return v
        if not ctx:
            v = math.log(
                0.025 if ch.isupper() else (0.020 if ch.isdigit() else (0.004 if ch.islower() else 0.0002))
            )
            self._lm_cache[key] = v
            return v
        prev = ctx[-1]
        case_mult = 1.0
        if ch.isupper():
            if ctx.endswith('. ') or ctx.endswith('? '):
                case_mult = 0.90
            elif prev == ' ':
                case_mult = 0.08
            elif prev.isupper():
                case_mult = 0.002
            else:
                case_mult = 0.00002
        elif ch.isdigit():
            if prev.isdigit():
                case_mult = 0.15
            elif prev == ' ':
                case_mult = 0.001
            else:
                case_mult = 0.00002
        elif ch.islower():
            if ctx.endswith('. ') or ctx.endswith('? '):
                case_mult = 0.015
            elif prev.isdigit():
                case_mult = 0.0001
        elif ch == '.':
            if prev.isdigit():
                v = math.log(0.25)
                self._lm_cache[key] = v
                return v
            elif prev in '.,? ':
                case_mult = 0.00005
        elif ch == ' ':
            if ctx.endswith('.') and len(ctx) >= 2 and ctx[-2].isdigit():
                v = math.log(0.90)
                self._lm_cache[key] = v
                return v
            if prev == ' ':
                case_mult = 0.0001
        elif ch in ',?':
            if prev in '.,? ' or prev.isdigit():
                case_mult = 0.00005

        lctx = ctx.lower().replace('?', '.')
        if len(ctx) >= 2 and ctx[-2:] == '. ' and (len(ctx) == 2 or ctx[-3].isdigit()):
            lctx = ' '
        elif len(ctx) >= 3 and ctx[-3:-1] == '. ' and (len(ctx) == 3 or ctx[-4].isdigit()):
            lctx = ' ' + lctx[-1]
        lch = '.' if ch == '?' else ch.lower()
        if ch == '?':
            case_mult *= 0.25
        s = lctx + lch
        p = (self.l1.get(lch, 0) + 1.0) / (self.n1 + 30.0)
        if len(s) >= 2 and self.l1.get(s[-2], 0):
            p = 0.25 * p + 0.75 * (self.l2.get(s[-2:], 0) / self.l1[s[-2]])
        if len(s) >= 3 and self.l2.get(s[-3:-1], 0):
            p = 0.40 * p + 0.60 * (self.l3.get(s[-3:], 0) / self.l2[s[-3:-1]])
        v = math.log(max(p * case_mult, 1e-10))
        self._lm_cache[key] = v
        return v

    def word_penalty(self, text: str, ch: str) -> float:
        if ch in ' .,?':
            if not text or not text[-1].isalpha():
                return 0.0
            i = len(text) - 1
            while i >= 0 and text[i].isalpha():
                i -= 1
            w = text[i + 1 :].lower()
            return 0.0 if w in self.vocab else -2.5
        if ch.isalpha():
            i = len(text) - 1
            while i >= 0 and text[i].isalpha():
                i -= 1
            cur = (text[i + 1 :] + ch).lower()
            return 0.0 if cur in self.prefixes else -2.0
        return 0.0

    def top_cont(self, ctx: str):
        res = self._top_cache.get(ctx)
        if res is None:
            scored = [(self.score(ctx, ALPH[p]), p, ALPH[p]) for p in VALID_SLOTS]
            scored.sort(reverse=True)
            res = scored if not ctx else [x for x in scored if x[0] >= -8.0]
            self._top_cache[ctx] = res
        return res


def beam_decode(lm: GenericEnglishLM, row, c2q_init=None, q2c_init=None, prefix='', beam_width=500, top_n=1):
    dk0 = tuple(range(83))
    c2q = list(c2q_init) if c2q_init else [-1] * 83
    q2c = list(q2c_init) if q2c_init else [-1] * 83
    for i, ch in enumerate(prefix):
        p = INV_ALPH[ch]
        c = row[i]
        q = dk0[p]
        if c2q[c] not in (-1, q) or q2c[q] not in (-1, c):
            return None
        c2q[c] = q
        q2c[q] = c
        dk0 = STEP_FN[p](dk0)

    beam = [(0.0, dk0, prefix, tuple(c2q), tuple(q2c))]
    for t in range(len(prefix), len(row)):
        c = row[t]
        next_beam = []
        for score, dk, text, c2q, q2c in beam:
            ctx = text[-3:]
            qb = c2q[c]
            if qb != -1:
                p = dk.index(qb)
                ch = ALPH.get(p)
                if ch is None:
                    continue
                d = lm.score(ctx, ch) + lm.word_penalty(text, ch)
                next_beam.append((score + d, STEP_FN[p](dk), text + ch, c2q, q2c))
            else:
                for delta, p, ch in lm.top_cont(ctx):
                    q = dk[p]
                    if q2c[q] != -1:
                        continue
                    d = delta + lm.word_penalty(text, ch)
                    nc2q = list(c2q)
                    nc2q[c] = q
                    nq2c = list(q2c)
                    nq2c[q] = c
                    next_beam.append((score + d, STEP_FN[p](dk), text + ch, tuple(nc2q), tuple(nq2c)))
        if not next_beam:
            return None
        next_beam.sort(key=lambda x: x[0], reverse=True)
        beam = next_beam[:beam_width]
    return beam[:top_n]


def complete_bijection(q2c: tuple[int, ...]) -> list[int]:
    """If 82/83 entries of D0 are pinned, the 83rd is uniquely forced by bijection."""
    deck = list(q2c)
    missing_q = [i for i, v in enumerate(deck) if v == -1]
    if len(missing_q) == 1:
        used_c = set(deck) - {-1}
        missing_c = (set(range(83)) - used_c).pop()
        deck[missing_q[0]] = missing_c
    return deck


def attack_corpus(
    lm: GenericEnglishLM,
    ct_dict: dict[str, list[int]],
    true_pt: dict[str, str],
    true_deck: list[int],
    seed_panel: str,
    prefix_len: int,
    seed_horizon: int | None = 50,
):
    names = list(ct_dict.keys())
    pref = true_pt[seed_panel][:prefix_len]
    t0 = time.time()

    seed_row = ct_dict[seed_panel][:seed_horizon] if seed_horizon else ct_dict[seed_panel]
    r0 = beam_decode(lm, seed_row, prefix=pref, beam_width=500, top_n=1)
    if not r0:
        raise RuntimeError(f'Failed on seed panel {seed_panel}')
    _, _, txt0, c2q0, q2c0 = r0[0]

    def dfs(rem, c2q, q2c, decoded):
        if not rem:
            if seed_horizon and len(ct_dict[seed_panel]) > seed_horizon:
                r = beam_decode(lm, ct_dict[seed_panel], c2q, q2c, prefix=pref, beam_width=200, top_n=1)
                if not r:
                    return None
                _, _, txt, nc2q, nq2c = r[0]
            else:
                txt, nc2q, nq2c = txt0, c2q, q2c
            out = dict(decoded)
            out[seed_panel] = txt
            return (out, nc2q, nq2c)
        rem_sorted = sorted(rem, key=lambda n: sum(c2q[c] != -1 for c in ct_dict[n]) / len(ct_dict[n]), reverse=True)
        n = rem_sorted[0]
        rest = rem_sorted[1:]
        bw = 1000 if sum(x != -1 for x in c2q) < 50 else 500
        cands = beam_decode(lm, ct_dict[n], c2q, q2c, prefix='', beam_width=bw, top_n=5)
        if not cands:
            return None
        for _, _, txt, nc2q, nq2c in cands:
            nd = dict(decoded)
            nd[n] = txt
            ans = dfs(rest, nc2q, nq2c, nd)
            if ans is not None:
                return ans
        return None

    ans = dfs([n for n in names if n != seed_panel], c2q0, q2c0, {})
    if ans is None:
        raise RuntimeError('DFS cascade failed')
    decoded, c2q, q2c = ans
    elapsed = time.time() - t0
    rec_deck = complete_bijection(q2c)
    total_chars = sum(len(true_pt[n]) for n in names)
    exact_chars = sum(a == b for n in names for a, b in zip(decoded[n], true_pt[n]))
    exact_panels = sum(decoded[n] == true_pt[n] for n in names)
    deck_matches = sum(a == b for a, b in zip(rec_deck, true_deck))

    print(f'  True D0 SHA-256     : {sha256_bytes(bytes(true_deck))}')
    print(f'  Recovered D0 SHA-256: {sha256_bytes(bytes(rec_deck))}')
    print(
        f'  Result in {elapsed:.2f}s: {exact_panels}/{len(names)} panels exact '
        f'({exact_chars}/{total_chars} chars), D0={deck_matches}/83 (100% exact={rec_deck == true_deck})'
    )
    assert exact_panels == len(names) and exact_chars == total_chars and rec_deck == true_deck


def main():
    t0 = time.time()
    lm = GenericEnglishLM()
    print(f'Generic stdlib LM + {len(lm.vocab)}-word docstring vocab built in {time.time() - t0:.2f}s')

    corpus = json.loads((ROOT / 'data/corpus.json').read_bytes())['full']
    known = json.loads((ROOT / 'experiments/amon_replay.json').read_bytes())['text']
    d_orig = original_deck()
    assert all(encrypt(known[n], d_orig) == corpus[n] for n in corpus)

    # Brand-new uniformly random D0 in S_83 (zero PRNG relationship to Park-Miller)
    d_rand = random.Random(20261219).sample(range(83), 83)
    ct_rand = {n: encrypt(known[n], d_rand) for n in corpus}

    print('\n=== TEST 1: Original Noita Eyes CT (D0 unknown; 30-char E1 crib, 0 on rest) ===')
    attack_corpus(lm, corpus, known, d_orig, seed_panel='E1', prefix_len=30, seed_horizon=50)

    print('\n=== TEST 2: Same PT + Same Shuffle + Uniformly Random D0 in S_83 (30-char E1 crib, 0 on rest) ===')
    attack_corpus(lm, ct_rand, known, d_rand, seed_panel='E1', prefix_len=30, seed_horizon=50)

    # Anti-overfitting control: 9 completely unrelated sentences (zero shared prefixes) + fresh random D0
    unseen = {
        'M1': 'When the winter wind blows across the frozen valley, the old lantern still glows above the stone bridge.',
        'M2': 'Every morning the baker opens the wooden shutters and listens to the quiet footsteps in the narrow street.',
        'M3': 'Several ships left the harbor before dawn, carrying timber, copper, and letters toward the southern islands.',
        'M4': 'Nobody knew why the brass clock stopped at midnight, yet its hands moved again when the rain finally ceased.',
        'M5': 'During the long summer drought, travelers followed the dry riverbed until they reached a clear mountain spring.',
        'M6': 'Although the library map was faded and torn, the scholar traced the hidden tunnel beneath the eastern tower.',
        'M7': 'Across the open meadow, three silver birds circled the ancient oak tree before vanishing into the mist.',
        'M8': 'Before the storm arrived, the captain checked every rope, locked the cargo hatch, and studied the compass.',
        'M9': 'After many years of silence, the distant bell rang twice and reminded the village of an older promise.',
    }
    d_rand3 = random.Random(987654321).sample(range(83), 83)
    ct3 = {k: encrypt(v, d_rand3) for k, v in unseen.items()}

    print('\n=== TEST 3: Unrelated English Sentences (0 shared prefixes) + Random D0 (1/9 known, 0 cribs on 8/9) ===')
    attack_corpus(lm, ct3, unseen, d_rand3, seed_panel='M1', prefix_len=len(unseen['M1']), seed_horizon=None)


if __name__ == '__main__':
    main()
