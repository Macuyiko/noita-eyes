"""0-crib (pure ciphertext-only) attack on arbitrary random D0 in S_83.

Uses Numba-accelerated word-trie beam search with:
  - Exact telescoping A* lookahead from `wordfreq` (general English top-50k words)
  - Function-word bigram syntax table (top-200 English function words, counted
    from Python stdlib prose `pydoc_data.topics` + `Lib/*.py` docstrings) to
    eliminate ungrammatical function-word chains like "The the the" / "The to of".
  - Zero Noita text, zero cribs, zero knowledge of D0.

Run:
  uv run --offline --no-project --with numba --with wordfreq python -B experiments/zero_crib_d0_attack.py
"""
import argparse
import ast
import hashlib
import json
import math
import pathlib
import random
import re
import string
import sys
import time
from collections import Counter
import numpy as np
from numba import njit, prange
import pydoc_data.topics as topics_mod
import wordfreq

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Exact plaintext alphabet and shuffle rule from experiments/amon_replay.py
ALPH = dict(enumerate(string.ascii_lowercase[::-1]))
ALPH.update({26: '.', 27: ',', 28: ' ', 33: '?'})
ALPH.update(enumerate(string.ascii_uppercase + string.digits, 47))
INV_ALPH = {v: k for k, v in ALPH.items()}

PERM_TABLE = np.zeros((83, 83), dtype=np.uint8)
for _p in range(83):
    for _x in range(83):
        _y = _p if _x == 82 else _x + (_x >= _p)
        PERM_TABLE[_p, (2 * _y + 1) % 83] = _x

LOWER_SLOT = np.array([INV_ALPH[chr(ord('a') + i)] for i in range(26)], dtype=np.int32)
UPPER_SLOT = np.array([INV_ALPH[chr(ord('A') + i)] for i in range(26)], dtype=np.int32)
DIGIT_SLOT = np.array([INV_ALPH[chr(ord('0') + i)] for i in range(10)], dtype=np.int32)
SPACE_SLOT = np.int32(INV_ALPH[' '])
COMMA_SLOT = np.int32(INV_ALPH[','])
PERIOD_SLOT = np.int32(INV_ALPH['.'])
QUEST_SLOT = np.int32(INV_ALPH['?'])

SLOT_TYPE = np.zeros(83, dtype=np.int8)
SLOT_VAL = np.zeros(83, dtype=np.int8)
for _i in range(26):
    SLOT_TYPE[LOWER_SLOT[_i]] = 1
    SLOT_VAL[LOWER_SLOT[_i]] = _i
    SLOT_TYPE[UPPER_SLOT[_i]] = 2
    SLOT_VAL[UPPER_SLOT[_i]] = _i
for _i in range(10):
    SLOT_TYPE[DIGIT_SLOT[_i]] = 3
    SLOT_VAL[DIGIT_SLOT[_i]] = _i
SLOT_TYPE[SPACE_SLOT] = 4
SLOT_TYPE[COMMA_SLOT] = 5
SLOT_TYPE[PERIOD_SLOT] = 6
SLOT_TYPE[QUEST_SLOT] = 7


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


def build_syntax_matrix(top_k: int = 250):
    """Build function-word bigram adjustment matrix from Python stdlib prose."""
    func_words = []
    for w in wordfreq.top_n_list('en', top_k + 80):
        if w.isascii() and w.isalpha() and w.islower() and (len(w) >= 2 or w in ('a', 'i')):
            func_words.append(w)
            if len(func_words) == top_k:
                break
    fw_idx = {w: i + 1 for i, w in enumerate(func_words)}  # 0 = content word / sentence start

    # Extract prose word pairs from pydoc_data.topics + Lib/*.py docstrings
    texts = list(topics_mod.topics.values())
    lib = pathlib.Path(sys.base_prefix) / 'Lib'
    for p in lib.glob('*.py'):
        try:
            tree = ast.parse(p.read_text(encoding='utf-8', errors='ignore'))
            for node in ast.walk(tree):
                if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    doc = ast.get_docstring(node)
                    if doc:
                        texts.append(doc)
        except Exception:
            pass

    uni = Counter()
    bi = Counter()
    for txt in texts:
        # Split on sentence boundaries so cross-sentence pairs don't pollute syntax
        for sent in re.split(r'[.!?\n]+', txt):
            ws = re.findall(r'[a-z]+', sent.lower())
            for i, w in enumerate(ws):
                uni[w] += 1
                if i > 0:
                    bi[(ws[i - 1], w)] += 1

    total_w = sum(uni.values())
    # bigram_adj[prev_fw, cur_fw]: PMI-like log(P(w2|w1)/P(w2)), clamped to [-7.0, +2.5]
    # Index 0 = content word (neutral adjustment 0.0, except prev == cur penalty handled separately)
    adj = np.zeros((top_k + 1, top_k + 1), dtype=np.float32)
    for w1, i1 in fw_idx.items():
        c1 = uni[w1]
        if c1 < 5:
            continue
        for w2, i2 in fw_idx.items():
            if i1 == i2:
                adj[i1, i2] = -8.0  # forbid "the the", "to to", "of of", etc.
                continue
            c2 = uni[w2]
            if c2 < 5:
                continue
            c12 = bi[(w1, w2)]
            p2 = c2 / total_w
            p2_given_1 = (c12 + 0.05) / (c1 + 0.05 / max(p2, 1e-6))
            ratio = p2_given_1 / max(p2, 1e-6)
            val = math.log(max(ratio, 1e-4))
            if c12 == 0:
                val = min(val, -5.5)  # strongly penalize never-observed function-word pairs (e.g. "the of", "to and")
            adj[i1, i2] = max(-7.0, min(0.2, val))
    return fw_idx, adj


def build_word_trie(top_n: int = 50000):
    fw_idx, bigram_adj = build_syntax_matrix(250)
    words = wordfreq.top_n_list('en', top_n)
    children = [[-1] * 26]
    word_logp = [-1e9]
    word_fw = [0]

    n_words = 0
    for w in words:
        if not w.isascii() or not w.isalpha() or not w.islower():
            continue
        if len(w) == 1 and w != 'a':
            continue
        freq = wordfreq.word_frequency(w, 'en')
        if freq <= 0.0:
            continue
        lp = 0.65 * math.log(freq)
        u = 0
        for ch in w:
            ci = ord(ch) - 97
            v = children[u][ci]
            if v == -1:
                v = len(children)
                children[u][ci] = v
                children.append([-1] * 26)
                word_logp.append(-1e9)
                word_fw.append(0)
            u = v
        if lp > word_logp[u]:
            word_logp[u] = lp
            word_fw[u] = fw_idx.get(w, 0)
        n_words += 1

    N = len(children)
    trie_child = np.array(children, dtype=np.int32)
    word_logp_arr = np.array(word_logp, dtype=np.float32)
    word_fw_arr = np.array(word_fw, dtype=np.int16)

    max_logp = word_logp_arr.copy()
    for u in range(N - 1, -1, -1):
        best = max_logp[u]
        row = trie_child[u]
        for ci in range(26):
            v = row[ci]
            if v != -1 and max_logp[v] > best:
                best = max_logp[v]
        max_logp[u] = best

    edge_start = np.zeros(N + 1, dtype=np.int32)
    ec = []
    en = []
    for u in range(N):
        row = trie_child[u]
        for ci in range(26):
            v = row[ci]
            if v != -1:
                ec.append(ci)
                en.append(v)
        edge_start[u + 1] = len(ec)
    edge_char = np.array(ec, dtype=np.int8)
    edge_next = np.array(en, dtype=np.int32)

    return (
        trie_child,
        word_logp_arr,
        max_logp,
        word_fw_arr,
        bigram_adj,
        edge_start,
        edge_char,
        edge_next,
        n_words,
    )


@njit(parallel=True, cache=True)
def count_children(
    beam_n,
    c,
    t,
    allow_digits,
    allow_mid_upper,
    decks,
    c2q,
    q2c,
    nodes,
    modes,
    trie_child,
    word_logp,
    edge_start,
    edge_char,
    LOWER_SLOT,
    UPPER_SLOT,
    DIGIT_SLOT,
    SLOT_TYPE,
    SLOT_VAL,
):
    counts = np.zeros(beam_n, dtype=np.int32)
    for i in prange(beam_n):
        qb = c2q[i, c]
        mode = modes[i]
        node = nodes[i]
        if qb != -1:
            p = -1
            for k in range(83):
                if decks[i, k] == qb:
                    p = k
                    break
            st = SLOT_TYPE[p]
            if st == 0:
                continue
            ok = False
            if mode == 0:
                if st == 2 and trie_child[0, SLOT_VAL[p]] != -1:
                    ok = True
                elif allow_digits and t == 0 and st == 3:
                    ok = True
            elif mode == 1:
                if st == 1 and trie_child[node, SLOT_VAL[p]] != -1:
                    ok = True
                elif st >= 4 and word_logp[node] > -1e8:
                    ok = True
            elif mode == 2:
                if (st == 1 or (allow_mid_upper and st == 2)) and trie_child[0, SLOT_VAL[p]] != -1:
                    ok = True
            elif mode == 3:
                if st == 6:
                    ok = True
            elif mode == 4 or mode == 5:
                if st == 4:
                    ok = True
            if ok:
                counts[i] = 1
        else:
            cnt = 0
            if mode == 0:
                s0 = edge_start[0]
                s1 = edge_start[1]
                for e in range(s0, s1):
                    p = UPPER_SLOT[edge_char[e]]
                    if q2c[i, decks[i, p]] == -1:
                        cnt += 1
                if allow_digits and t == 0:
                    for d in range(10):
                        p = DIGIT_SLOT[d]
                        if q2c[i, decks[i, p]] == -1:
                            cnt += 1
            elif mode == 1:
                s0 = edge_start[node]
                s1 = edge_start[node + 1]
                for e in range(s0, s1):
                    p = LOWER_SLOT[edge_char[e]]
                    if q2c[i, decks[i, p]] == -1:
                        cnt += 1
                if word_logp[node] > -1e8:
                    if q2c[i, decks[i, 28]] == -1:
                        cnt += 1
                    if q2c[i, decks[i, 27]] == -1:
                        cnt += 1
                    if q2c[i, decks[i, 26]] == -1:
                        cnt += 1
                    if q2c[i, decks[i, 33]] == -1:
                        cnt += 1
            elif mode == 2:
                s0 = edge_start[0]
                s1 = edge_start[1]
                for e in range(s0, s1):
                    ci = edge_char[e]
                    if q2c[i, decks[i, LOWER_SLOT[ci]]] == -1:
                        cnt += 1
                    if allow_mid_upper and q2c[i, decks[i, UPPER_SLOT[ci]]] == -1:
                        cnt += 1
            elif mode == 3:
                if q2c[i, decks[i, 26]] == -1:
                    cnt += 1
            elif mode == 4 or mode == 5:
                if q2c[i, decks[i, 28]] == -1:
                    cnt += 1
            counts[i] = cnt
    return counts


@njit(parallel=True, cache=True)
def fill_children(
    beam_n,
    c,
    t,
    allow_digits,
    allow_mid_upper,
    offsets,
    decks,
    c2q,
    q2c,
    nodes,
    modes,
    prev_fws,
    scores,
    trie_child,
    word_logp,
    max_logp,
    word_fw,
    bigram_adj,
    edge_start,
    edge_char,
    edge_next,
    LOWER_SLOT,
    UPPER_SLOT,
    DIGIT_SLOT,
    SLOT_TYPE,
    SLOT_VAL,
    cand_parent,
    cand_slot,
    cand_node,
    cand_mode,
    cand_pfw,
    cand_score,
):
    root_max = max_logp[0]
    for i in prange(beam_n):
        pos = offsets[i]
        qb = c2q[i, c]
        mode = modes[i]
        node = nodes[i]
        pfw = prev_fws[i]
        base_sc = scores[i]
        if qb != -1:
            p = -1
            for k in range(83):
                if decks[i, k] == qb:
                    p = k
                    break
            st = SLOT_TYPE[p]
            if st == 0:
                continue
            if mode == 0:
                if st == 2:
                    v = trie_child[0, SLOT_VAL[p]]
                    if v != -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = p
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + (max_logp[v] - root_max)
                elif allow_digits and t == 0 and st == 3:
                    cand_parent[pos] = i
                    cand_slot[pos] = p
                    cand_node[pos] = 0
                    cand_mode[pos] = 3
                    cand_pfw[pos] = 0
                    cand_score[pos] = base_sc - 1.5
            elif mode == 1:
                if st == 1:
                    v = trie_child[node, SLOT_VAL[p]]
                    if v != -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = p
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = pfw
                        cand_score[pos] = base_sc + (max_logp[v] - max_logp[node])
                elif st >= 4 and word_logp[node] > -1e8:
                    cfw = word_fw[node]
                    syn = bigram_adj[pfw, cfw] if (pfw > 0 and cfw > 0) else 0.0
                    end_adj = (word_logp[node] - max_logp[node]) + root_max + 1.6 + syn
                    cand_parent[pos] = i
                    cand_slot[pos] = p
                    cand_node[pos] = 0
                    if st == 4:
                        cand_mode[pos] = 2
                        cand_pfw[pos] = cfw
                        cand_score[pos] = base_sc + end_adj - 0.15
                    elif st == 5:
                        cand_mode[pos] = 4
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 2.8
                    elif st == 6:
                        cand_mode[pos] = 5
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 3.2
                    else:
                        cand_mode[pos] = 5
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 4.2
            elif mode == 2:
                if st == 1 or (allow_mid_upper and st == 2):
                    v = trie_child[0, SLOT_VAL[p]]
                    if v != -1:
                        pen = 0.0 if st == 1 else -3.8
                        cand_parent[pos] = i
                        cand_slot[pos] = p
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = pfw
                        cand_score[pos] = base_sc + (max_logp[v] - root_max) + pen
            elif mode == 3:
                if st == 6:
                    cand_parent[pos] = i
                    cand_slot[pos] = p
                    cand_node[pos] = 0
                    cand_mode[pos] = 5
                    cand_pfw[pos] = 0
                    cand_score[pos] = base_sc - 0.2
            elif mode == 4 or mode == 5:
                if st == 4:
                    cand_parent[pos] = i
                    cand_slot[pos] = p
                    cand_node[pos] = 0
                    cand_mode[pos] = 2 if mode == 4 else 0
                    cand_pfw[pos] = 0
                    cand_score[pos] = base_sc - 0.05
        else:
            if mode == 0:
                s0 = edge_start[0]
                s1 = edge_start[1]
                for e in range(s0, s1):
                    p = UPPER_SLOT[edge_char[e]]
                    if q2c[i, decks[i, p]] == -1:
                        v = edge_next[e]
                        cand_parent[pos] = i
                        cand_slot[pos] = p
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + (max_logp[v] - root_max)
                        pos += 1
                if allow_digits and t == 0:
                    for d in range(10):
                        p = DIGIT_SLOT[d]
                        if q2c[i, decks[i, p]] == -1:
                            cand_parent[pos] = i
                            cand_slot[pos] = p
                            cand_node[pos] = 0
                            cand_mode[pos] = 3
                            cand_pfw[pos] = 0
                            cand_score[pos] = base_sc - 1.5
                            pos += 1
            elif mode == 1:
                s0 = edge_start[node]
                s1 = edge_start[node + 1]
                cur_max = max_logp[node]
                for e in range(s0, s1):
                    p = LOWER_SLOT[edge_char[e]]
                    if q2c[i, decks[i, p]] == -1:
                        v = edge_next[e]
                        cand_parent[pos] = i
                        cand_slot[pos] = p
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = pfw
                        cand_score[pos] = base_sc + (max_logp[v] - cur_max)
                        pos += 1
                if word_logp[node] > -1e8:
                    cfw = word_fw[node]
                    syn = bigram_adj[pfw, cfw] if (pfw > 0 and cfw > 0) else 0.0
                    end_adj = (word_logp[node] - cur_max) + root_max + 1.6 + syn
                    if q2c[i, decks[i, 28]] == -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = 28
                        cand_node[pos] = 0
                        cand_mode[pos] = 2
                        cand_pfw[pos] = cfw
                        cand_score[pos] = base_sc + end_adj - 0.15
                        pos += 1
                    if q2c[i, decks[i, 27]] == -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = 27
                        cand_node[pos] = 0
                        cand_mode[pos] = 4
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 2.8
                        pos += 1
                    if q2c[i, decks[i, 26]] == -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = 26
                        cand_node[pos] = 0
                        cand_mode[pos] = 5
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 3.2
                        pos += 1
                    if q2c[i, decks[i, 33]] == -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = 33
                        cand_node[pos] = 0
                        cand_mode[pos] = 5
                        cand_pfw[pos] = 0
                        cand_score[pos] = base_sc + end_adj - 4.2
                        pos += 1
            elif mode == 2:
                s0 = edge_start[0]
                s1 = edge_start[1]
                for e in range(s0, s1):
                    ci = edge_char[e]
                    v = edge_next[e]
                    dl = max_logp[v] - root_max
                    p1 = LOWER_SLOT[ci]
                    if q2c[i, decks[i, p1]] == -1:
                        cand_parent[pos] = i
                        cand_slot[pos] = p1
                        cand_node[pos] = v
                        cand_mode[pos] = 1
                        cand_pfw[pos] = pfw
                        cand_score[pos] = base_sc + dl
                        pos += 1
                    if allow_mid_upper:
                        p2 = UPPER_SLOT[ci]
                        if q2c[i, decks[i, p2]] == -1:
                            cand_parent[pos] = i
                            cand_slot[pos] = p2
                            cand_node[pos] = v
                            cand_mode[pos] = 1
                            cand_pfw[pos] = pfw
                            cand_score[pos] = base_sc + dl - 3.8
                            pos += 1
            elif mode == 3:
                if q2c[i, decks[i, 26]] == -1:
                    cand_parent[pos] = i
                    cand_slot[pos] = 26
                    cand_node[pos] = 0
                    cand_mode[pos] = 5
                    cand_pfw[pos] = 0
                    cand_score[pos] = base_sc - 0.2
                    pos += 1
            elif mode == 4 or mode == 5:
                if q2c[i, decks[i, 28]] == -1:
                    cand_parent[pos] = i
                    cand_slot[pos] = 28
                    cand_node[pos] = 0
                    cand_mode[pos] = 2 if mode == 4 else 0
                    cand_pfw[pos] = 0
                    cand_score[pos] = base_sc - 0.05
                    pos += 1


@njit(parallel=True, cache=True)
def materialize(
    sel_idx,
    c,
    cand_parent,
    cand_slot,
    cand_node,
    cand_mode,
    cand_pfw,
    cand_score,
    old_decks,
    old_c2q,
    old_q2c,
    PERM_TABLE,
    new_decks,
    new_c2q,
    new_q2c,
    new_nodes,
    new_modes,
    new_pfws,
    new_scores,
    hist_parent,
    hist_slot,
):
    m = len(sel_idx)
    for j in prange(m):
        idx = sel_idx[j]
        par = cand_parent[idx]
        p = cand_slot[idx]
        new_nodes[j] = cand_node[idx]
        new_modes[j] = cand_mode[idx]
        new_pfws[j] = cand_pfw[idx]
        new_scores[j] = cand_score[idx]
        hist_parent[j] = par
        hist_slot[j] = p

        for k in range(83):
            new_c2q[j, k] = old_c2q[par, k]
            new_q2c[j, k] = old_q2c[par, k]
        q = old_decks[par, p]
        new_c2q[j, c] = q
        new_q2c[j, q] = c

        for k in range(83):
            new_decks[j, k] = old_decks[par, PERM_TABLE[p, k]]


def solve_panel_numba(
    row,
    trie_data,
    beam_width=100000,
    c2q_init=None,
    q2c_init=None,
    allow_digits=False,
    allow_mid_upper=True,
    top_n=3,
):
    trie_child, word_logp, max_logp, word_fw, bigram_adj, edge_start, edge_char, edge_next, _ = trie_data
    L = len(row)

    decks = np.arange(83, dtype=np.uint8).reshape(1, 83)
    c2q = np.full((1, 83), -1, dtype=np.int8) if c2q_init is None else c2q_init.reshape(1, 83).copy()
    q2c = np.full((1, 83), -1, dtype=np.int8) if q2c_init is None else q2c_init.reshape(1, 83).copy()
    nodes = np.zeros(1, dtype=np.int32)
    modes = np.zeros(1, dtype=np.int8)
    prev_fws = np.zeros(1, dtype=np.int16)
    scores = np.zeros(1, dtype=np.float32)

    hist_parents = []
    hist_slots = []

    for t in range(L):
        c = np.int32(row[t])
        beam_n = len(scores)
        counts = count_children(
            beam_n,
            c,
            t,
            allow_digits,
            allow_mid_upper,
            decks,
            c2q,
            q2c,
            nodes,
            modes,
            trie_child,
            word_logp,
            edge_start,
            edge_char,
            LOWER_SLOT,
            UPPER_SLOT,
            DIGIT_SLOT,
            SLOT_TYPE,
            SLOT_VAL,
        )
        total = int(counts.sum())
        if total == 0:
            return []
        offsets = np.empty(beam_n, dtype=np.int32)
        offsets[0] = 0
        if beam_n > 1:
            np.cumsum(counts[:-1], out=offsets[1:])

        cand_parent = np.empty(total, dtype=np.int32)
        cand_slot = np.empty(total, dtype=np.uint8)
        cand_node = np.empty(total, dtype=np.int32)
        cand_mode = np.empty(total, dtype=np.int8)
        cand_pfw = np.empty(total, dtype=np.int16)
        cand_score = np.empty(total, dtype=np.float32)

        fill_children(
            beam_n,
            c,
            t,
            allow_digits,
            allow_mid_upper,
            offsets,
            decks,
            c2q,
            q2c,
            nodes,
            modes,
            prev_fws,
            scores,
            trie_child,
            word_logp,
            max_logp,
            word_fw,
            bigram_adj,
            edge_start,
            edge_char,
            edge_next,
            LOWER_SLOT,
            UPPER_SLOT,
            DIGIT_SLOT,
            SLOT_TYPE,
            SLOT_VAL,
            cand_parent,
            cand_slot,
            cand_node,
            cand_mode,
            cand_pfw,
            cand_score,
        )

        if total > beam_width:
            sel = np.argpartition(-cand_score, beam_width)[:beam_width].astype(np.int32)
        else:
            sel = np.arange(total, dtype=np.int32)

        m = len(sel)
        new_decks = np.empty((m, 83), dtype=np.uint8)
        new_c2q = np.empty((m, 83), dtype=np.int8)
        new_q2c = np.empty((m, 83), dtype=np.int8)
        new_nodes = np.empty(m, dtype=np.int32)
        new_modes = np.empty(m, dtype=np.int8)
        new_pfws = np.empty(m, dtype=np.int16)
        new_scores = np.empty(m, dtype=np.float32)
        hp = np.empty(m, dtype=np.int32)
        hs = np.empty(m, dtype=np.uint8)

        materialize(
            sel,
            c,
            cand_parent,
            cand_slot,
            cand_node,
            cand_mode,
            cand_pfw,
            cand_score,
            decks,
            c2q,
            q2c,
            PERM_TABLE,
            new_decks,
            new_c2q,
            new_q2c,
            new_nodes,
            new_modes,
            new_pfws,
            new_scores,
            hp,
            hs,
        )

        decks, c2q, q2c, nodes, modes, prev_fws, scores = (
            new_decks,
            new_c2q,
            new_q2c,
            new_nodes,
            new_modes,
            new_pfws,
            new_scores,
        )
        hist_parents.append(hp)
        hist_slots.append(hs)

    final_scores = scores.copy()
    for i in range(len(final_scores)):
        if modes[i] == 5 or modes[i] == 0:
            final_scores[i] += 2.0
        elif modes[i] == 1 and word_logp[nodes[i]] < -1e8:
            final_scores[i] -= 10.0

    order = np.argsort(-final_scores)[:top_n]
    results = []
    for idx in order:
        chars = []
        cur = int(idx)
        for t in range(L - 1, -1, -1):
            chars.append(ALPH[int(hist_slots[t][cur])])
            cur = int(hist_parents[t][cur])
        chars.reverse()
        results.append((float(final_scores[idx]), ''.join(chars), c2q[idx].copy(), q2c[idx].copy()))
    return results


def complete_bijection(q2c: np.ndarray) -> list[int]:
    deck = [int(x) for x in q2c]
    missing_q = [i for i, v in enumerate(deck) if v == -1]
    if len(missing_q) == 1:
        used_c = set(deck) - {-1}
        deck[missing_q[0]] = (set(range(83)) - used_c).pop()
    return deck


def _cap_per_group(csc, cg, cap):
    order = np.lexsort((-csc, cg))
    cg_s = cg[order]
    is_new = np.empty(len(cg_s), dtype=np.bool_)
    is_new[0] = True
    is_new[1:] = cg_s[1:] != cg_s[:-1]
    gs = np.nonzero(is_new)[0]
    wr = np.arange(len(cg_s)) - np.repeat(gs, np.diff(np.append(gs, len(cg_s))))
    return order[wr < cap].astype(np.int32)


def solve_panel_0crib_diverse(
    row,
    trie_data,
    G=250,
    batch_size=10,
    bw_pre=150000,
    cap1=2000,
    sub_k=250,
    cap2=250,
    bw_tail=100000,
    allow_digits=False,
    allow_mid_upper=False,
    verify_fn=None,
):
    """2-level repeat-checkpoint diverse beam search (strictly 0 cribs)."""
    trie_child, word_logp, max_logp, word_fw, bigram_adj, edge_start, edge_char, edge_next, _ = trie_data
    L = len(row)
    seen = set()
    reps = [i for i, c in enumerate(row) if (c in seen) or seen.add(c)]
    if len(reps) < 6:
        return solve_panel_numba(row, trie_data, beam_width=bw_pre, allow_digits=allow_digits, allow_mid_upper=allow_mid_upper, top_n=3)
    t1 = reps[1]
    t2 = reps[2]
    t_end_cap = reps[5]

    # Phase A: t = 0 .. t1
    decks = np.arange(83, dtype=np.uint8).reshape(1, 83)
    c2q = np.full((1, 83), -1, dtype=np.int8)
    q2c = np.full((1, 83), -1, dtype=np.int8)
    nodes = np.zeros(1, dtype=np.int32)
    modes = np.zeros(1, dtype=np.int8)
    prev_fws = np.zeros(1, dtype=np.int16)
    scores = np.zeros(1, dtype=np.float32)
    pre_hp, pre_hs = [], []

    for t in range(t1 + 1):
        c = np.int32(row[t])
        bn = len(scores)
        counts = count_children(
            bn, c, t, allow_digits, allow_mid_upper, decks, c2q, q2c, nodes, modes,
            trie_child, word_logp, edge_start, edge_char, LOWER_SLOT, UPPER_SLOT, DIGIT_SLOT, SLOT_TYPE, SLOT_VAL,
        )
        tot = int(counts.sum())
        if tot == 0:
            return []
        offs = np.empty(bn, dtype=np.int32); offs[0] = 0
        if bn > 1:
            np.cumsum(counts[:-1], out=offs[1:])
        cp = np.empty(tot, dtype=np.int32); cs = np.empty(tot, dtype=np.uint8)
        cn = np.empty(tot, dtype=np.int32); cm = np.empty(tot, dtype=np.int8)
        cpf = np.empty(tot, dtype=np.int16); csc = np.empty(tot, dtype=np.float32)
        fill_children(
            bn, c, t, allow_digits, allow_mid_upper, offs, decks, c2q, q2c, nodes, modes, prev_fws, scores,
            trie_child, word_logp, max_logp, word_fw, bigram_adj, edge_start, edge_char, edge_next,
            LOWER_SLOT, UPPER_SLOT, DIGIT_SLOT, SLOT_TYPE, SLOT_VAL, cp, cs, cn, cm, cpf, csc,
        )
        bw = G if t == t1 else bw_pre
        sel = np.argpartition(-csc, bw)[:bw].astype(np.int32) if tot > bw else np.arange(tot, dtype=np.int32)
        if t == t1:
            sel = sel[np.argsort(-csc[sel])]
        m = len(sel)
        nd = np.empty((m, 83), dtype=np.uint8); nc2 = np.empty((m, 83), dtype=np.int8); nq2 = np.empty((m, 83), dtype=np.int8)
        nn = np.empty(m, dtype=np.int32); nm = np.empty(m, dtype=np.int8); npf = np.empty(m, dtype=np.int16); nsc = np.empty(m, dtype=np.float32)
        hp = np.empty(m, dtype=np.int32); hs = np.empty(m, dtype=np.uint8)
        materialize(sel, c, cp, cs, cn, cm, cpf, csc, decks, c2q, q2c, PERM_TABLE, nd, nc2, nq2, nn, nm, npf, nsc, hp, hs)
        decks, c2q, q2c, nodes, modes, prev_fws, scores = nd, nc2, nq2, nn, nm, npf, nsc
        pre_hp.append(hp); pre_hs.append(hs)

    # Phase B: expand top G roots at t1 in batches with 2nd-level diversity split at t2
    n_roots = len(scores)
    for b0 in range(0, n_roots, batch_size):
        b1 = min(n_roots, b0 + batch_size)
        bd = decks[b0:b1].copy(); bc2 = c2q[b0:b1].copy(); bq2 = q2c[b0:b1].copy()
        bn_arr = nodes[b0:b1].copy(); bm = modes[b0:b1].copy(); bpf = prev_fws[b0:b1].copy(); bsc = scores[b0:b1].copy()
        bg = np.arange(b1 - b0, dtype=np.int32)
        post_hp, post_hs = [], []
        dead = False
        for t in range(t1 + 1, L):
            c = np.int32(row[t])
            bn = len(bsc)
            counts = count_children(
                bn, c, t, allow_digits, allow_mid_upper, bd, bc2, bq2, bn_arr, bm,
                trie_child, word_logp, edge_start, edge_char, LOWER_SLOT, UPPER_SLOT, DIGIT_SLOT, SLOT_TYPE, SLOT_VAL,
            )
            tot = int(counts.sum())
            if tot == 0:
                dead = True
                break
            offs = np.empty(bn, dtype=np.int32); offs[0] = 0
            if bn > 1:
                np.cumsum(counts[:-1], out=offs[1:])
            cp = np.empty(tot, dtype=np.int32); cs = np.empty(tot, dtype=np.uint8)
            cn = np.empty(tot, dtype=np.int32); cm = np.empty(tot, dtype=np.int8)
            cpf = np.empty(tot, dtype=np.int16); csc = np.empty(tot, dtype=np.float32)
            fill_children(
                bn, c, t, allow_digits, allow_mid_upper, offs, bd, bc2, bq2, bn_arr, bm, bpf, bsc,
                trie_child, word_logp, max_logp, word_fw, bigram_adj, edge_start, edge_char, edge_next,
                LOWER_SLOT, UPPER_SLOT, DIGIT_SLOT, SLOT_TYPE, SLOT_VAL, cp, cs, cn, cm, cpf, csc,
            )
            if t < t2:
                cg = bg[cp]
                sel = _cap_per_group(csc, cg, cap1)
                ng = cg[sel]
            elif t == t2:
                cg = bg[cp]
                sel = _cap_per_group(csc, cg, sub_k)
                ng = np.arange(len(sel), dtype=np.int32)
            elif t < t_end_cap:
                cg = bg[cp]
                sel = _cap_per_group(csc, cg, cap2)
                ng = cg[sel]
            else:
                sel = np.argpartition(-csc, bw_tail)[:bw_tail].astype(np.int32) if tot > bw_tail else np.arange(tot, dtype=np.int32)
                ng = bg[cp[sel]]

            m = len(sel)
            nd = np.empty((m, 83), dtype=np.uint8); nc2 = np.empty((m, 83), dtype=np.int8); nq2 = np.empty((m, 83), dtype=np.int8)
            nn = np.empty(m, dtype=np.int32); nm = np.empty(m, dtype=np.int8); npf = np.empty(m, dtype=np.int16); nsc = np.empty(m, dtype=np.float32)
            hp = np.empty(m, dtype=np.int32); hs = np.empty(m, dtype=np.uint8)
            materialize(sel, c, cp, cs, cn, cm, cpf, csc, bd, bc2, bq2, PERM_TABLE, nd, nc2, nq2, nn, nm, npf, nsc, hp, hs)
            bd, bc2, bq2, bn_arr, bm, bpf, bsc, bg = nd, nc2, nq2, nn, nm, npf, nsc, ng
            post_hp.append(hp); post_hs.append(hs)
        if not dead:
            fsc = bsc.copy()
            for i in range(len(fsc)):
                if bm[i] == 5 or bm[i] == 0:
                    fsc[i] += 2.0
                elif bm[i] == 1 and word_logp[bn_arr[i]] < -1e8:
                    fsc[i] -= 10.0
            for idx in np.argsort(-fsc)[:3]:
                chars = []
                cur = int(idx)
                for k in range(len(post_hp) - 1, -1, -1):
                    chars.append(ALPH[int(post_hs[k][cur])])
                    cur = int(post_hp[k][cur])
                cur += b0
                for t in range(t1, -1, -1):
                    chars.append(ALPH[int(pre_hs[t][cur])])
                    cur = int(pre_hp[t][cur])
                chars.reverse()
                cand = (float(fsc[idx]), ''.join(chars), bc2[idx].copy(), bq2[idx].copy())
                if verify_fn is None or verify_fn(cand):
                    return [cand]
    return []


def zero_crib_attack(ct_dict, true_pt, true_deck, trie_pass1, trie_full, beam_width=150000, allow_digits=False):
    names = list(ct_dict.keys())

    def early_repeats(row):
        sub = row[:45]
        return len(sub) - len(set(sub))

    panel_order = sorted(names, key=lambda n: early_repeats(ct_dict[n]), reverse=True)
    t0 = time.time()

    seed_name = None
    seed_txt = None
    c2q = None
    q2c = None
    for n in panel_order:
        ts = time.time()
        others = [m for m in names if m != n]

        def verify_cand(cand):
            _, _, c2, q2 = cand
            best_other = max(others, key=lambda m: sum(c2[c] != -1 for c in ct_dict[m]) / len(ct_dict[m]))
            probe = solve_panel_numba(
                ct_dict[best_other], trie_full, beam_width=2000, c2q_init=c2, q2c_init=q2,
                allow_digits=allow_digits, allow_mid_upper=True, top_n=1,
            )
            return bool(probe)

        cands = solve_panel_0crib_diverse(
            ct_dict[n], trie_pass1, G=250, batch_size=10, bw_pre=beam_width,
            allow_digits=allow_digits, allow_mid_upper=False, verify_fn=verify_cand,
        )
        dt = time.time() - ts
        if not cands:
            print(f'  [0-crib] {n}: 0 verified survivors ({dt:.2f}s)')
            continue
        sc, txt, c2, q2 = cands[0]
        pinned = int((c2 != -1).sum())
        print(f'  [0-crib] {n} ({dt:.2f}s, early_rep={early_repeats(ct_dict[n])}): score={sc:.1f} pinned={pinned}/83 | {txt}')
        seed_name, seed_txt, c2q, q2c = n, txt, c2, q2
        print(f'  --> Verified 0-crib lock on {n}!')
        break

    if seed_name is None:
        raise RuntimeError('0-crib attack failed to lock onto any panel')

    decoded = {seed_name: seed_txt}
    rem = [n for n in names if n != seed_name]
    while rem:
        rem.sort(key=lambda n: sum(c2q[c] != -1 for c in ct_dict[n]) / len(ct_dict[n]), reverse=True)
        n = rem.pop(0)
        cands = solve_panel_numba(
            ct_dict[n],
            trie_full,
            beam_width=2000,
            c2q_init=c2q,
            q2c_init=q2c,
            allow_digits=allow_digits,
            allow_mid_upper=True,
            top_n=1,
        )
        if not cands:
            raise RuntimeError(f'Cascade failed on {n}')
        _, txt, c2q, q2c = cands[0]
        decoded[n] = txt
        print(f'  [cascade] {n}: exact={txt == true_pt[n]} pinned={int((c2q != -1).sum())}/83 | {txt}')

    elapsed = time.time() - t0
    rec_deck = complete_bijection(q2c)
    total_chars = sum(len(true_pt[n]) for n in names)
    exact_chars = sum(a == b for n in names for a, b in zip(decoded[n], true_pt[n]))
    exact_panels = sum(decoded[n] == true_pt[n] for n in names)
    deck_matches = sum(a == b for a, b in zip(rec_deck, true_deck))

    print(f'  True D0 SHA-256     : {sha256_bytes(bytes(true_deck))}')
    print(f'  Recovered D0 SHA-256: {sha256_bytes(bytes(rec_deck))}')
    print(
        f'  ==> 0-CRIB RESULT in {elapsed:.2f}s: {exact_panels}/{len(names)} panels exact '
        f'({exact_chars}/{total_chars} chars), D0={deck_matches}/83 (100% exact={rec_deck == true_deck})'
    )
    assert exact_panels == len(names) and exact_chars == total_chars and rec_deck == true_deck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--beam', type=int, default=150000, help='0-crib beam width for first panel')
    ap.add_argument('--noita', action='store_true', help='Also test 0-crib on Noita Eyes with random D0')
    args = ap.parse_args()

    t0 = time.time()
    trie_full = build_word_trie(50000)
    print(f'Built wordfreq top-50k trie + 250-word syntax table ({trie_full[8]} words, {len(trie_full[0])} nodes) in {time.time() - t0:.2f}s')

    t_jit = time.time()
    _ = solve_panel_numba([0, 1, 2], trie_full, beam_width=10, allow_digits=True, allow_mid_upper=False, top_n=1)
    print(f'Numba JIT ready in {time.time() - t_jit:.2f}s')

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
    d_rand = random.Random(987654321).sample(range(83), 83)
    ct_unseen = {k: encrypt(v, d_rand) for k, v in unseen.items()}

    print(f'\n=== 0-CRIB TEST: 9 Unrelated English Sentences (0 shared prefixes) + Random D0 (beam={args.beam}) ===')
    zero_crib_attack(ct_unseen, unseen, d_rand, trie_full, trie_full, beam_width=args.beam, allow_digits=False)

    if args.noita:
        known = json.loads((ROOT / 'experiments/amon_replay.json').read_bytes())['text']
        d_rand2 = random.Random(20261219).sample(range(83), 83)
        ct_noita_rand = {k: encrypt(v, d_rand2) for k, v in known.items()}
        print(f'\n=== 0-CRIB TEST: Noita Eyes PT + Random D0 (beam={args.beam}) ===')
        zero_crib_attack(ct_noita_rand, known, d_rand2, trie_full, trie_full, beam_width=args.beam, allow_digits=True)


if __name__ == '__main__':
    main()
