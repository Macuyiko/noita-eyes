# General pivot-pair subsequence:286 auxiliary classes rejected

The full two-varying-head pivot construction survives this necessary test.
Exactly1287 of1573 auxiliary classes survive each raw payload offset0,1,2.
All286 rejections follow from the single observed fragment W3[94:97):

```text
11, 71, 11
```

The four selected repeated-word hypotheses permit auxiliary classes that
are unions of a68-label component, a2-label component {50,71}, and13
singletons. Five-label classes cannot contain the68-component. They are
either five singletons (1287 choices), or {50,71} plus three singletons
(286 choices). Every choice of the second kind treats71 as auxiliary and
11 as a pair output. Deleting71 leaves two equal consecutive pair outputs.

Under either pivot three-cycle, one of the emitted cards enters the
excluded pivot position. Auxiliary steps leave the card state unchanged,
so the next pair output cannot include that card, and cannot repeat the
same pair. This holds with two varying read heads, arbitrary charts and
panel initial states, and even allowing the orientation to vary by input.
It requires no universal-no-doubles property of the auxiliary subsystem.
This differs from the narrower common-read-position N637/N638 bounds and
the auxiliary-output N640/N641 tests.

The survivors are exactly all five-element subsets of:

```text
1, 2, 14, 27, 28, 32, 35, 36, 39, 48, 52, 58, 82
```

This is the same candidate pool previously required by static auxiliaries,
now necessary even for an evolving separate auxiliary state with arbitrary
internal permutations. It does not prove actual auxiliaries are static,
identify their five labels, or supply a shared chart or cipher history.
Singletons in the observed map graph do not determine unobserved relative
map entries. Card-changing auxiliary steps or other pair updates remain
outside scope. No pair-family or XGAK exclusion is claimed.

## Assumptions, coordinates and checks

Auxiliary membership uses the four corrected repeated-input-word hypotheses:
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105), E1[33:50)~W1[33:50),
at offsets1..L-1. Those input equalities remain hypotheses. All1036
corpus cells are retained and previously exposed. Positions are raw
zero-based/header-inclusive and intervals half-open; offsets0/1/2 are
explicit payload framings. Each rejected class saves a raw witness
[panel,first_position,last_position,eye]. No solver/cap/timeout occurs.

Eight exposed, previously independently regenerated physical sources are
reused: four N638 inverse-orientation and four N641 forward-orientation
sources. Their true auxiliary classes survive in every framing. The
surviving-class counts are10,1,1,1 and21,84,63,1, respectively, constant
across these three framings. These are reused compatibility checks, not
fresh blind controls or statistical replications. No new physical-source
regeneration or key-recovery claim is made in this experiment.

An independent audit imports no producer/helper. It uses the separately
hash-pinned independent raw-map/class enumerator and a streaming test,
checks all171285 class/framing decisions and166878 raw rejection witnesses,
and confirms exact target survivor coverage and control-truth survival.
All49192 two-step words for card counts3..13, all nonpivot head pairs and
all four combinations of three-cycle orientations independently satisfy
pair no-repeat using identity-to-position updates. Identity starts suffice
for this property because arbitrary starts merely rename the cards.

This is a conditional reduction of auxiliary choices only. It supplies
no plaintext, language, historical key, predictive chart or solution.

Commands:

```text
uv.exe run --no-project python -B experiments/pair_pivot_subsequence/run.py
uv.exe run --no-project python -B experiments/pair_pivot_subsequence/audit.py
```

Exact corpus, plan, producer, helper and reused-source receipt hashes are
in result.json. Source/input/key hashes remain pinned by those source
receipts. Result SHA256:
d977503b583a4f2e7a575c20ac36872150039e6db8e957b46f20e9ab3e6331b0.
Independent audit SHA256:
da0c3ee9ec1bef4804a2c148048b8e5ba471e12fef7715e35b41c423975a06de.
Independent class enumerator hash is recorded in audit.json.
