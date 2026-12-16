# The common-read-position pivot orientation fails a ciphertext-only bound

The restricted rule that always reads positions1 and j, then cycles
0<-1<-j<-0, cannot generate the Eyes with13 distinct identities and
at most five auxiliary eye labels. This allows arbitrary eye-to-pair
charts, arbitrary initial states per panel and arbitrary auxiliary updates.
No plaintext equality, common reset, numerical chart or language is used.

This is the star-head restriction of N635's illustrated update, not the
full rule with two varying read positions. Other three-cycle orientations
are not covered by this particular bound.

## Exact raw neighbor contradiction

If a pair output is{a,b}, after the cycle one member occupies the unread
pivot and the other occupies common read position1. Every next pair input
therefore outputs{b,c}, with c different from both previous identities.
The two pair eyes share exactly one of13 card identities.

One unordered pair has22 distinct overlapping pairs: either of its two
members paired with any of the11 remaining identities. Its raw temporal
neighbors can therefore include at most22 pair labels plus five auxiliary
labels, total27. Auxiliary state changes cannot repair a raw consecutive
pair-to-pair edge, because no auxiliary update occurs between its endpoints.
Any eye with28 or more distinct raw neighbors must be auxiliary.

After removing the first two raw symbols of every panel, six eyes still
exceed that threshold:

| Eye | Distinct temporal neighbors |
|---|---:|
|13|30|
|25|29|
|26|32|
|54|29|
|60|28|
|64|29|

All six would have to be among the five auxiliaries: impossible. Each
certificate gives28 distinct neighbors and one literal within-panel raw
adjacency for each. These h2 witnesses also work when either or both first
symbols are included. The separate h0/h1 censuses each find a seventh
high-degree eye,5, but that is unnecessary and not independent evidence.
Self-loops are ignored in the degree count; panels are never concatenated.

## Controls and checks

Eight fresh target-length physical sources have random pair charts,
independent initial vertex states in all nine panels, uniform inputs over
the11 star pairs and five static auxiliary inputs. No no-double or coverage
conditioning. Every pair-eye degree is at most27; exactly the five true
auxiliary labels exceed27 in these finite sources. This does not identify
any actual auxiliary labels or establish a general recovery rate.

All506 two-input star words for card counts3..13 verify the common-member
invariant in identity layout; relabeling preserves it. A complete13-pair
overlap graph with five universal auxiliary nodes attains the27 bound,
and a synthetic graph with six degree28 nodes exercises the negative
counting fixture.

audit.py imports no producer. It computes neighborhoods from per-eye
occurrence positions rather than edge insertion, verifies all504 saved
raw adjacency witnesses across three framings, independently regenerates
8288 source outputs with identity-to-position updates, and verifies exact
source/input/chart/state hashes and the22-pair geometric bound.

Full1036 data/corpus.json cells retained; payload offsets0/1/2 explicitly
model1036/1027/1018 cells. All data exposed, raw zero-based/header-inclusive/
half-open coordinates. There is no native solver, key search, plaintext
alignment, predictive reserve or statistical threshold. The rejection is
an exact pigeonhole count. Hashes:

- result.json:
  `f32200bc40ea2a22a1d517dddfcb91ce04611062bb557bc77458ab127a08a444`.
- Independent audit.py:
  `be87cb7c8aefb6fc83bdf19d7558071bdf31182671001a14cb398b59c5ad1831`.

The unrestricted pair/pivot family remains unresolved. Changing only the
initial chart, initial state or auxiliary behavior cannot fix the tested
star orientation; its consecutive-pair geometry must change.
