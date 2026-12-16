# N58 — normalized variable-length token decoding and limits

This is a model-conditional experiment, not an identified Eyes encoding.

## Generative semantics

An unknown permutation Kmaps each of83raw symbols to a distinct inventory token,
which emits one or two English letters. The inventory is26singletons,26doubled
letters, and31other bigrams fixed by Holmes training counts. Nothing is inferred
about a historical inventory merely by freezing these strings.

For decoded character context h(length0..3), let

```text
w_h(s) = product_j P_LM(s[j] | last3(h + s[:j]))
Z_h    = sum_(u in inventory) w_h(u).
```

At panel start, P(rawc|h)=w_h(K(c))/Z_h. Otherwise, with previous raw symbol b,

```text
P(rawc | h,b,K) = 0                              if c=b
                 w_h(K(c))/(Z_h-w_h(K(b)))       otherwise.
```

Because the key is a permutation, summing over legal raw outputs equals1.
Every singleton letter is available with positive probability under the smoothed
language model, so the denominator stays positive even after deleting one token.
This is a normalized RAWTOKENlanguage, not an ordinary character language with
an unnormalized variable-length plaintext score. The number of raw tokens is
conditioned on the documented panel length; there is no fitted stopping rule.

The previous token's weight must be recomputed under the CURRENTcharacter
history. It is not the weight when that token was previously emitted. The
normalizer therefore changes under a key move even when the current decoded
token is unchanged. A shortcut using only decoded-character quadgrams or a
key-independent no-repeat divisor would be the wrong model.

For a fixed key, the full raw observation determines its token and plaintext
strings exactly. This is reversible decoding of that ciphertext; it does NOT
make plaintext encoding uniquely tokenized. Several tokenizations can represent
the same text, and the construction chooses among tokens probabilistically.

## Exact finite context and cache locality

The character history space has1+26+26^2+26^3=18279states. Tables store each
inventory token's language weight and the normalizer for83previous-token choices
plus the start sentinel. The18279*84=1535436normalizers can all be checked.

Each token emits at least one letter. Its probability therefore depends on no
more than the previous THREEraw tokens, plus the current token. Changing a raw
label's token assignment at position tcan affect score cells only in[t:t+4),
clipped to that panel. Swapping two labels updates the union of these intervals
at every occurrence, deduplicated. Longer emitted tokens may reduce the true
influence range, but do not enlarge it. Panel joins must never create a window.

All trials update the actual inventory permutation, recompute the affected
token probabilities including history/previous-token denominators, and either
commit both cache and key or restore the old key. The frozen highest training
likelihood state is copied separately from the final current state.

## Independent prose calibration tokenization

For prose fixtures, a dynamic program tokenizes a source lookahead with a
no-adjacent-identical-token restriction, preferring two-character tokens only
when the suffix remains segmentable. Its first nraw tokens define the panel;
the source pointer advances by their ACTUALemitted character lengths.

Singleton and doubled-letter tokens suffice to encode every repeated-letter
run without repeating a token. Alternate blocks of lengths1and2: a run of
length3kcan start with1and end with2;3k+1can start/end with1;3k+2can start/end
with2. At a letter change, adjacent singleton/double tokens cannot be identical.
Thus any finite text has a legal tokenization. The2ncharacter lookahead contains
at least nraw tokens, since no token emits more than two characters. Truncating
to ndoes not invalidate a prefix. Restart the previous-token constraint at
the next panel, preserving contiguous source characters without a forced join.

The prose tokenizer is NOTthe generative token LM. Its fixtures test a
cross-author construction, whereas the other two positives sample the specified
token LMexactly. Synthetic calibration success would not show that real Noita
plaintext comes from that source or uses this dictionary.

## Important restrictive inventory consequence (before fit outcomes)

The baseline establishes that all83raw labels occur in the canonical corpus.
Under a BIJECTIVE83token dictionary, each of its83tokens must consequently
appear in the fully decoded plaintext. In this inventory, that requires ALL26
doubled letters, including qq,jjandxx, somewhere in the nine panels.

This is not an observation of plaintext, a probabilistic exclusion of English,
or proof that arbitrary variable-length dictionaries cannot work. It is a
restriction of this particular predeclared inventory. The doubling inventory
was chosen to guarantee no-repeat prose encodability, not from authenticated
construction evidence. Synthetic text may fail to visit many rare tokens; a
high observed-token recovery rate does not independently recover unseen entries
or prove full-target support is equally easy. Matched actual controls preserve
the complete named-symbol counts and hence the same rare-token obligation.

Do not replace rare inventory strings after seeing target outputs or call a
control rank a meaningful decoded message. A different inventory/homophonic
dictionary would be a separate hypothesis, not an improvement to N58's result.

## Coordinates and success boundaries

Ciphertext positions remain zero-based/header-inclusive and half-open. For a
decoded token sequence, character boundary B_0=0and
B_(t+1)=B_t+length(K(c_t)). Ciphertext[t:u)therefore maps to plaintext character
interval[B_t:B_u), explicitly converted. A token IDaccuracy is not character
accuracy under mismatched candidate token lengths; no silent realignment is
permitted.

The key cost is log2(83!)about413.899bits, before inventory/language/model and
selection costs. Rare/unobserved tokens can leave many key permutations tied.
Exact mechanical replay, synthetic recovery, or a high language score alone
does not establish meaningful plaintext or the historical mechanism. The full
solving objective and independent distinguishing evidence remain required.
