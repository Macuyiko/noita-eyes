# Conditional fixed-top reduction and control covariance

This proves a statement about the specified model, not Noita's construction.
Let C be the common initial deck, u=C[0], and label a physical slot r by its
initial card C[r]. The top slot therefore has label u. Processing first raw
symbol h as an IV swaps slots u and h, including the allowed identity if h=u.
Every body selector avoids slot u. Its letter is F(C[r]) with
F(x)=H(C^-1(x)); F(u) is never used. Body swapping cannot emit the current top,
so adjacent ciphertext symbols necessarily differ after the first raw symbol.

Immediately after the IV, card h is in slot u, card u is in slot h, and all
other cards are in their initial labelled slots. Transpose the slot LABELS u,h.
In the relabelled state, every card is in the slot with its own name and the
fixed top/pivot label is h. This is precisely the normalized N173base state.
All subsequent swaps commute with that relabelling. If its base carrier is b,
the physical initial-card carrier is tau_(u,h)(b). Since b!=h, that carrier is
h when b==u and b otherwise. It never equals u, also when h=u. Induction through
every emission/swap proves the formula for all lengths, orders and alphabets.

For a given u, arbitrary C can therefore be represented by any canonical deck
beginning with u, with H(r)=F(C[r]). Order of the remaining82cards and H change
together without changing decoding. They are not separately identified. The
normalized key is u plus82active letter entries, with cost log2(83)+82log2(A)
bits before complete model/resource/selection specification. F[u] is explicitly
null in key hashes. Homophonic carrier choices remain encryption randomness.

Every nonrepeat observed stream admits body selectors for every u: replay its
actual card positions after the IV. This gives compatibility, never language
or historical evidence. A decoder must predict meaningful text independently;
the mathematical reduction does not assert that this model is the cipher.

For controls, base carrier counts B have B(h)=0 in each panel. Conditional
counts at fixed u!=h are B'(u)=0,B'(h)=B(u),B'(v)=B(v) otherwise; for u=h,
B'=B. Thus preserving all base per-label counts and local h preserves conditional
counts for EVERYu. Fixing literal base values at pinned cells also fixes their
conditional values for every u. Both prefix and original suffix are checked.

A per-panel raw bijection pi fixing h transforms base carriers by pi. Hence
conditional carrier streams transform by tau_(u,h) pi tau_(u,h), which fixes u.
This preserves all equality/repetition/history patterns for each u. Joint
controls also fix raw and base labels at pinned full coordinates and permute
only four-count classes; they preserve their literal contexts as well. Source
global conjugacy transports u to pi(u) instead. These are different covariance
claims and both are independently checked.

The supplied-source plaintext head oracle is an identifiability diagnostic:
for each candidate u, all appearances of a conditional carrier must have one
letter in that known source. It does not inspect Noita plaintext, constrain
the optimizer, establish unique real keys or identify unused glyph values.

This statement covers ordinary fixed physical top0 with a first IV swap and
absolute slot letters. It does not silently cover output-before-swap framing,
an extra visible initial-state symbol, relative ranks, a base shuffle, null
operators or different initial keys per panel. Those require new protocols.
