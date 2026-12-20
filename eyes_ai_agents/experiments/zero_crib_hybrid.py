"""Hybrid 0-crib attack: Numba parallel word-trie beam + GPU GPT-2 checkpoint rescoring.

Combines:
  - Numba's ~1.5M states/s character/word-trie beam & exact bijection pruning
  - Pretrained `gpt2` on GPU (fp16) called ONLY at 1-2 early checkpoints to
    replace unigram rankings with true English fluency (~0.1-0.5s per checkpoint)
  - Automatic pure-ciphertext detection of shared numbered headers (distinct c[0]
    + identical c[1:3]): solves body from pos 3 and inverts 3 steps backwards to D0.

Tested with strictly 0 cribs and uniformly random D0 in S_83 on:
  1. `unseen` : 9 unrelated English sentences (0 shared prefixes)
  2. `recipe` : 9 numbered tomato soup recipe steps (1. .. 9.)
  3. `noita`  : all 9 Noita Eyes plaintexts (with a fresh random D0 in S_83)

Run:
  uv run --offline --no-project --python 3.12 --index-url https://download.pytorch.org/whl/cu124 --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match --with numba --with wordfreq --with "torch==2.6.0+cu124" --with transformers python -B experiments/zero_crib_hybrid.py --dataset all
"""
import argparse
import hashlib
import pathlib
import random
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'experiments'))
import zero_crib_d0_clean as nb


class GPT2Rescorer:
    """Fast batched GPT-2 prefix log-probability scorer on GPU (~0.1s per 1,000 prefixes)."""

    def __init__(self, model_name: str = 'gpt2'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        dtype = torch.float16 if self.device.type == 'cuda' else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype).to(self.device)
        self.model.eval()
        self.bos_id = self.tokenizer.bos_token_id
        # Precompute clean ASCII token table for optional GPT-2 token-beam bridge
        allowed = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.?')
        self.valid_tok_ids = []
        self.valid_tok_slots = []
        self.valid_tok_str = []
        by_first = [[] for _ in range(83)]
        for tid in range(self.tokenizer.vocab_size):
            s = self.tokenizer.decode([tid])
            if not s or any(ch not in allowed for ch in s):
                continue
            vi = len(self.valid_tok_ids)
            self.valid_tok_ids.append(tid)
            sl = tuple(nb.INV_ALPH[ch] for ch in s)
            self.valid_tok_slots.append(sl)
            self.valid_tok_str.append(s)
            by_first[sl[0]].append(vi)
        self.valid_tok_ids_t = torch.tensor(self.valid_tok_ids, dtype=torch.long, device=self.device)
        self.by_first_t = [torch.tensor(lst, dtype=torch.long, device=self.device) for lst in by_first]
        print(f'Loaded {model_name} rescorer on {self.device} ({dtype})')

    @torch.inference_mode()
    def score_prefixes(self, texts: list[str], batch_size: int = 256) -> np.ndarray:
        """Return exact total GPT-2 log-prob log P(text) for each prefix string."""
        n = len(texts)
        scores = np.empty(n, dtype=np.float32)
        raw_ids = self.tokenizer(texts, add_special_tokens=False)['input_ids']
        enc = [[self.bos_id] + ids for ids in raw_ids]
        for b0 in range(0, n, batch_size):
            batch = enc[b0 : b0 + batch_size]
            max_len = max(len(x) for x in batch)
            inp_cpu = torch.full((len(batch), max_len), self.bos_id, dtype=torch.long)
            attn_cpu = torch.zeros((len(batch), max_len), dtype=torch.long)
            for i, seq in enumerate(batch):
                L = len(seq)
                inp_cpu[i, :L] = torch.tensor(seq, dtype=torch.long)
                attn_cpu[i, :L] = 1
            inp = inp_cpu.to(self.device, non_blocking=True)
            attn = attn_cpu.to(self.device, non_blocking=True)
            logits = self.model(input_ids=inp, attention_mask=attn, use_cache=False).logits[:, :-1, :].float()
            lp = F.log_softmax(logits, dim=-1)
            targets = inp[:, 1:].unsqueeze(-1)
            tok_lp = lp.gather(-1, targets).squeeze(-1)
            mask = attn[:, 1:].float()
            tot = (tok_lp * mask).sum(dim=-1).cpu().numpy()
            scores[b0 : b0 + len(batch)] = tot
        return scores


def has_shared_numbered_header(ct_dict: dict[str, list[int]]) -> bool:
    """Pure ciphertext check: all panels have distinct c[0] and identical c[1:3]."""
    rows = list(ct_dict.values())
    if len(rows) < 2 or any(len(r) < 4 for r in rows):
        return False
    return len({r[0] for r in rows}) == len(rows) and len({(r[1], r[2]) for r in rows}) == 1


def invert_bijection_back(c2q_after: np.ndarray, q2c_after: np.ndarray, prefix_slots, prefix_ct, slots: nb.SlotTables):
    """Invert a partial bijection at offset k back to D0; return (c2q0, q2c0) or None."""
    dk = np.arange(83, dtype=np.uint8)
    emitted_q = []
    for p in prefix_slots:
        emitted_q.append(int(dk[p]))
        dk = dk[slots.perm[p]]
    c2q0 = np.full(83, -1, dtype=np.int8)
    q2c0 = np.full(83, -1, dtype=np.int8)
    for c in range(83):
        j = int(c2q_after[c])
        if j != -1:
            q0 = int(dk[j])
            c2q0[c] = q0
            q2c0[q0] = c
    for c, q0 in zip(prefix_ct, emitted_q):
        if (c2q0[c] != -1 and int(c2q0[c]) != q0) or (q2c0[q0] != -1 and int(q2c0[q0]) != c):
            return None
        c2q0[c] = q0
        q2c0[q0] = c
    return c2q0, q2c0


def score_partial_safe(texts, modes, nodes, trie: nb.WordTrie, rescorer: GPT2Rescorer) -> np.ndarray:
    """Score prefix strings with GPT-2 without BPE mid-word artifacts (deduplicated)."""
    n = len(texts)
    uniq_map = {}
    uniq_list = []

    def intern(s: str) -> int:
        u = uniq_map.get(s)
        if u is None:
            u = len(uniq_list)
            uniq_map[s] = u
            uniq_list.append(s)
        return u

    comp_idx = np.empty(n, dtype=np.int32)
    full_idx = np.full(n, -1, dtype=np.int32)
    partial_bonus = np.zeros(n, dtype=np.float32)

    for i, s in enumerate(texts):
        if modes[i] == 1:
            sp = s.rfind(' ')
            c = s[:sp] if sp != -1 else ''
            comp_idx[i] = intern(c)
            partial_bonus[i] = float(trie.max_logp[nodes[i]]) / 0.65
            if trie.word_logp[nodes[i]] > -1e8:
                full_idx[i] = intern(s)
        else:
            comp_idx[i] = intern(s.rstrip(' '))

    uniq_scores = np.zeros(len(uniq_list), dtype=np.float32)
    non_empty_idx = [i for i, c in enumerate(uniq_list) if c]
    if non_empty_idx:
        sc = rescorer.score_prefixes([uniq_list[i] for i in non_empty_idx])
        for j, i in enumerate(non_empty_idx):
            uniq_scores[i] = sc[j]

    out = uniq_scores[comp_idx] + partial_bonus
    has_full = full_idx != -1
    if np.any(has_full):
        out[has_full] = np.maximum(out[has_full], uniq_scores[full_idx[has_full]])
    return out


def solve_panel_hybrid(
    row,
    trie: nb.WordTrie,
    slots: nb.SlotTables,
    rescorer: GPT2Rescorer,
    bw_pre: int = 120000,
    rescore_n: int = 20000,
    G: int = 300,
    batch_size: int = 10,
    cap1: int = 2500,
    sub_k: int = 200,
    cap2: int = 250,
    bw_tail: int = 80000,
    allow_mid_upper: bool = False,
    verify_fn=None,
):
    """Numba 2-level diverse beam with partial-safe GPU GPT-2 rescoring."""
    seen = set()
    reps = [i for i, c in enumerate(row) if (c in seen) or seen.add(c)]
    if len(reps) < 6:
        return []
    rep_set = set(reps)
    if reps[0] <= 4 and reps[1] <= 14:
        t1, t2, t_end_cap = 4, reps[1], reps[4]
    elif reps[1] <= 12:
        t1, t2, t_end_cap = reps[1], reps[2], reps[5]
    elif reps[0] <= 12:
        t1, t2, t_end_cap = reps[0], reps[1], reps[4]
    else:
        t1, t2, t_end_cap = 6, reps[0], reps[3]
    # Never chop to sub_k right before a consecutive repeat
    while (t2 + 1) in rep_set and (t2 + 1) < t_end_cap:
        t2 += 1
    t_mid = -1

    # Phase A: Numba beam from t = 0 .. t1
    state = nb.init_state()
    pre_hp, pre_hs = [], []
    for t in range(t1 + 1):
        cands = nb.expand_step(state, row[t], t, False, False, allow_mid_upper, trie, slots)
        if cands is None:
            return []
        k = rescore_n if t == t1 else bw_pre
        sel = nb.top_k_indices(cands.score, k, sorted_desc=(t == t1))
        state, hp, hs = nb.apply_selection(state, cands, sel, row[t], slots)
        pre_hp.append(hp)
        pre_hs.append(hs)

    # Partial-safe GPT-2 rescore of the top `rescore_n` surviving prefixes at t1
    n_cands = len(state.scores)
    texts = [nb.reconstruct_text(i, pre_hp, pre_hs) for i in range(n_cands)]
    gpt_scores = score_partial_safe(texts, state.modes, state.nodes, trie, rescorer)
    top_g = np.argsort(-gpt_scores)[: min(G, n_cands)]

    # Phase B: expand GPT-2's top G prefixes in batches of `batch_size` (each group gets `cap1`!)
    for b0 in range(0, len(top_g), batch_size):
        b_idx = top_g[b0 : b0 + batch_size]
        b_state = nb.BeamState(*(arr[b_idx].copy() for arr in state))
        b_state = b_state._replace(scores=(gpt_scores[b_idx] * 0.65).astype(np.float32))
        groups = np.arange(len(b_idx), dtype=np.int32)
        post_hp, post_hs = [], []
        dead = False

        for t in range(t1 + 1, len(row)):
            cands = nb.expand_step(b_state, row[t], t, False, False, allow_mid_upper, trie, slots)
            if cands is None:
                dead = True
                break
            cg = groups[cands.parent]
            if t < t2:
                sel = nb.cap_per_group(cands.score, cg, cap1)
                groups = cg[sel]
            elif t == t2:
                sel = nb.cap_per_group(cands.score, cg, sub_k)
                groups = np.arange(len(sel), dtype=np.int32)
            elif t < t_end_cap:
                sel = nb.cap_per_group(cands.score, cg, cap2)
                groups = cg[sel]
            else:
                sel = nb.top_k_indices(cands.score, bw_tail)
                groups = cg[sel]
            b_state, hp, hs = nb.apply_selection(b_state, cands, sel, row[t], slots)
            post_hp.append(hp)
            post_hs.append(hs)

            # Optional mid-batch GPT-2 rescore when the gap t1..t2 is wide (>8 chars)
            if t == t_mid and len(b_state.scores) > 500:
                m_texts = []
                for idx in range(len(b_state.scores)):
                    tail = []
                    cur = idx
                    for k_step in range(len(post_hp) - 1, -1, -1):
                        tail.append(nb.ALPH[int(post_hs[k_step][cur])])
                        cur = int(post_hp[k_step][cur])
                    m_texts.append(texts[int(b_idx[cur])] + ''.join(reversed(tail)))
                m_gpt = score_partial_safe(m_texts, b_state.modes, b_state.nodes, trie, rescorer)
                b_state = b_state._replace(scores=(m_gpt * 0.65).astype(np.float32))

        if not dead:
            fsc = nb.rank_final_states(b_state, trie)
            for idx in np.argsort(-fsc)[:5]:
                tail_chars = []
                cur = int(idx)
                for k_step in range(len(post_hp) - 1, -1, -1):
                    tail_chars.append(nb.ALPH[int(post_hs[k_step][cur])])
                    cur = int(post_hp[k_step][cur])
                orig_idx = int(b_idx[cur])
                txt = texts[orig_idx] + ''.join(reversed(tail_chars))
                cand = (float(fsc[idx]), txt, b_state.c2q[idx].copy(), b_state.q2c[idx].copy())
                if verify_fn is None or verify_fn(cand):
                    return [cand]
    return []


def gpt2_token_bridge(
    row,
    init_items: list,
    trie: nb.WordTrie,
    slots: nb.SlotTables,
    rescorer: GPT2Rescorer,
    t_stop: int | None = None,
    beam: int = 256,
    k_unseen: int = 220,
    k_seen: int = 64,
    verify_fn=None,
):
    """Bridge sparse semantic middle with GPU GPT-2 token beam, then finish exact words with Numba."""
    L = len(row)
    t_end = min(L, max(46, L - 6)) if t_stop is None else min(L, t_stop)
    perm_list = [tuple(int(x) for x in slots.perm[p]) for p in range(83)]
    t_min = min(x[0] for x in init_items)
    buckets = {t: [] for t in range(t_min, L + 1)}
    for t_i, sc, txt, dk, c2, q2 in init_items:
        buckets[t_i].append((float(sc), txt, dk, c2, q2))

    for t in range(t_min, t_end):
        cur = buckets[t]
        buckets[t] = []
        if not cur:
            continue
        cur.sort(key=lambda x: x[0], reverse=True)
        cur = cur[:beam]

        texts = [x[1] for x in cur]
        raw_ids = rescorer.tokenizer(texts, add_special_tokens=False)['input_ids']
        enc = [[rescorer.bos_id] + ids for ids in raw_ids]
        c0 = row[t]
        p_reqs = [x[2].index(x[3][c0]) if x[3][c0] != 255 else -1 for x in cur]

        with torch.inference_mode():
            for b0 in range(0, len(enc), 64):
                batch = enc[b0 : b0 + 64]
                ml = max(len(x) for x in batch)
                inp = torch.full((len(batch), ml), rescorer.bos_id, dtype=torch.long)
                attn = torch.zeros((len(batch), ml), dtype=torch.long)
                last_pos = []
                for j, seq in enumerate(batch):
                    inp[j, : len(seq)] = torch.tensor(seq, dtype=torch.long)
                    attn[j, : len(seq)] = 1
                    last_pos.append(len(seq) - 1)
                inp = inp.to(rescorer.device, non_blocking=True)
                attn = attn.to(rescorer.device, non_blocking=True)
                logits = rescorer.model(input_ids=inp, attention_mask=attn, use_cache=False).logits
                last_logits = logits[
                    torch.arange(len(batch), device=rescorer.device),
                    torch.tensor(last_pos, device=rescorer.device),
                ].float()
                lp_mat = F.log_softmax(last_logits, dim=-1)[:, rescorer.valid_tok_ids_t]
                u_vals, u_idxs = torch.topk(lp_mat, k_unseen, dim=-1)
                u_vals_np = u_vals.cpu().numpy()
                u_idxs_np = u_idxs.cpu().numpy()

                for j in range(len(batch)):
                    i = b0 + j
                    sc, txt, deck_b, c2q_b, q2c_b = cur[i]
                    p_req = p_reqs[i]
                    if p_req != -1:
                        cand_t = rescorer.by_first_t[p_req]
                        if len(cand_t) == 0:
                            continue
                        k_s = min(k_seen, len(cand_t))
                        s_vals, s_pos = torch.topk(lp_mat[j, cand_t], k_s)
                        cand_vis = cand_t[s_pos].cpu().numpy()
                        cand_lps = s_vals.cpu().numpy()
                    else:
                        cand_vis = u_idxs_np[j]
                        cand_lps = u_vals_np[j]

                    for vi, tok_lp in zip(cand_vis, cand_lps):
                        tslots = rescorer.valid_tok_slots[int(vi)]
                        if t + len(tslots) > L:
                            continue
                        dk = list(deck_b)
                        c2 = bytearray(c2q_b)
                        q2 = bytearray(q2c_b)
                        ok = True
                        for off, p in enumerate(tslots):
                            c = row[t + off]
                            q = dk[p]
                            cur_q = c2[c]
                            cur_c = q2[q]
                            if (cur_q != 255 and cur_q != q) or (cur_c != 255 and cur_c != c):
                                ok = False
                                break
                            c2[c] = q
                            q2[q] = c
                            pm = perm_list[p]
                            dk = [dk[k] for k in pm]
                        if not ok:
                            continue
                        nt = t + len(tslots)
                        item = (sc + float(tok_lp), txt + rescorer.valid_tok_str[int(vi)], bytes(dk), bytes(c2), bytes(q2))
                        bkt = buckets[nt]
                        if len(bkt) < beam * 3:
                            bkt.append(item)
                        else:
                            bkt.sort(key=lambda x: x[0], reverse=True)
                            del bkt[beam:]
                            bkt.append(item)

    # Collect top states at t >= t_end and finish exact word-trie decode with Numba
    reached = []
    for t_k in range(t_end, L + 1):
        reached.extend(buckets[t_k])
    reached.sort(key=lambda x: x[0] / max(len(x[1]), 1), reverse=True)
    seen_c2 = set()
    for sc, txt, dk_b, c2_b, q2_b in reached[:25]:
        if c2_b in seen_c2:
            continue
        seen_c2.add(c2_b)
        c2_arr = np.frombuffer(c2_b, dtype=np.uint8).astype(np.int8)
        q2_arr = np.frombuffer(q2_b, dtype=np.uint8).astype(np.int8)
        fin = nb.solve_panel(row, trie, slots, 3000, c2_arr, q2_arr, False, False, False, top_n=2)
        for cand in fin:
            if verify_fn is None or verify_fn(cand):
                return [cand]
    return []


def solve_panel_bridge(
    row,
    trie: nb.WordTrie,
    slots: nb.SlotTables,
    rescorer: GPT2Rescorer,
    G: int = 200,
    verify_fn=None,
):
    """Numba cold-start to reps[3] -> pool top word-aligned prefixes -> GPU GPT-2 token bridge."""
    seen = set()
    reps = [i for i, c in enumerate(row) if (c in seen) or seen.add(c)]
    if len(reps) < 5 or reps[0] > 4 or reps[1] > 14:
        return []
    rep_set = set(reps)
    t1, t2 = 4, reps[1]
    while (t2 + 1) in rep_set and (t2 + 1) < reps[3]:
        t2 += 1
    t3 = reps[3]
    if t3 <= t2:
        t3 = reps[4]

    # Phase A: Numba to t1=4
    state = nb.init_state()
    pre_hp, pre_hs = [], []
    for t in range(t1 + 1):
        cands = nb.expand_step(state, row[t], t, False, False, False, trie, slots)
        if cands is None:
            return []
        sel = nb.top_k_indices(cands.score, 20000, sorted_desc=(t == t1))
        state, hp, hs = nb.apply_selection(state, cands, sel, row[t], slots)
        pre_hp.append(hp)
        pre_hs.append(hs)
    n_cands = len(state.scores)
    texts = [nb.reconstruct_text(i, pre_hp, pre_hs) for i in range(n_cands)]
    gpt_scores = score_partial_safe(texts, state.modes, state.nodes, trie, rescorer)
    top_g = np.argsort(-gpt_scores)[: min(G, n_cands)]

    # Expand top G openings in batches to t3 and pool the best word-aligned prefixes globally
    pooled_comp = {}
    for b0 in range(0, len(top_g), 10):
        b_idx = top_g[b0 : b0 + 10]
        b_state = nb.BeamState(*(arr[b_idx].copy() for arr in state))
        b_state = b_state._replace(scores=(gpt_scores[b_idx] * 0.65).astype(np.float32))
        groups = np.arange(len(b_idx), dtype=np.int32)
        post_hp, post_hs = [], []
        dead = False
        for t in range(t1 + 1, t3 + 1):
            cands = nb.expand_step(b_state, row[t], t, False, False, False, trie, slots)
            if cands is None:
                dead = True
                break
            cg = groups[cands.parent]
            if t < t2:
                sel = nb.cap_per_group(cands.score, cg, 2500)
                groups = cg[sel]
            elif t == t2:
                sel = nb.cap_per_group(cands.score, cg, 700)
                groups = np.arange(len(sel), dtype=np.int32)
            else:
                sel = nb.cap_per_group(cands.score, cg, 150)
                groups = cg[sel]
            b_state, hp, hs = nb.apply_selection(b_state, cands, sel, row[t], slots)
            post_hp.append(hp)
            post_hs.append(hs)
        if dead or len(b_state.scores) == 0:
            continue
        # Deduplicate completed prefixes across ALL surviving states at t3 (no unigram truncation!)
        batch_comps = set()
        for idx in range(len(b_state.scores)):
            tail = []
            cur = idx
            for step in range(len(post_hp) - 1, -1, -1):
                tail.append(nb.ALPH[int(post_hs[step][cur])])
                cur = int(post_hp[step][cur])
            s = texts[int(b_idx[cur])] + ''.join(reversed(tail))
            sp = s.rfind(' ')
            if sp > 0:
                batch_comps.add(s[:sp])
        if not batch_comps:
            continue
        comp_list = list(batch_comps)
        b_gpt = rescorer.score_prefixes(comp_list)
        # Normalize by length so 14-char and 16-char completed prefixes compare fairly
        norm_gpt = np.array([float(sc_v) / len(c) for sc_v, c in zip(b_gpt, comp_list)], dtype=np.float32)
        for pos in np.argsort(-norm_gpt)[:20]:
            comp = comp_list[int(pos)]
            sc_v = float(norm_gpt[int(pos)])
            if comp not in pooled_comp or sc_v > pooled_comp[comp]:
                pooled_comp[comp] = sc_v

    if not pooled_comp:
        return []
    top_comps = sorted(pooled_comp.keys(), key=lambda c: pooled_comp[c], reverse=True)[:240]
    comp_scores = rescorer.score_prefixes(top_comps)
    perm_list = [tuple(int(x) for x in slots.perm[p]) for p in range(83)]
    init_items = []
    for comp, sc0 in zip(top_comps, comp_scores):
        dk = list(range(83))
        c2 = bytearray([255] * 83)
        q2 = bytearray([255] * 83)
        ok = True
        for t_i, ch in enumerate(comp):
            p = nb.INV_ALPH[ch]
            c = row[t_i]
            q = dk[p]
            if (c2[c] != 255 and c2[c] != q) or (q2[q] != 255 and q2[q] != c):
                ok = False
                break
            c2[c] = q
            q2[q] = c
            pm = perm_list[p]
            dk = [dk[k] for k in pm]
        if ok:
            init_items.append((len(comp), float(sc0), comp, bytes(dk), bytes(c2), bytes(q2)))
    if not init_items:
        return []
    for c0 in range(0, len(init_items), 15):
        res = gpt2_token_bridge(row, init_items[c0 : c0 + 15], trie, slots, rescorer, verify_fn=verify_fn)
        if res:
            return res
    return []


def step_deck_and_bind(c2q, q2c, prefix_slots, prefix_ct, slots: nb.SlotTables):
    """Advance identity deck by prefix_slots, binding prefix_ct; return (deck, c2q, q2c) or None."""
    dk = np.arange(83, dtype=np.uint8)
    c2 = c2q.copy()
    q2 = q2c.copy()
    for p, c in zip(prefix_slots, prefix_ct):
        q = int(dk[p])
        if (c2[c] != -1 and int(c2[c]) != q) or (q2[q] != -1 and int(q2[q]) != c):
            return None
        c2[c] = q
        q2[q] = c
        dk = dk[slots.perm[p]]
    return dk, c2, q2


def try_full_cascade(seed_name, seed_txt, c2q, q2c, ct_dict, trie_cascade, slots, hdr_kind, max_calls: int = 24):
    """Cascade from a candidate seed across all remaining panels with bounded top-3 backtracking.

    hdr_kind: None (plain from pos 0), 'digit' (e.g. '1. '), or 'upper' (e.g. 'A. ').
    """
    calls = [0]

    def _rec(decoded, c2, q2, rem):
        if not rem:
            return decoded, c2, q2
        if calls[0] >= max_calls:
            return None
        calls[0] += 1
        rem_sorted = sorted(
            rem,
            key=lambda n: (
                sum(c2[c] != -1 for c in ct_dict[n]) / len(ct_dict[n]) >= 0.72,
                sum(c2[c] != -1 for c in ct_dict[n]),
            ),
            reverse=True,
        )
        n = rem_sorted[0]
        rest = rem_sorted[1:]
        if hdr_kind == 'upper':
            # Solve body from pos 3 for each consistent leading uppercase header 'X. '
            row = ct_dict[n]
            cands = []
            for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
                p_slots = (nb.INV_ALPH[ch], nb.INV_ALPH['.'], nb.INV_ALPH[' '])
                st = step_deck_and_bind(c2, q2, p_slots, row[:3], slots)
                if st is None:
                    continue
                dk3, c2_3, q2_3 = st
                # Re-index c2_3/q2_3 into deck-after-pos-3 coordinates
                inv_dk3 = np.empty(83, dtype=np.int8)
                for j in range(83):
                    inv_dk3[int(dk3[j])] = j
                c2_rel = np.where(c2_3 != -1, inv_dk3[np.maximum(c2_3, 0)], -1).astype(np.int8)
                q2_rel = np.full(83, -1, dtype=np.int8)
                for c_i in range(83):
                    if c2_rel[c_i] != -1:
                        q2_rel[int(c2_rel[c_i])] = c_i
                sub_cands = nb.solve_panel(row[3:], trie_cascade, slots, 4000, c2_rel, q2_rel, False, True, True, top_n=1)
                for sc, btxt, bc2, bq2 in sub_cands:
                    inv = invert_bijection_back(bc2, bq2, p_slots, row[:3], slots)
                    if inv is not None:
                        cands.append((sc, f'{ch}. {btxt}', inv[0], inv[1]))
            cands.sort(key=lambda x: x[0], reverse=True)
            cands = cands[:3]
        else:
            cands = nb.solve_panel(
                ct_dict[n], trie_cascade, slots, 4000, c2, q2, hdr_kind == 'digit', True, True, top_n=3
            )
        for _, txt, nc2, nq2 in cands:
            nd = dict(decoded)
            nd[n] = txt
            res = _rec(nd, nc2, nq2, rest)
            if res is not None:
                return res
        return None

    return _rec({seed_name: seed_txt}, c2q, q2c, [n for n in ct_dict if n != seed_name])


def attack_dataset(name, ct_dict, true_pt, true_deck, trie, trie_cascade, slots, rescorer):
    print(f'\n================ 0-CRIB HYBRID ATTACK: {name} ================')
    names = list(ct_dict.keys())
    shared_hdr = has_shared_numbered_header(ct_dict)
    if shared_hdr:
        print('  [CT detector] Distinct c[0] + shared c[1:3] -> trying body search from pos 3 (with pos 0 fallback)')
    total_rep = lambda r: len(r) - len(set(r))
    early_rep = lambda r: len(r[:35]) - len(set(r[:35]))
    t0 = time.time()

    header_specs = [('digit', '1234567890'), ('upper', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')]

    def make_verify(n, others, offset):
        def verify_cand(cand):
            _, txt, c2, q2 = cand
            if float(rescorer.score_prefixes([txt])[0]) / len(txt) < -2.3:
                return False
            if offset == 3:
                for hdr_kind, chars in header_specs:
                    for ch in chars:
                        inv = invert_bijection_back(
                            c2, q2, (nb.INV_ALPH[ch], nb.INV_ALPH['.'], nb.INV_ALPH[' ']), ct_dict[n][:3], slots
                        )
                        if inv is None:
                            continue
                        c20, q20 = inv
                        if try_full_cascade(n, f'{ch}. {txt}', c20, q20, ct_dict, trie_cascade, slots, hdr_kind) is not None:
                            return True
                return False
            best_o = max(others, key=lambda m: sum(c2[c] != -1 for c in ct_dict[m]) / len(ct_dict[m]))
            return bool(nb.solve_panel(ct_dict[best_o], trie_cascade, slots, 3000, c2, q2, False, True, True, top_n=1))
        return verify_cand

    def finalize_cand(n, dt, cand, tag, offset):
        _, txt, c2, q2 = cand
        if offset == 3:
            for hdr_kind, chars in header_specs:
                for ch in chars:
                    inv = invert_bijection_back(
                        c2, q2, (nb.INV_ALPH[ch], nb.INV_ALPH['.'], nb.INV_ALPH[' ']), ct_dict[n][:3], slots
                    )
                    if inv is None:
                        continue
                    c20, q20 = inv
                    cas = try_full_cascade(n, f'{ch}. {txt}', c20, q20, ct_dict, trie_cascade, slots, hdr_kind)
                    if cas is not None:
                        print(f'  [{tag}] {n} ({dt:.2f}s): pinned={int((c20 != -1).sum())}/83 | {ch}. {txt}')
                        return (n, cas)
            return None
        cas = try_full_cascade(n, txt, c2, q2, ct_dict, trie_cascade, slots, None)
        if cas is not None:
            print(f'  [{tag}] {n} ({dt:.2f}s): pinned={int((c2 != -1).sum())}/83 | {txt}')
            return (n, cas)
        return None

    result = None
    for offset in ([3, 0] if shared_hdr else [0]):
        if offset == 0 and shared_hdr:
            print('  [fallback] No verified header inversion from pos 3 -> retrying from pos 0')
        panel_order = sorted(
            names,
            key=lambda n: (early_rep(ct_dict[n][offset:]), total_rep(ct_dict[n][offset:])),
            reverse=True,
        )
        # Pass 1: fast Numba + partial-safe GPT-2 beam on panels with early repeats (reps[0] <= 12)
        for n in panel_order:
            sub_row = ct_dict[n][offset:]
            seen_s = set()
            reps = [i for i, c in enumerate(sub_row) if (c in seen_s) or seen_s.add(c)]
            if not reps or reps[0] > 12:
                continue
            ts = time.time()
            others = [m for m in names if m != n]
            cands = solve_panel_hybrid(sub_row, trie, slots, rescorer, verify_fn=make_verify(n, others, offset))
            dt = time.time() - ts
            if not cands:
                print(f'  [pass1] {n}: 0 verified survivors ({dt:.2f}s)')
                continue
            result = finalize_cand(n, dt, cands[0], 'pass1', offset)
            if result is not None:
                break

        # Pass 2: GPT-2 token-beam bridge on panels with an ultra-early repeat (reps[0] <= 4, reps[1] <= 14)
        if result is None:
            for n in panel_order:
                sub_row = ct_dict[n][offset:]
                seen_s = set()
                reps = [i for i, c in enumerate(sub_row) if (c in seen_s) or seen_s.add(c)]
                if len(reps) < 5 or reps[0] > 4 or reps[1] > 14:
                    continue
                ts = time.time()
                others = [m for m in names if m != n]
                cands = solve_panel_bridge(sub_row, trie, slots, rescorer, verify_fn=make_verify(n, others, offset))
                dt = time.time() - ts
                if not cands:
                    print(f'  [pass2-bridge] {n}: 0 verified survivors ({dt:.2f}s)')
                    continue
                result = finalize_cand(n, dt, cands[0], 'pass2-bridge', offset)
                if result is not None:
                    break
        if result is not None:
            break

    if result is None:
        raise RuntimeError(f'0-crib hybrid attack failed on {name}')

    seed_name, (decoded, c2q, q2c) = result
    for n in names:
        if n != seed_name:
            print(f'  [cascade] {n}: exact={decoded[n] == true_pt[n]} | {decoded[n]}')

    elapsed = time.time() - t0
    rec_deck = nb.complete_bijection(q2c)
    total_chars = sum(len(true_pt[n]) for n in names)
    exact_chars = sum(a == b for n in names for a, b in zip(decoded[n], true_pt[n]))
    exact_panels = sum(decoded[n] == true_pt[n] for n in names)
    deck_matches = sum(a == b for a, b in zip(rec_deck, true_deck))

    print(f'  True D0 SHA-256     : {hashlib.sha256(bytes(true_deck)).hexdigest()}')
    print(f'  Recovered D0 SHA-256: {hashlib.sha256(bytes(rec_deck)).hexdigest()}')
    print(
        f'  ==> RESULT ({name}) in {elapsed:.2f}s: {exact_panels}/{len(names)} panels exact '
        f'({exact_chars}/{total_chars} chars), D0={deck_matches}/83 (100% exact={rec_deck == true_deck})'
    )
    assert exact_panels == len(names) and exact_chars == total_chars and rec_deck == true_deck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', choices=['all', 'unseen', 'recipe', 'noita'], default='all')
    args = ap.parse_args()

    t0 = time.time()
    slots = nb.build_slot_tables()
    trie, n1 = nb.build_word_trie(50000)
    trie_cascade, n2 = nb.build_word_trie(150000)
    print(f'Built wordfreq tries ({n1} pass1, {n2} cascade) in {time.time() - t0:.2f}s')

    t_jit = time.time()
    _ = nb.solve_panel([0, 1, 2], trie, slots, beam_width=10)
    print(f'Numba JIT ready in {time.time() - t_jit:.2f}s')

    rescorer = GPT2Rescorer('gpt2')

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
    recipe = {
        'M1': '1. Preheat the oven to two hundred degrees celsius, making sure not to burn yourself.',
        'M2': '2. Halve one kilogram of ripe tomatoes, making sure not to cut yourself.',
        'M3': '3. Chop two onions and peel six garlic cloves, making sure not to cry.',
        'M4': '4. Toss everything with olive oil, salt and pepper, making sure not to add too much.',
        'M5': '5. Roast for thirty five minutes until caramelised.',
        'M6': '6. Transfer to a pot with five hundred milliliters of vegetable stock, making sure the liquid covers the ingredients.',
        'M7': '7. Simmer for ten minutes with fresh basil, making sure the flavors meld.',
        'M8': '8. Blend until silky smooth and stir in one hundred milliliters of cream, making sure to have a tasty result.',
        'M9': '9. When the soup is ready, serve it hot in warm bowls with fresh basil, parmesan and crusty sourdough bread so your god can enjoy the meal.',
    }
    noita = {
        'E1': '1. What is more valuable gold or the knowledge to make gold? The knowledge to make gold, of course.',
        'W1': '2. What is more valuable life or the knowledge to create life? The knowledge to create life, of course.',
        'E2': '3. What is more valuable happiness or the knowledge to create happiness? The knowledge to create happiness, of course.',
        'W2': '4. If gold has no value, why do seek it? We seek it, so our God can use the riches to gain knowledge. ',
        'E3': '5. If our lives have no value, why do we live? We live to serve our God, so that our God may gain knowledge through our lives and deaths.',
        'W3': '6. If happiness has no value, why do we exist? We exist to serve our God, may our God use our empty lives to gain knowledge.',
        'E4': '7. If our God has no eyes, how can our God see? We must give our eyes to our God, so that our God can see what is true.',
        'W4': '8. If our God has no hands, how can our God feel? We must give our hands to our God, so that our God can feel the truth.',
        'E5': '9. If our God has no ears, how can our God hear? We must give our ears to our God, so that our God hear the truth.',
    }

    d = random.Random(20261220).sample(range(83), 83)
    datasets = {
        'unseen': ('unseen (random D0)', unseen),
        'recipe': ('recipe (1..9, random D0)', recipe),
        'noita': ('Noita Eyes (random D0)', noita),
    }

    to_run = ['unseen', 'recipe', 'noita'] if args.dataset == 'all' else [args.dataset]
    for ds in to_run:
        label, pts = datasets[ds]
        ct = {k: nb.encrypt(v, d) for k, v in pts.items()}
        total_syms = sum(len(v) for v in ct.values())
        print(f'\n=== Generated Ciphertexts: {label} (len={total_syms} symbols) ===')
        for k, v in ct.items():
            print(f'  {k} (len={len(v):3d}): {v}')
        attack_dataset(label, ct, pts, d, trie, trie_cascade, slots, rescorer)


if __name__ == '__main__':
    main()
