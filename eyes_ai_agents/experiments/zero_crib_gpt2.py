"""0-crib (ciphertext-only) attack on arbitrary random D0 in S_83 using GPT-2.

Eliminates D0 via lazy partial-bijection binding (c_{m,t} = D0[I_{m,t}[p_{m,t}]])
and runs character-bucketed token beam search with pretrained `gpt2` on GPU.

Because GPT-2 BPE natively models arbitrary English prose, numbers (200, 500, 35),
leading list prefixes (1., 2., ...), capitalized proper nouns (Parmesan, God),
and rare/British spellings (caramelised, sourdough), no hand-crafted FSM or
dictionary is required.

Run:
  uv run --offline --no-project --python 3.12 --with "torch==2.6.0+cu124" --with transformers python -B experiments/zero_crib_gpt2.py
"""
import argparse
import hashlib
import heapq
import operator
import random
import string
import time

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

# Exact plaintext alphabet and right-action shuffle rule from amon_replay.py
ALPH = dict(enumerate(string.ascii_lowercase[::-1]))
ALPH.update({26: '.', 27: ',', 28: ' ', 33: '?'})
ALPH.update(enumerate(string.ascii_uppercase + string.digits, 47))
INV_ALPH = {v: k for k, v in ALPH.items()}

STEP_FN = {}
INV_STEP_FN = {}
for _p in ALPH:
    _mp = [0] * 83
    _inv = [0] * 83
    for _x in range(83):
        _y = _p if _x == 82 else _x + (_x >= _p)
        _nx = (2 * _y + 1) % 83
        _mp[_nx] = _x
        _inv[_x] = _nx
    STEP_FN[_p] = operator.itemgetter(*_mp)
    INV_STEP_FN[_p] = operator.itemgetter(*_inv)


def invert_bijection_back(c2q_after, q2c_after, prefix_slots, prefix_ct):
    """Given partial bijection (c2q, q2c) at offset len(prefix_slots), invert back to D0.

    Returns (c2q_0, q2c_0) if consistent with prefix_ct, else None.
    """
    # Track where initial slot indices 0..82 land at offset k = len(prefix_slots)
    dk = tuple(range(83))
    emitted_q = []
    for p in prefix_slots:
        emitted_q.append(dk[p])
        dk = STEP_FN[p](dk)
    # At offset k, slot j holds initial card dk[j].
    # So initial card q0 = dk[j] has c2q_after^{-1} mapping c -> j => D0[dk[j]] = c!
    c2q0 = [-1] * 83
    q2c0 = [-1] * 83
    for c, j in enumerate(c2q_after):
        if j != -1:
            q0 = dk[j]
            c2q0[c] = q0
            q2c0[q0] = c
    # Check & bind prefix_ct against emitted_q
    for c, q0 in zip(prefix_ct, emitted_q):
        if (c2q0[c] != -1 and c2q0[c] != q0) or (q2c0[q0] != -1 and q2c0[q0] != c):
            return None
        c2q0[c] = q0
        q2c0[q0] = c
    return tuple(c2q0), tuple(q2c0)


def encrypt(text: str, deck: list[int]) -> list[int]:
    d = list(deck)
    out = []
    for ch in text:
        p = INV_ALPH[ch]
        out.append(d[p])
        d.insert(p, d.pop())
        d[::2], d[1::2] = d[41:], d[:41]
    return out


class GPT2Scorer:
    def __init__(self, model_name: str = 'gpt2'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        dtype = torch.float16 if self.device.type == 'cuda' else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype).to(self.device)
        self.model.eval()
        self.bos_id = self.tokenizer.bos_token_id
        self.vocab_size = self.model.config.vocab_size

        # Pre-filter vocabulary to tokens made strictly of characters in ALPH
        self.tok_slots: dict[int, tuple[int, ...]] = {}
        self.tok_str: dict[int, str] = {}
        valid_ids = []
        by_first: list[list[int]] = [[] for _ in range(83)]

        for tid in range(self.vocab_size):
            if tid == self.bos_id:
                continue
            s = self.tokenizer.decode([tid], clean_up_tokenization_spaces=False)
            if not s or not all(ch in INV_ALPH for ch in s):
                continue
            slots = tuple(INV_ALPH[ch] for ch in s)
            self.tok_slots[tid] = slots
            self.tok_str[tid] = s
            valid_ids.append(tid)
            by_first[slots[0]].append(tid)

        self.valid_mask = torch.full((self.vocab_size,), float('-inf'), device=self.device, dtype=torch.float32)
        self.valid_mask[valid_ids] = 0.0
        self.by_first_tensors = [
            torch.tensor(lst, device=self.device, dtype=torch.long) if lst else None
            for lst in by_first
        ]
        print(f'Loaded {model_name} on {self.device} ({dtype}), {len(valid_ids)}/{self.vocab_size} valid ALPH tokens')

    @torch.inference_mode()
    def next_token_logprobs(self, seqs: list[tuple[int, ...]], batch_size: int = 64) -> torch.Tensor:
        """Return masked log_probs [N, vocab_size] on GPU, left-padded per batch."""
        n = len(seqs)
        out = torch.empty((n, self.vocab_size), device=self.device, dtype=torch.float32)
        for b0 in range(0, n, batch_size):
            batch = seqs[b0 : b0 + batch_size]
            max_len = max(len(s) for s in batch)
            inp_cpu = torch.full((len(batch), max_len), self.bos_id, dtype=torch.long)
            attn_cpu = torch.zeros((len(batch), max_len), dtype=torch.long)
            for i, s in enumerate(batch):
                L = len(s)
                inp_cpu[i, max_len - L :] = torch.tensor(s, dtype=torch.long)
                attn_cpu[i, max_len - L :] = 1
            inp = inp_cpu.to(self.device, non_blocking=True)
            attn = attn_cpu.to(self.device, non_blocking=True)
            logits = self.model(input_ids=inp, attention_mask=attn, use_cache=False).logits[:, -1, :].float()
            out[b0 : b0 + len(batch)] = F.log_softmax(logits + self.valid_mask, dim=-1)
        return out


def advance_token(deck: bytes, c2q: bytes, q2c: bytes, row, t, slots):
    """Simulate a multi-char token through compact 83-byte (deck, c2q, q2c)."""
    dk = deck
    nc2 = None
    nq2 = None
    for k, p in enumerate(slots):
        c = row[t + k]
        q = dk[p]
        cur_q = nc2[c] if nc2 is not None else c2q[c]
        cur_c = nq2[q] if nq2 is not None else q2c[q]
        if (cur_q != 255 and cur_q != q) or (cur_c != 255 and cur_c != c):
            return None
        if cur_q == 255:
            if nc2 is None:
                nc2 = bytearray(c2q)
                nq2 = bytearray(q2c)
            nc2[c] = q
            nq2[q] = c
        dk = bytes(STEP_FN[p](dk))
    return dk, (bytes(nc2) if nc2 is not None else c2q), (bytes(nq2) if nq2 is not None else q2c)


def solve_panel_gpt2(
    scorer: GPT2Scorer,
    row: list[int],
    beam_width: int = 384,
    k_unseen: int = 64,
    k_forced: int = 48,
    c2q_init=None,
    q2c_init=None,
    top_n: int = 3,
):
    L = len(row)
    id_deck = bytes(range(83))
    c2q0 = bytes(255 if x == -1 else x for x in c2q_init) if c2q_init is not None else bytes([255] * 83)
    q2c0 = bytes(255 if x == -1 else x for x in q2c_init) if q2c_init is not None else bytes([255] * 83)

    buckets: list[list] = [[] for _ in range(L + 1)]
    buckets[0].append((0.0, (scorer.bos_id,), id_deck, c2q0, q2c0))

    for t in range(L):
        states = buckets[t]
        if not states:
            continue
        if len(states) > beam_width:
            states = heapq.nlargest(beam_width, states, key=lambda x: x[0])
        else:
            states.sort(key=lambda x: x[0], reverse=True)
        buckets[t] = []

        seqs = [st[1] for st in states]
        logp = scorer.next_token_logprobs(seqs)
        c_now = row[t]
        touched = set()

        unseen_idx = [i for i, st in enumerate(states) if st[3][c_now] == 255]
        if unseen_idx:
            ku = 160 if t == 0 else k_unseen
            u_tensor = torch.tensor(unseen_idx, device=scorer.device, dtype=torch.long)
            vals, tids = torch.topk(logp[u_tensor], k=ku, dim=-1)
            vals_cpu = vals.tolist()
            tids_cpu = tids.tolist()
            for row_i, st_i in enumerate(unseen_idx):
                sc, tok_ids, dk, c2q, q2c = states[st_i]
                for lp, tid in zip(vals_cpu[row_i], tids_cpu[row_i]):
                    if lp < -30.0:
                        break
                    if len(tok_ids) >= 3 and tok_ids[-1] == tid and tok_ids[-2] == tid:
                        continue
                    slots = scorer.tok_slots[tid]
                    d = len(slots)
                    if t + d > L:
                        continue
                    adv = advance_token(dk, c2q, q2c, row, t, slots)
                    if adv is not None:
                        buckets[t + d].append((sc + lp, tok_ids + (tid,), adv[0], adv[1], adv[2]))
                        touched.add(t + d)

        forced_idx = [i for i, st in enumerate(states) if st[3][c_now] != 255]
        for st_i in forced_idx:
            sc, tok_ids, dk, c2q, q2c = states[st_i]
            p0 = dk.index(c2q[c_now])
            cand_tids = scorer.by_first_tensors[p0]
            if cand_tids is None:
                continue
            sub_lp = logp[st_i, cand_tids]
            k = min(k_forced, len(cand_tids))
            vals, loc = torch.topk(sub_lp, k=k)
            for lp, li in zip(vals.tolist(), loc.tolist()):
                if lp < -30.0:
                    break
                tid = int(cand_tids[li].item())
                if len(tok_ids) >= 3 and tok_ids[-1] == tid and tok_ids[-2] == tid:
                    continue
                slots = scorer.tok_slots[tid]
                d = len(slots)
                if t + d > L:
                    continue
                adv = advance_token(dk, c2q, q2c, row, t, slots)
                if adv is not None:
                    buckets[t + d].append((sc + lp, tok_ids + (tid,), adv[0], adv[1], adv[2]))
                    touched.add(t + d)

        # Immediately cap touched future buckets so RAM stays bounded (< 10 MB!)
        cap = beam_width * 2
        for td in touched:
            if len(buckets[td]) > cap:
                buckets[td] = heapq.nlargest(beam_width, buckets[td], key=lambda x: x[0])

    final = buckets[L]
    if not final:
        return []
    final.sort(key=lambda x: x[0], reverse=True)
    out = []
    for sc, tok_ids, _, c2q, q2c in final[:top_n]:
        txt = ''.join(scorer.tok_str[tid] for tid in tok_ids[1:])
        c2q_t = tuple(-1 if x == 255 else x for x in c2q)
        q2c_t = tuple(-1 if x == 255 else x for x in q2c)
        out.append((sc, txt, c2q_t, q2c_t))
    return out


def complete_bijection(q2c: tuple[int, ...]) -> list[int]:
    deck = list(q2c)
    missing_q = [i for i, v in enumerate(deck) if v == -1]
    if len(missing_q) == 1:
        deck[missing_q[0]] = (set(range(83)) - (set(deck) - {-1})).pop()
    return deck


def has_shared_numbered_header(ct_dict: dict[str, list[int]]) -> bool:
    """Pure ciphertext check: all panels have distinct c[0] and identical c[1:3]."""
    rows = list(ct_dict.values())
    if len(rows) < 2 or any(len(r) < 4 for r in rows):
        return False
    c0s = [r[0] for r in rows]
    c12s = {(r[1], r[2]) for r in rows}
    return len(set(c0s)) == len(rows) and len(c12s) == 1


def zero_crib_gpt2_attack(scorer: GPT2Scorer, ct_dict, true_pt, true_deck, beam_width=512):
    names = list(ct_dict.keys())
    shared_hdr = has_shared_numbered_header(ct_dict)
    if shared_hdr:
        print('  [CT detector] All panels share c[1:3] after distinct c[0] -> starting body search at pos 3 + backward inversion to D0!')
    total_rep = lambda r: len(r) - len(set(r))
    panel_order = sorted(names, key=lambda n: total_rep(ct_dict[n][3:] if shared_hdr else ct_dict[n]), reverse=True)
    t0 = time.time()

    seed = None
    for n in panel_order:
        ts = time.time()
        sub_row = ct_dict[n][3:] if shared_hdr else ct_dict[n]
        cands = solve_panel_gpt2(scorer, sub_row, beam_width=beam_width, top_n=5)
        dt = time.time() - ts
        if not cands:
            print(f'  [0-crib] {n}: 0 survivors ({dt:.2f}s)')
            continue
        others = [m for m in names if m != n]
        for sc, txt, c2q_sub, q2c_sub in cands:
            # Reject gibberish immediately by average GPT-2 log-prob per char
            if sc / len(sub_row) < -2.2:
                continue
            if shared_hdr:
                # Invert 3 steps backwards from pos 3 -> D0 for each candidate digit '0'..'9' + '. '
                found_d0 = None
                for digit in '1234567890':
                    inv = invert_bijection_back(
                        c2q_sub, q2c_sub,
                        (INV_ALPH[digit], INV_ALPH['.'], INV_ALPH[' ']),
                        ct_dict[n][:3],
                    )
                    if inv is None:
                        continue
                    c2q0, q2c0 = inv
                    best_other = max(others, key=lambda m: sum(c2q0[c] != -1 for c in ct_dict[m]) / len(ct_dict[m]))
                    probe = solve_panel_gpt2(scorer, ct_dict[best_other], beam_width=64, c2q_init=c2q0, q2c_init=q2c0, top_n=1)
                    if probe and probe[0][0] / len(ct_dict[best_other]) > -2.4:
                        found_d0 = (f'{digit}. {txt}', c2q0, q2c0)
                        break
                if found_d0 is not None:
                    full_txt, c2q0, q2c0 = found_d0
                    print(f'  [0-crib] {n} ({dt:.2f}s, lp/ch={sc/len(sub_row):.2f}): pinned={sum(x != -1 for x in c2q0)}/83 | {full_txt}')
                    seed = (n, full_txt, c2q0, q2c0)
                    break
            else:
                best_other = max(others, key=lambda m: sum(c2q_sub[c] != -1 for c in ct_dict[m]) / len(ct_dict[m]))
                probe = solve_panel_gpt2(scorer, ct_dict[best_other], beam_width=64, c2q_init=c2q_sub, q2c_init=q2c_sub, top_n=1)
                if probe and probe[0][0] / len(ct_dict[best_other]) > -2.4:
                    print(f'  [0-crib] {n} ({dt:.2f}s, lp/ch={sc/len(sub_row):.2f}): pinned={sum(x != -1 for x in c2q_sub)}/83 | {txt}')
                    seed = (n, txt, c2q_sub, q2c_sub)
                    break
        if seed is not None:
            break
        print(f'  [0-crib] {n}: no verified English lock ({dt:.2f}s, best lp/ch={cands[0][0]/len(sub_row):.2f}) | {cands[0][1][:65]!r}')

    if seed is None:
        raise RuntimeError('0-crib GPT-2 attack failed to lock onto any panel')

    seed_name, seed_txt, c2q, q2c = seed
    decoded = {seed_name: seed_txt}
    rem = [n for n in names if n != seed_name]
    while rem:
        rem.sort(key=lambda n: sum(c2q[c] != -1 for c in ct_dict[n]) / len(ct_dict[n]), reverse=True)
        n = rem.pop(0)
        cands = solve_panel_gpt2(scorer, ct_dict[n], beam_width=96, c2q_init=c2q, q2c_init=q2c, top_n=1)
        if not cands:
            raise RuntimeError(f'Cascade failed on {n}')
        _, txt, c2q, q2c = cands[0]
        decoded[n] = txt
        print(f'  [cascade] {n}: exact={txt == true_pt[n]} pinned={sum(x != -1 for x in c2q)}/83 | {txt}')

    elapsed = time.time() - t0
    rec_deck = complete_bijection(q2c)
    total_chars = sum(len(true_pt[n]) for n in names)
    exact_chars = sum(a == b for n in names for a, b in zip(decoded[n], true_pt[n]))
    exact_panels = sum(decoded[n] == true_pt[n] for n in names)
    deck_matches = sum(a == b for a, b in zip(rec_deck, true_deck))

    print(f'  True D0 SHA-256     : {hashlib.sha256(bytes(true_deck)).hexdigest()}')
    print(f'  Recovered D0 SHA-256: {hashlib.sha256(bytes(rec_deck)).hexdigest()}')
    print(
        f'  ==> 0-CRIB GPT-2 RESULT in {elapsed:.2f}s: {exact_panels}/{len(names)} panels exact '
        f'({exact_chars}/{total_chars} chars), D0={deck_matches}/83 (100% exact={rec_deck == true_deck})'
    )
    assert exact_panels == len(names) and exact_chars == total_chars and rec_deck == true_deck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='gpt2')
    ap.add_argument('--beam', type=int, default=512)
    ap.add_argument('--dataset', choices=['unseen', 'recipe'], default='unseen')
    args = ap.parse_args()

    scorer = GPT2Scorer(args.model)

    if args.dataset == 'unseen':
        msgs = {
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
    else:
        msgs = {
            'M1': '1. Preheat the oven to 200 degrees celsius.',
            'M2': '2. Halve 1 kg of ripe tomatoes.',
            'M3': '3. Chop two onions and peel six garlic cloves.',
            'M4': '4. Toss everything with olive oil, salt and pepper.',
            'M5': '5. Roast for 35 minutes until caramelised.',
            'M6': '6. Transfer to a pot with 500 ml of vegetable stock.',
            'M7': '7. Simmer for 10 minutes with fresh basil.',
            'M8': '8. Blend until silky smooth and stir in 100 ml of cream.',
            'M9': '9. When the soup is ready, serve it hot in warm bowls with fresh basil, Parmesan and crusty sourdough bread so your god can enjoy the meal.',
        }

    d_rand = random.Random(987654321).sample(range(83), 83)
    ct = {k: encrypt(v, d_rand) for k, v in msgs.items()}

    print(f'\n=== 0-CRIB GPT-2 ATTACK ({args.dataset}, random D0, beam={args.beam}) ===')
    zero_crib_gpt2_attack(scorer, ct, msgs, d_rand, beam_width=args.beam)


if __name__ == '__main__':
    main()
