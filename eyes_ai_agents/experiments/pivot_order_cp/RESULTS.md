# Known-chart common-reset initial-deck recovery passes four controls

The sparse direct-position formulation recovers the original thirteen-card
initial deck on all four fresh sources646000..646003. The first frozen
train witness decodes all363 reserved input codes exactly on each source,
1452 of1452 total, without refitting. Native solve times are0.614,3.226,
0.699,2.495 seconds. This calibrates supplied-chart/common-reset initial-
order recovery on this source distribution; it is not blind arbitrary-
chart recovery, an actual Eyes key, plaintext meaning or a decryption.
N644/N645's failed DFS gates are unchanged.

## Model and inference

Thirteen distinct cards, pivot position0, arbitrary supplied shared chart
of78 unordered identity pairs plus5 static auxiliary eyes. A pair input
selects any i<j in1..12, emits the pair, and updates0<-i,i<-j,j<-0.
Auxiliary inputs leave cards unchanged. All panels share one unknown
initial deck. All66 pair heads and5 auxiliary inputs are permitted; no
language, plaintext ties, small alphabet, or initial-deck hint is supplied.
The shared-reset premise is a hypothesis, not an established Eyes fact.

The model uses initial card-position variables q[card] forming a permutation
of0..12. Every observed pair has positive positions; min/max give the two
heads. A reified comparison determines which card becomes pivot. The
other card moves to the lower head; the old pivot moves to the higher
head. After the first pair, only the previous pair's two identities can
be pivot, so all other unchanged position variables are reused. Each
state keeps an all-different constraint. The resulting models have4362
to4472 variables and9317 to9553 constraints. They pass model validation.

OR-Tools9.15.6755, one worker, seed646, first witness only,60 native
seconds per trial. The first three controls solve in presolve (zero
branches/conflicts); the fourth reports204 branches and zero conflicts.
There are no timeouts, retries, cap changes or witness reselections.

## Freeze, split, and independent checks

The unchanged pinned N644 source generator uses fresh seeds, random
pair/auxiliary labels and a random common initial deck, with iid71-code
input words. Panel lengths equal the full nine-panel target (1036 cells).
Training E1,W1,E2,E4,W4,E5 contains673 cells. The remaining W2,E3,W3
contains363 reserved cells. The first recovered initial deck is frozen
before decoding the reserve. It matches the generating deck in all four
trials. All2692 train and1452 reserve input codes match exactly.

This is source-model calibration with a supplied chart, not a language
recovery test. All target data was historically exposed; only lengths
were used here, and actual_fits remains0. Coordinates are raw zero-based,
header-inclusive and half-open. No target prediction or actual chart
compatibility is claimed.

Preflight reuses the84 exposed N645 tiny cases. An independent audit
imports neither producer nor source generator; it uses the pinned prior
independent physical auditor. It exhausts4200 initial decks at sizes3..5
and confirms29 positive and55 negative native decisions. It independently
regenerates4144 source outputs through identity-to-position updates,
checks exact source/input/key hashes, and independently decodes all train
and reserve outputs using each recovered key. The recovered-key hashes
are recorded in audit.json. Large solver search trees are not independently
replayed; the positive key claims rest on full independent physical replay.

The useful next test is a separately registered ciphertext-only search
over a justified fixed chart family with this calibrated engine. A chart
search needs its own selection budget and controls. This result alone
does not identify the historical mechanism, key, plaintext or language.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_order_cp/run.py
uv.exe run --no-project python -B experiments/pivot_order_cp/audit.py
```

Exact corpus, source-generator, tiny-case receipt, plan and producer hashes
are in result.json, with per-source input/key hashes. Receipt SHA256:
cb7b69b170ff083a469679cf8c2aa544e8ca8ad6130b815d701787b695c14e45.
Independent audit SHA256:
f8e4bce401ec2eac725a9f50c0369fabe6f92efe2e4fde1be8da4305670c191c.
