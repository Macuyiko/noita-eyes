"""Clean 0-crib (ciphertext-only) attack on arbitrary random D0 in S_83.

Because the cipher's deck update (insert last card at p, then Faro deal
x -> (2x + 1) mod 83) depends only on plaintext positions p and never on card
labels, D0 factors out as a monoalphabetic substitution on the identity-deck
trace: c_{m,t} = D0[I_{m,t}[p_{m,t}]].

This script eliminates D0 via lazy partial-bijection binding and searches in
plaintext space using a Numba-parallel 2-level diverse word-trie beam backed by
`wordfreq` (top-50k general English words with exact telescoping A* lookahead)
and a 250-word function-word bigram syntax table from Python stdlib prose.

Run:
  uv run --offline --no-project --with numba --with wordfreq python -B experiments/zero_crib_d0_clean.py
"""
import argparse
import ast
import hashlib
import math
import pathlib
import random
import re
import string
import sys
import time
from collections import Counter
from typing import NamedTuple

import numpy as np
from numba import njit, prange
import pydoc_data.topics as topics_mod
import wordfreq

# ---------------------------------------------------------------------------
# Cipher definition (exact alphabet & right-action update from amon_replay.py)
# ---------------------------------------------------------------------------
ALPH = dict(enumerate(string.ascii_lowercase[::-1]))
ALPH.update({26: '.', 27: ',', 28: ' ', 33: '?'})
ALPH.update(enumerate(string.ascii_uppercase + string.digits, 47))
INV_ALPH = {v: k for k, v in ALPH.items()}


class SlotTables(NamedTuple):
    perm: np.ndarray        # uint8[83, 83]: perm[p, new_idx] = old_idx
    lower_slot: np.ndarray  # int32[26]: slot for 'a'..'z'
    upper_slot: np.ndarray  # int32[26]: slot for 'A'..'Z'
    digit_slot: np.ndarray  # int32[10]: slot for '0'..'9'
    slot_type: np.ndarray   # int8[83]: 0=bad, 1=lo, 2=up, 3=dig, 4=' ', 5=',', 6='.', 7='?'
    slot_val: np.ndarray    # int8[83]: 0..25 for letters, 0..9 for digits


class WordTrie(NamedTuple):
    child: np.ndarray       # int32[N, 26]
    word_logp: np.ndarray   # float32[N]
    max_logp: np.ndarray    # float32[N]
    word_fw: np.ndarray     # int16[N]
    bigram_adj: np.ndarray  # float32[K+1, K+1]
    edge_start: np.ndarray  # int32[N+1]
    edge_char: np.ndarray   # int8[E]
    edge_next: np.ndarray   # int32[E]


class BeamState(NamedTuple):
    decks: np.ndarray       # uint8[B, 83]
    c2q: np.ndarray         # int8[B, 83]
    q2c: np.ndarray         # int8[B, 83]
    nodes: np.ndarray       # int32[B]
    modes: np.ndarray       # int8[B]
    pfws: np.ndarray        # int16[B]
    scores: np.ndarray      # float32[B]


class Candidates(NamedTuple):
    parent: np.ndarray      # int32[T]
    slot: np.ndarray        # uint8[T]
    node: np.ndarray        # int32[T]
    mode: np.ndarray        # int8[T]
    pfw: np.ndarray         # int16[T]
    score: np.ndarray       # float32[T]


def build_slot_tables() -> SlotTables:
    perm = np.zeros((83, 83), dtype=np.uint8)
    for p in range(83):
        for x in range(83):
            y = p if x == 82 else x + (x >= p)
            perm[p, (2 * y + 1) % 83] = x

    lower_slot = np.array([INV_ALPH[chr(97 + i)] for i in range(26)], dtype=np.int32)
    upper_slot = np.array([INV_ALPH[chr(65 + i)] for i in range(26)], dtype=np.int32)
    digit_slot = np.array([INV_ALPH[chr(48 + i)] for i in range(10)], dtype=np.int32)

    slot_type = np.zeros(83, dtype=np.int8)
    slot_val = np.zeros(83, dtype=np.int8)
    for i in range(26):
        slot_type[lower_slot[i]], slot_val[lower_slot[i]] = 1, i
        slot_type[upper_slot[i]], slot_val[upper_slot[i]] = 2, i
    for i in range(10):
        slot_type[digit_slot[i]], slot_val[digit_slot[i]] = 3, i
    for ch, st in ((' ', 4), (',', 5), ('.', 6), ('?', 7)):
        slot_type[INV_ALPH[ch]] = st
    return SlotTables(perm, lower_slot, upper_slot, digit_slot, slot_type, slot_val)


def encrypt(text: str, deck: list[int]) -> list[int]:
    d = list(deck)
    out = []
    for ch in text:
        p = INV_ALPH[ch]
        out.append(d[p])
        d.insert(p, d.pop())
        d[::2], d[1::2] = d[41:], d[:41]
    return out


# ---------------------------------------------------------------------------
# General English word trie + function-word bigram syntax table
# ---------------------------------------------------------------------------
def build_syntax_matrix(top_k: int = 250) -> tuple[dict[str, int], np.ndarray]:
    func_words = [
        w for w in wordfreq.top_n_list('en', top_k + 80)
        if w.isascii() and w.isalpha() and w.islower() and (len(w) >= 2 or w in ('a', 'i'))
    ][:top_k]
    fw_idx = {w: i + 1 for i, w in enumerate(func_words)}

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

    uni, bi = Counter(), Counter()
    for txt in texts:
        for sent in re.split(r'[.!?\n]+', txt):
            ws = re.findall(r'[a-z]+', sent.lower())
            uni.update(ws)
            bi.update(zip(ws, ws[1:]))

    total_w = sum(uni.values())
    adj = np.zeros((top_k + 1, top_k + 1), dtype=np.float32)
    for w1, i1 in fw_idx.items():
        if uni[w1] < 5:
            continue
        for w2, i2 in fw_idx.items():
            if i1 == i2:
                adj[i1, i2] = -8.0
                continue
            if uni[w2] < 5:
                continue
            c12 = bi[(w1, w2)]
            p2 = uni[w2] / total_w
            p2_given_1 = (c12 + 0.05) / (uni[w1] + 0.05 / max(p2, 1e-6))
            val = math.log(max(p2_given_1 / max(p2, 1e-6), 1e-4))
            if c12 == 0:
                val = min(val, -5.5)
            adj[i1, i2] = max(-7.0, min(0.2, val))
    return fw_idx, adj


def build_word_trie(top_n: int = 50000) -> tuple[WordTrie, int]:
    fw_idx, bigram_adj = build_syntax_matrix(250)
    children = [[-1] * 26]
    word_logp = [-1e9]
    word_fw = [0]
    n_words = 0

    for w in wordfreq.top_n_list('en', top_n):
        if not (w.isascii() and w.isalpha() and w.islower()):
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
    child_arr = np.array(children, dtype=np.int32)
    wlogp_arr = np.array(word_logp, dtype=np.float32)
    wfw_arr = np.array(word_fw, dtype=np.int16)

    max_logp = wlogp_arr.copy()
    for u in range(N - 1, -1, -1):
        best = max_logp[u]
        for ci in range(26):
            v = child_arr[u, ci]
            if v != -1 and max_logp[v] > best:
                best = max_logp[v]
        max_logp[u] = best

    edge_start = np.zeros(N + 1, dtype=np.int32)
    ec, en = [], []
    for u in range(N):
        for ci in range(26):
            v = child_arr[u, ci]
            if v != -1:
                ec.append(ci)
                en.append(v)
        edge_start[u + 1] = len(ec)

    trie = WordTrie(
        child_arr,
        wlogp_arr,
        max_logp,
        wfw_arr,
        bigram_adj,
        edge_start,
        np.array(ec, dtype=np.int8),
        np.array(en, dtype=np.int32),
    )
    return trie, n_words


# ---------------------------------------------------------------------------
# Numba parallel beam kernels (compact via NamedTuple + shared FSM helper)
# ---------------------------------------------------------------------------
@njit(inline='always')
def eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots):
    """Single source of truth for the 7-mode word/number/punctuation FSM."""
    st = slots.slot_type[p]
    if st == 0:
        return False, np.int32(0), np.int8(0), np.int16(0), np.float32(0.0)
    root_max = trie.max_logp[0]

    if mode == 0:  # Sentence start
        if st == 2:
            v = trie.child[0, slots.slot_val[p]]
            if v != -1:
                return True, v, np.int8(1), np.int16(0), trie.max_logp[v] - root_max
        elif allow_lead_digits and t == 0 and st == 3:
            return True, np.int32(0), np.int8(3), np.int16(0), np.float32(-0.2)
    elif mode == 1:  # Inside a word
        if st == 1:
            v = trie.child[node, slots.slot_val[p]]
            if v != -1:
                return True, v, np.int8(1), pfw, trie.max_logp[v] - trie.max_logp[node]
        elif st >= 4 and trie.word_logp[node] > -1e8:
            cfw = trie.word_fw[node]
            syn = trie.bigram_adj[pfw, cfw] if (pfw > 0 and cfw > 0) else np.float32(0.0)
            end_adj = (trie.word_logp[node] - trie.max_logp[node]) + root_max + np.float32(1.6) + syn
            if st == 4:
                return True, np.int32(0), np.int8(2), cfw, end_adj - np.float32(0.15)
            if st == 5:
                return True, np.int32(0), np.int8(4), np.int16(0), end_adj - np.float32(2.8)
            if st == 6:
                return True, np.int32(0), np.int8(5), np.int16(0), end_adj - np.float32(3.2)
            return True, np.int32(0), np.int8(5), np.int16(0), end_adj - np.float32(4.2)
    elif mode == 2:  # Start of word or number (after space)
        if st == 1 or (allow_mid_upper and st == 2):
            v = trie.child[0, slots.slot_val[p]]
            if v != -1:
                pen = np.float32(0.0) if st == 1 else np.float32(-3.8)
                return True, v, np.int8(1), pfw, (trie.max_logp[v] - root_max) + pen
        elif allow_mid_digits and st == 3:
            return True, np.int32(0), np.int8(6), np.int16(0), np.float32(-4.2)
    elif mode == 3:  # After leading digit at t=0
        if st == 6:
            return True, np.int32(0), np.int8(5), np.int16(0), np.float32(-0.1)
    elif mode == 4 or mode == 5:  # After ',' or '.'/'?'
        if st == 4:
            nm = np.int8(2) if mode == 4 else np.int8(0)
            return True, np.int32(0), nm, np.int16(0), np.float32(-0.05)
    elif mode == 6:  # Inside a mid-sentence number
        if st == 3:
            return True, np.int32(0), np.int8(6), np.int16(0), np.float32(-1.2)
        if st == 4:
            return True, np.int32(0), np.int8(2), np.int16(0), np.float32(-0.3)
        if st == 5:
            return True, np.int32(0), np.int8(4), np.int16(0), np.float32(-2.8)
        if st == 6:
            return True, np.int32(0), np.int8(5), np.int16(0), np.float32(-3.2)

    return False, np.int32(0), np.int8(0), np.int16(0), np.float32(0.0)


@njit(parallel=True, cache=True)
def count_children(c, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, state, trie, slots):
    beam_n = len(state.scores)
    counts = np.zeros(beam_n, dtype=np.int32)
    for i in prange(beam_n):
        qb = state.c2q[i, c]
        mode, node, pfw = state.modes[i], state.nodes[i], state.pfws[i]
        if qb != -1:
            p = -1
            for k in range(83):
                if state.decks[i, k] == qb:
                    p = k
                    break
            ok, _, _, _, _ = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
            if ok:
                counts[i] = 1
        else:
            cnt = 0
            if mode == 0:
                for e in range(trie.edge_start[0], trie.edge_start[1]):
                    if state.q2c[i, state.decks[i, slots.upper_slot[trie.edge_char[e]]]] == -1:
                        cnt += 1
                if allow_lead_digits and t == 0:
                    for d in range(10):
                        if state.q2c[i, state.decks[i, slots.digit_slot[d]]] == -1:
                            cnt += 1
            elif mode == 1:
                for e in range(trie.edge_start[node], trie.edge_start[node + 1]):
                    if state.q2c[i, state.decks[i, slots.lower_slot[trie.edge_char[e]]]] == -1:
                        cnt += 1
                if trie.word_logp[node] > -1e8:
                    for ps in (28, 27, 26, 33):
                        if state.q2c[i, state.decks[i, ps]] == -1:
                            cnt += 1
            elif mode == 2:
                for e in range(trie.edge_start[0], trie.edge_start[1]):
                    ci = trie.edge_char[e]
                    if state.q2c[i, state.decks[i, slots.lower_slot[ci]]] == -1:
                        cnt += 1
                    if allow_mid_upper and state.q2c[i, state.decks[i, slots.upper_slot[ci]]] == -1:
                        cnt += 1
                if allow_mid_digits:
                    for d in range(10):
                        if state.q2c[i, state.decks[i, slots.digit_slot[d]]] == -1:
                            cnt += 1
            elif mode == 3:
                if state.q2c[i, state.decks[i, 26]] == -1:
                    cnt = 1
            elif mode == 4 or mode == 5:
                if state.q2c[i, state.decks[i, 28]] == -1:
                    cnt = 1
            elif mode == 6:
                for d in range(10):
                    if state.q2c[i, state.decks[i, slots.digit_slot[d]]] == -1:
                        cnt += 1
                for ps in (28, 27, 26):
                    if state.q2c[i, state.decks[i, ps]] == -1:
                        cnt += 1
            counts[i] = cnt
    return counts


@njit(parallel=True, cache=True)
def fill_children(c, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, offsets, state, trie, slots, cands):
    c_par, c_slot, c_node, c_mode, c_pfw, c_sc = cands
    beam_n = len(state.scores)
    for i in prange(beam_n):
        pos = offsets[i]
        qb = state.c2q[i, c]
        mode, node, pfw, base = state.modes[i], state.nodes[i], state.pfws[i], state.scores[i]
        if qb != -1:
            p = -1
            for k in range(83):
                if state.decks[i, k] == qb:
                    p = k
                    break
            ok, nn, nm, npf, dl = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
            if ok:
                c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, nn, nm, npf, base + dl
        else:
            if mode == 0:
                for e in range(trie.edge_start[0], trie.edge_start[1]):
                    p = slots.upper_slot[trie.edge_char[e]]
                    if state.q2c[i, state.decks[i, p]] == -1:
                        _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                        c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, nn, nm, npf, base + dl
                        pos += 1
                if allow_lead_digits and t == 0:
                    for d in range(10):
                        p = slots.digit_slot[d]
                        if state.q2c[i, state.decks[i, p]] == -1:
                            c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, 0, 3, 0, base - np.float32(0.2)
                            pos += 1
            elif mode == 1:
                for e in range(trie.edge_start[node], trie.edge_start[node + 1]):
                    p = slots.lower_slot[trie.edge_char[e]]
                    if state.q2c[i, state.decks[i, p]] == -1:
                        _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                        c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, nn, nm, npf, base + dl
                        pos += 1
                if trie.word_logp[node] > -1e8:
                    for p in (28, 27, 26, 33):
                        if state.q2c[i, state.decks[i, p]] == -1:
                            _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                            c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, nn, nm, npf, base + dl
                            pos += 1
            elif mode == 2:
                for e in range(trie.edge_start[0], trie.edge_start[1]):
                    ci = trie.edge_char[e]
                    p1 = slots.lower_slot[ci]
                    if state.q2c[i, state.decks[i, p1]] == -1:
                        _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p1, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                        c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p1, nn, nm, npf, base + dl
                        pos += 1
                    if allow_mid_upper:
                        p2 = slots.upper_slot[ci]
                        if state.q2c[i, state.decks[i, p2]] == -1:
                            _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p2, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                            c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p2, nn, nm, npf, base + dl
                            pos += 1
                if allow_mid_digits:
                    for d in range(10):
                        p = slots.digit_slot[d]
                        if state.q2c[i, state.decks[i, p]] == -1:
                            c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, 0, 6, 0, base - np.float32(4.2)
                            pos += 1
            elif mode == 3:
                if state.q2c[i, state.decks[i, 26]] == -1:
                    c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, 26, 0, 5, 0, base - np.float32(0.1)
            elif mode == 4 or mode == 5:
                if state.q2c[i, state.decks[i, 28]] == -1:
                    nm = 2 if mode == 4 else 0
                    c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, 28, 0, nm, 0, base - np.float32(0.05)
            elif mode == 6:
                for d in range(10):
                    p = slots.digit_slot[d]
                    if state.q2c[i, state.decks[i, p]] == -1:
                        c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, 0, 6, 0, base - np.float32(1.2)
                        pos += 1
                for p in (28, 27, 26):
                    if state.q2c[i, state.decks[i, p]] == -1:
                        _, nn, nm, npf, dl = eval_transition(mode, node, pfw, p, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
                        c_par[pos], c_slot[pos], c_node[pos], c_mode[pos], c_pfw[pos], c_sc[pos] = i, p, nn, nm, npf, base + dl
                        pos += 1


@njit(parallel=True, cache=True)
def materialize(sel, c, cands, old_state, new_state, perm, hist_parent, hist_slot):
    nd, nc2, nq2, nn, nm, npf, nsc = new_state
    od, oc2, oq2, _, _, _, _ = old_state
    c_par, c_slot, c_node, c_mode, c_pfw, c_sc = cands
    for j in prange(len(sel)):
        idx = sel[j]
        par = c_par[idx]
        p = c_slot[idx]
        nn[j], nm[j], npf[j], nsc[j] = c_node[idx], c_mode[idx], c_pfw[idx], c_sc[idx]
        hist_parent[j] = par
        hist_slot[j] = p

        for k in range(83):
            nc2[j, k] = oc2[par, k]
            nq2[j, k] = oq2[par, k]
        q = od[par, p]
        nc2[j, c] = q
        nq2[j, q] = c

        for k in range(83):
            nd[j, k] = od[par, perm[p, k]]


# ---------------------------------------------------------------------------
# Shared beam-stepping helpers
# ---------------------------------------------------------------------------
def init_state(c2q_init=None, q2c_init=None) -> BeamState:
    return BeamState(
        decks=np.arange(83, dtype=np.uint8).reshape(1, 83),
        c2q=np.full((1, 83), -1, dtype=np.int8) if c2q_init is None else c2q_init.reshape(1, 83).copy(),
        q2c=np.full((1, 83), -1, dtype=np.int8) if q2c_init is None else q2c_init.reshape(1, 83).copy(),
        nodes=np.zeros(1, dtype=np.int32),
        modes=np.zeros(1, dtype=np.int8),
        pfws=np.zeros(1, dtype=np.int16),
        scores=np.zeros(1, dtype=np.float32),
    )


def slice_state(state: BeamState, b0: int, b1: int) -> BeamState:
    return BeamState(*(arr[b0:b1].copy() for arr in state))


def expand_step(state: BeamState, c: int, t: int, allow_lead_digits: bool, allow_mid_digits: bool, allow_mid_upper: bool, trie: WordTrie, slots: SlotTables):
    c32 = np.int32(c)
    counts = count_children(c32, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, state, trie, slots)
    total = int(counts.sum())
    if total == 0:
        return None
    offsets = np.empty(len(counts), dtype=np.int32)
    offsets[0] = 0
    if len(counts) > 1:
        np.cumsum(counts[:-1], out=offsets[1:])

    cands = Candidates(
        parent=np.empty(total, dtype=np.int32),
        slot=np.empty(total, dtype=np.uint8),
        node=np.empty(total, dtype=np.int32),
        mode=np.empty(total, dtype=np.int8),
        pfw=np.empty(total, dtype=np.int16),
        score=np.empty(total, dtype=np.float32),
    )
    fill_children(c32, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, offsets, state, trie, slots, cands)
    return cands


def apply_selection(state: BeamState, cands: Candidates, sel: np.ndarray, c: int, slots: SlotTables):
    m = len(sel)
    new_state = BeamState(
        decks=np.empty((m, 83), dtype=np.uint8),
        c2q=np.empty((m, 83), dtype=np.int8),
        q2c=np.empty((m, 83), dtype=np.int8),
        nodes=np.empty(m, dtype=np.int32),
        modes=np.empty(m, dtype=np.int8),
        pfws=np.empty(m, dtype=np.int16),
        scores=np.empty(m, dtype=np.float32),
    )
    hp = np.empty(m, dtype=np.int32)
    hs = np.empty(m, dtype=np.uint8)
    materialize(sel, np.int32(c), cands, state, new_state, slots.perm, hp, hs)
    return new_state, hp, hs


def cap_per_group(scores: np.ndarray, groups: np.ndarray, cap: int) -> np.ndarray:
    order = np.lexsort((-scores, groups))
    gs_sorted = groups[order]
    is_new = np.empty(len(gs_sorted), dtype=np.bool_)
    is_new[0] = True
    is_new[1:] = gs_sorted[1:] != gs_sorted[:-1]
    starts = np.nonzero(is_new)[0]
    within_rank = np.arange(len(gs_sorted)) - np.repeat(starts, np.diff(np.append(starts, len(gs_sorted))))
    return order[within_rank < cap].astype(np.int32)


def top_k_indices(scores: np.ndarray, k: int, sorted_desc: bool = False) -> np.ndarray:
    n = len(scores)
    sel = np.argpartition(-scores, k)[:k].astype(np.int32) if n > k else np.arange(n, dtype=np.int32)
    return sel[np.argsort(-scores[sel])] if sorted_desc else sel


def rank_final_states(state: BeamState, trie: WordTrie) -> np.ndarray:
    fsc = state.scores.copy()
    fsc[(state.modes == 5) | (state.modes == 0)] += 2.0
    incomplete = (state.modes == 1) & (trie.word_logp[state.nodes] < -1e8)
    fsc[incomplete] -= 10.0
    return fsc


def reconstruct_text(idx: int, hist_p: list[np.ndarray], hist_s: list[np.ndarray]) -> str:
    chars = []
    cur = idx
    for t in range(len(hist_p) - 1, -1, -1):
        chars.append(ALPH[int(hist_s[t][cur])])
        cur = int(hist_p[t][cur])
    chars.reverse()
    return ''.join(chars)


# ---------------------------------------------------------------------------
# High-level solvers: standard beam (cascade) + 2-level diverse beam (0-crib)
# ---------------------------------------------------------------------------
def solve_panel(
    row, trie: WordTrie, slots: SlotTables, beam_width=2000,
    c2q_init=None, q2c_init=None, allow_lead_digits=True, allow_mid_digits=True, allow_mid_upper=True, top_n=1,
):
    state = init_state(c2q_init, q2c_init)
    hist_p, hist_s = [], []
    for t, c in enumerate(row):
        cands = expand_step(state, c, t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
        if cands is None:
            return []
        sel = top_k_indices(cands.score, beam_width)
        state, hp, hs = apply_selection(state, cands, sel, c, slots)
        hist_p.append(hp)
        hist_s.append(hs)

    fsc = rank_final_states(state, trie)
    return [
        (float(fsc[i]), reconstruct_text(int(i), hist_p, hist_s), state.c2q[i].copy(), state.q2c[i].copy())
        for i in np.argsort(-fsc)[:top_n]
    ]


def solve_panel_0crib(
    row, trie: WordTrie, slots: SlotTables, G=250, batch_size=10,
    bw_pre=150000, cap1=2000, sub_k=250, cap2=250, bw_tail=100000,
    allow_lead_digits=False, allow_mid_digits=False, allow_mid_upper=False, verify_fn=None,
):
    seen = set()
    reps = [i for i, c in enumerate(row) if (c in seen) or seen.add(c)]
    if len(reps) < 6:
        return solve_panel(row, trie, slots, bw_pre, allow_lead_digits=allow_lead_digits, allow_mid_digits=allow_mid_digits, allow_mid_upper=allow_mid_upper, top_n=3)
    t1, t2, t_end_cap = reps[1], reps[2], reps[5]

    # Phase A: t = 0 .. t1
    state = init_state()
    pre_hp, pre_hs = [], []
    for t in range(t1 + 1):
        cands = expand_step(state, row[t], t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
        if cands is None:
            return []
        sel = top_k_indices(cands.score, G if t == t1 else bw_pre, sorted_desc=(t == t1))
        state, hp, hs = apply_selection(state, cands, sel, row[t], slots)
        pre_hp.append(hp)
        pre_hs.append(hs)

    # Phase B: expand top G roots in batches with a 2nd diversity split at t2
    n_roots = len(state.scores)
    for b0 in range(0, n_roots, batch_size):
        b1 = min(n_roots, b0 + batch_size)
        b_state = slice_state(state, b0, b1)
        groups = np.arange(b1 - b0, dtype=np.int32)
        post_hp, post_hs = [], []
        dead = False

        for t in range(t1 + 1, len(row)):
            cands = expand_step(b_state, row[t], t, allow_lead_digits, allow_mid_digits, allow_mid_upper, trie, slots)
            if cands is None:
                dead = True
                break
            cg = groups[cands.parent]
            if t < t2:
                sel = cap_per_group(cands.score, cg, cap1)
                groups = cg[sel]
            elif t == t2:
                sel = cap_per_group(cands.score, cg, sub_k)
                groups = np.arange(len(sel), dtype=np.int32)
            elif t < t_end_cap:
                sel = cap_per_group(cands.score, cg, cap2)
                groups = cg[sel]
            else:
                sel = top_k_indices(cands.score, bw_tail)
                groups = cg[sel]
            b_state, hp, hs = apply_selection(b_state, cands, sel, row[t], slots)
            post_hp.append(hp)
            post_hs.append(hs)

        if not dead:
            fsc = rank_final_states(b_state, trie)
            for idx in np.argsort(-fsc)[:3]:
                tail_chars = []
                cur = int(idx)
                for k in range(len(post_hp) - 1, -1, -1):
                    tail_chars.append(ALPH[int(post_hs[k][cur])])
                    cur = int(post_hp[k][cur])
                head_txt = reconstruct_text(cur + b0, pre_hp, pre_hs)
                txt = head_txt + ''.join(reversed(tail_chars))
                cand = (float(fsc[idx]), txt, b_state.c2q[idx].copy(), b_state.q2c[idx].copy())
                if verify_fn is None or verify_fn(cand):
                    return [cand]
    return []


def complete_bijection(q2c: np.ndarray) -> list[int]:
    deck = [int(x) for x in q2c]
    missing_q = [i for i, v in enumerate(deck) if v == -1]
    if len(missing_q) == 1:
        deck[missing_q[0]] = (set(range(83)) - (set(deck) - {-1})).pop()
    return deck


def zero_crib_attack(ct_dict, true_pt, true_deck, trie: WordTrie, trie_cascade: WordTrie, slots: SlotTables, beam_width=150000):
    names = list(ct_dict.keys())
    total_rep = lambda r: len(r) - len(set(r))
    early_rep = lambda r: len(r[:45]) - len(set(r[:45]))
    panel_order = sorted(names, key=lambda n: (total_rep(ct_dict[n]), early_rep(ct_dict[n])), reverse=True)
    t0 = time.time()

    seed = None
    for n in panel_order:
        ts = time.time()
        others = [m for m in names if m != n]

        def verify_cand(cand):
            _, _, c2, q2 = cand
            best_other = max(others, key=lambda m: sum(c2[c] != -1 for c in ct_dict[m]) / len(ct_dict[m]))
            return bool(solve_panel(ct_dict[best_other], trie_cascade, slots, 4000, c2, q2, top_n=1))

        cands = solve_panel_0crib(ct_dict[n], trie, slots, bw_pre=beam_width, verify_fn=verify_cand)
        dt = time.time() - ts
        if not cands:
            print(f'  [0-crib] {n}: 0 verified survivors ({dt:.2f}s)')
            continue
        sc, txt, c2q, q2c = cands[0]
        print(f'  [0-crib] {n} ({dt:.2f}s, total_rep={total_rep(ct_dict[n])}): score={sc:.1f} pinned={int((c2q != -1).sum())}/83 | {txt}')
        seed = (n, txt, c2q, q2c)
        break

    if seed is None:
        raise RuntimeError('0-crib attack failed to lock onto any panel')

    seed_name, seed_txt, c2q, q2c = seed
    decoded = {seed_name: seed_txt}
    rem = [n for n in names if n != seed_name]
    while rem:
        rem.sort(key=lambda n: sum(c2q[c] != -1 for c in ct_dict[n]) / len(ct_dict[n]), reverse=True)
        n = rem.pop(0)
        cands = solve_panel(ct_dict[n], trie_cascade, slots, 4000, c2q, q2c, top_n=1)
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

    print(f'  True D0 SHA-256     : {hashlib.sha256(bytes(true_deck)).hexdigest()}')
    print(f'  Recovered D0 SHA-256: {hashlib.sha256(bytes(rec_deck)).hexdigest()}')
    print(
        f'  ==> 0-CRIB RESULT in {elapsed:.2f}s: {exact_panels}/{len(names)} panels exact '
        f'({exact_chars}/{total_chars} chars), D0={deck_matches}/83 (100% exact={rec_deck == true_deck})'
    )
    assert exact_panels == len(names) and exact_chars == total_chars and rec_deck == true_deck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--beam', type=int, default=150000)
    args = ap.parse_args()

    t0 = time.time()
    slots = build_slot_tables()
    trie, n_words = build_word_trie(50000)
    trie_cascade, n_words_c = build_word_trie(150000)
    print(f'Built wordfreq tries ({n_words} pass1, {n_words_c} cascade) in {time.time() - t0:.2f}s')

    t_jit = time.time()
    _ = solve_panel([0, 1, 2], trie, slots, beam_width=10)
    print(f'Numba JIT ready in {time.time() - t_jit:.2f}s')

    # unseen = {
    #     'M1': 'When the winter wind blows across the frozen valley, the old lantern still glows above the stone bridge.',
    #     'M2': 'Every morning the baker opens the wooden shutters and listens to the quiet footsteps in the narrow street.',
    #     'M3': 'Several ships left the harbor before dawn, carrying timber, copper, and letters toward the southern islands.',
    #     'M4': 'Nobody knew why the brass clock stopped at midnight, yet its hands moved again when the rain finally ceased.',
    #     'M5': 'During the long summer drought, travelers followed the dry riverbed until they reached a clear mountain spring.',
    #     'M6': 'Although the library map was faded and torn, the scholar traced the hidden tunnel beneath the eastern tower.',
    #     'M7': 'Across the open meadow, three silver birds circled the ancient oak tree before vanishing into the mist.',
    #     'M8': 'Before the storm arrived, the captain checked every rope, locked the cargo hatch, and studied the compass.',
    #     'M9': 'After many years of silence, the distant bell rang twice and reminded the village of an older promise.',
    # }
    unseen = {
        'M1': 'Preheat the oven to two hundred degrees celsius, making sure not to burn yourself.',
        'M2': 'Halve one kilogram of ripe tomatoes, making sure not to cut yourself.',
        'M3': 'Chop two onions and peel six garlic cloves, making sure not to cry.',
        'M4': 'Toss everything with olive oil, salt and pepper, making sure not to add too much.',
        'M5': 'Roast for thirty five minutes until caramelised.',
        'M6': 'Transfer to a pot with five hundred milliliters of vegetable stock, making sure the liquid covers the ingredients.',
        'M7': 'Simmer for ten minutes with fresh basil, making sure the flavors meld.',
        'M8': 'Blend until silky smooth and stir in one hundred milliliters of cream, making sure to have a tasty result.',
        'M9': 'When the soup is ready, serve it hot in warm bowls with fresh basil, parmesan and crusty sourdough bread so your god can enjoy the meal.',
    }
    d_rand = random.Random(987654321).sample(range(83), 83)
    ct_unseen = {k: encrypt(v, d_rand) for k, v in unseen.items()}

    print(f'\n=== Generated Ciphertexts (random D0, len={sum(len(v) for v in ct_unseen.values())} symbols) ===')
    for k, row in ct_unseen.items():
        print(f'  {k} (len={len(row):3d}): {row}')

    print(f'\n=== 0-CRIB TEST: 9 Unrelated English Sentences (0 shared prefixes) + Random D0 (beam={args.beam}) ===')
    zero_crib_attack(ct_unseen, unseen, d_rand, trie, trie_cascade, slots, beam_width=args.beam)


if __name__ == '__main__':
    main()
