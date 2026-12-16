# The placement helper initializes an RNG state; it does not read message data

The previously uninspected helper at VA0x44d070 is a33-instruction function,
102bytes ending at0x44d0d5's return. Its bounded CFG is complete: no calls,
indirect jumps, outside edges, decode failures or pending instruction cap.
The caller's original directE8at0x61ff45 is independently checked against the
current executable and targets this entry exactly.

Within this function, the incoming ECX pointer is copied to ESI and used only
as a destination for two double stores; its prior contents are not read. The
numeric argument arrives in XMM1. Other data reads are two scalar constants.
The function returns the destination pointer in EAX. It performs no message
lookup, byte-buffer read, header lookup, string operation or downstream call.
This is a local source interpretation of this exact path, not a whole-game
absence claim or creator-authorship assertion.

## Exact arithmetic for this caller

N229's caller loads global32[0x1205004], XORs0x0e4bc7e0 and converts it to an
unsigned double. The now-inspected correction table is exactly(0,2^32),
confirming that conversion. The global's semantic identity remains UNKNOWN;
it is not named a world seed here.

Let u be that unsigned32-bit argument, M=2^31-1 and a=16807. The helper:

1. halves u if u>=M, otherwise leaves it unchanged;
2. truncates toward zero to get n;
3. computes q=floor(n/127773);
4. sets r=16807*n-M*q, adding M if r<=0;
5. stores the resulting integer as a double and returns its destination pointer.

Equivalently, its returned state is `(16807*n-1) mod M + 1`: a Park–Miller-style
warm-up step with a zero modular residue represented by M. The initial scaled
double is also stored temporarily before the final integer-valued state
overwrites it. No claim is made for arbitrary NaN/negative/out-of-range inputs;
this derivation covers the inspected caller's exact unsigned32-bit domain.

The compiler implements division by127773 with signed multiplier0x834e0b5f,
high-product addition and shifts. This is not a second cipher constant. The
checker establishes C=ceil(2^48/D), E=C*D-2^48=95939 and M*E<2^48, proving the
quotient for all0<=n<=M. It checks arithmetic range bounds and67,232quotient-
boundary examples against direct division/modulo. This is a proof plus
boundary verification, not a claim to exhaustively emulate all2^32arguments.
No native/game code is executed by this check.

## Relevance to the puzzle

The helper runs before the caller initializes its0..8panel loop. It supplies
the local state subsequently used for placement samples. Combined with N229/
N158's separate fixed-message construction and coordinate placement path, this
supports treating this helper as placement-RNG initialization, not a text
decoder or message-key generator. The XOR salt's possible deliberate meaning
is not established or excluded; its presence is not permission to adopt it as
an encryption key. A rule intentionally encoded into fixed panel/world
positions, unrelated code paths, and an authoring cipher outside this binary
remain outside the inspection.

## Scalar-width follow-up and audit

The initial scalar inventory omitted COMISD's comparison because Capstone
reported its memory operand with size16. The initial code/result are preserved
unchanged. After inspecting that listing, but before reading additional bytes,
SCALAR_AMENDMENT.md fixed the explicit8-byte comparison read and two existing
caller conversion-table entries. It did not add another function, string scan,
message read or cipher fit. The final constants are M,0.5,0 and2^32; all four
objects fit the declared16-object/8-byte-each bound. Initial/final CFGs match.

An independent byte/index PE parser checks sections, call arithmetic, all
instruction source bytes, complete fixed instruction sequence and direct
edges, exact scalar bytes and old caller-window bytes. No disassembler is
imported by the checker. It does not independently implement arbitrary x86
semantics; the mathematical interpretation is for the explicitly matched
instruction sequence. Producer Capstone5.0.6 was used only for static listing.
Before target inspection, a store/return and a direct-branch fixture passed.

Current executable SHA256
`808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`.
This is not authenticated historical-build provenance. All1036solecorpus cells
are hash/count-checked but otherwise UNUSED; no coordinate or text analysis
corpus was substituted. Native VAs/file offsets are separately named from raw
cipher positions. No save/settings edits, game execution, plaintext/key/language
search or statistical claim occurred. All current source/prior/code/plan/
amendment/initial-result hashes are retained; audit.json additionally binds
the independent checker and final result.

```text
uv.exe run --no-project python -X utf8 -B experiments/placement_seed_helper/check.py
```

Fresh audit PASS. This resolves the helper's arithmetic role without recovering
the Eyes' authoring mechanism, key or plaintext. Stop the bounded native pass.
