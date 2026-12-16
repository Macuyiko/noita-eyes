# Exact XOR-feedback rule: reversible alphabets have at most two symbols

For N245's fixed rule c=((p XOR previous)+K)mod83, fixed7bit support S and
all83offsets K, the actual670prefix transitions force99--113distinct input
codes. Consequently this cannot be a reversible cipher with a distinct code
for each plaintext symbol, regardless of a26/37/41alphabet cap.

Even allowing several fixed input codes to mean the SAME plaintext symbol,
the observed mandatory supports force at most TWO plaintext symbols. This
stronger conclusion is exact in the specified model, not a language judgment.
A binary payload remains possible; no binary stream or byte framing was fitted.

## Assumptions that the conclusion needs

S is fixed, and every supported code is available at every reached previous
state. Plaintext interpretation F(p), if aliases are allowed, is also fixed.
The only next state is the emitted c. K is one common0..82constant. No hidden
alphabet ordering, position clock, extra state, state-dependent code availability
or state-dependent interpretation is allowed. Different reset/header semantics
do not repair the tested body-internal transitions. These are candidate rules,
not established facts about the Eyes or all XOR ciphers.

For distinct plaintext symbols to decode uniquely, different meanings cannot
give the same output at the same previous state. Since that output is also the
next state, identical following plaintext cannot repair a collision later.
The pigeonhole bound83is a reversibility requirement here, not a language prior.

## Concrete example and all-offset certificate

At K0, the unique-preimage transition E1raw[27:29)=[40,63] forces input23.
E3raw[78:80)=[2,66] forces input64. Both must belong to S. At previous66:

    (23 XOR66)mod83 =85mod83=2
    (64 XOR66)mod83 =2

Thus these distinct input codes collide at a state actually reached by the
ciphertext. For each of the other82offsets, result.json contains an analogous
collision between two mandatory codes, plus exact source forcing witnesses.
All mandatory sets have more than83members, so each permits such a collision.

## Why fixed homophone aliases still permit only two meanings

Connect two7bit codes when they collide at ANY reached previous state. All83
previous values occur in the same670prefix transitions used by N245. Offset K
does not affect this graph, since adding K modulo83permutes the outputs.
The full128vertex graph has768edges and exactly two64vertex components.
Their class label is phi(p)=bit0(p) XOR bit6(p).

For EACH K, the induced graph on its mandatory codes has exactly two connected
components, one per phi class. Every optional code outside this mandatory set
has an edge to a mandatory code. Therefore adding ANY optional supported codes
cannot introduce a third disconnected component. Reversible fixed aliases
must have the same meaning on each collision component, so at most two meanings
remain. Spanning trees and optional-code attachment witnesses are retained.

This also explains the surviving binary reading algebraically: candidate
preimages z XOR previous and (z+83) XOR previous share phi, where z=(c-K)mod83.
If two distinct alias meanings are used, their bit value is phi(p) up to a
global bit-label reversal. This is a CONDITIONAL readout invariant, not observed
plaintext or permission to choose a convenient byte alignment/Huffman code.
No1036bit decryption, text scoring or bit-framing sweep was performed.

## Checks, exposure and scope

This is a post-evaluation deduction from N245, not a retroactive claim that its
original caps were unrestricted, or that this theorem was frozen before N245's
data exposure. The finite graph construction was checked before applying the
new consequence to actual mandatory sets. A short plan fixed the83offset scope,
two-class/dominance question and stop rule before that consequence evaluation.

As a positive control on the mathematics, all64even codes are mutually
noncolliding at every previous state/offset: other data can obey a reversible
64symbol version of this exact rule. The entire128code alphabet really permits
the two-class alias interpretation without ambiguity. Thus the theorem does
not declare XOR reduction intrinsically nonreversible or every support binary.
These are exhaustive finite checks, not unknown-key recovery calibrations.

Independent check.py imports no producer. It tests every candidate CODE PAIR
over previous states instead of grouping outputs, and reconstructs unique
preimages algebraically instead of enumerating forward codes. It verifies all
768edge witnesses, full and mandatory-set component spanning trees, every
optional attachment, all83reachable-state collisions and all forcing-source
coordinates. Corpus/prior/plan/code/result hashes pass. Original N245data and
its separate audit are preserved; no old result was rewritten.

All1036sole data/corpus.json cells loaded unchanged. Exactly the original670
within-body prefix pairs decide the theorem;348reserve transitions remain
unused for exclusion. Raw coordinates zero-based/header-inclusive/half-open;
current i lies in[2:floor(2*n/3)), pair interval[i-1:i+1). Data pre-exposed,
retrospective deduction, no blind forecast or significance. Null controls
unneeded for this exact proof; N245's pair-preserving control already reproduces
the same mandatory supports as a structural invariance, not independent support.

Result SHA256:b23b55813326366b523858cbee293cabff738ee6c4e34f301f96f224e12e2d5d.
Certificates/hashes:result.json; independent receipt:check.json. Reproduce with
`uv.exe run --no-project python -X utf8 -B` on run.py then check.py.

Decision: close this exact fixed numeric rule as a reversible direct cipher
for THREE OR MORE plaintext symbols, including fixed homophone aliases. Keep
binary payloads, restricted input languages, state-dependent alias sets and
other XOR mechanisms outside the exclusion. No mechanism, historical key,
language or meaningful plaintext is recovered. The overall puzzle is unsolved.
