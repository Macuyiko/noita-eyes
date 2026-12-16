# Nine-card triple relative frames must generate A9 or S9 under the four hypotheses

Under the nine-card unordered-triple moving-blank model and transported
H1/H3/H5/stutter constant-frame/equal-input hypotheses, **the subgroup generated
by the four relative card-frame actions is A9 or S9**. This holds in all four
raw0included/external and H5full/trim cases. No H2/E4-E5 equality is used.

This is conditional on those frame/word interpretations, not a recovered
mechanism, key, language or message. It is a statement about relative frame
actions, not a minimal observable-state count or a plaintext alphabet bound.
If updates and resets remain in one common frame group (up to a common initial
conjugacy), that group must contain A9. Arbitrary per-panel reset frames outside
the update subgroup are not excluded by this consequence.

## Exact bounded argument

The84 triple positions are all unordered subsets of three of nine cards; one
blank and83 tiles occupy all of them. No combination is permanently omitted.
Full1036 corpus cells loaded. The transported main H1/H3/H5 components have
66/65/67/66 vertices in the four case orderings; adding S gives67/66/68/67.
All exceed56. These are model-conditional global-frame action edges, not PT
equalities inferred merely from repetition patterns.

Any intransitive nine-card group preserves a proper card subset of size a.
Its triple orbits have sizes at most C(a,k)*C(9-a,3-k), with maximum56 over
all1<=a<=8. A transitive imprimitive degree9 group preserves3blocks of3cards;
the full block stabilizer S3 wreath S3 has triple orbits3,27,54. A subgroup
cannot merge those orbits. Thus the fitted relative card-frame group is primitive.

The stutter fixes10 slot tokens and has the distinct path52->27->21, so its
card action is noninvolutive and fixes at least10 unordered triples. Independently
reproducing N723's30-cycle-partition census leaves only a single3-cycle or a
single4-cycle on nine cards. This cycle-type fact is inherited, not a newly
discovered independent signal.

The complete degree9 transitive catalogue has34 groups,11primitive. Among all
34, only catalogue[9,33] and[9,34] have both the necessary large triple orbit
and an element of one of those stutter types:

| Catalogue group | Order | Single3cycles | Single4cycles |
|---|---:|---:|---:|
|A9=[9,33]|181440|168|0|
|S9=[9,34]|362880|168|756|

No unknown charts or relative actions outside the catalogue scope were silently
restricted: every degree9 transitive subgroup is represented up to card
renaming, and the earlier orbit argument covers intransitive groups. Catalogue
completeness is trusted to the published TransGrp classification, not reproved.
Every exported generator group and derived predicate is independently checked.

## Projective construction and practical implication

PGL2(F8) gives504 actions on nine projective points and84 unordered triples.
Its semilinear extension has1512 actions. Direct field/matrix enumeration and
independent polynomial-field reconstruction agree on both full groups. Every
noninvolutive action in either fixes at most3triples, so neither can realize
the observed stutter. This direct exclusion was already a consequence of
N723's stutter types; its novelty is not overstated. The broader subgroup
classification explains why other small nine-card frame subgroups cannot
supply a shortcut under the same hypotheses.

**A large generated group does not require complex rules.** A full nine-card
cut and a three-card turn generate A9, verified independently. A cut and a swap
generate S9. These are group-generation examples, not a proposed valid cipher
command set or proof of physical-cipher compatibility. The result rules out
restricting all relative actions to a smaller frame subgroup; it does not
rule out a short recipe generating A9/S9. N796's surviving arbitrary S9
geometry cases and concrete physical update inference remain open.

## Independent checks, provenance and scope

The pinned local runtime exports all34 groups from GAP4.10.2/TransGrp2.0.4,
with network disabled. An initial wrong API name printed an error despite
shell exit0; no catalogue was produced or used. After changing only the
documented function name to NrTransitiveGroups the export succeeds. Initial
and corrected scripts are retained; see SOURCES.md and primary documentation.

Independent audit PASS,0.177s:

- A separate pure-Python Schreier stabilizer chain rederives every group order.
- All31416 catalogue membership tests for168single3cycles and756single4cycles
  per group agree with GAP's flags.
- All84-triple orbits are recomputed from generators, and primitivity is
  checked against every one of280partitions into three triples.
- All30stutter cycle types are checked by explicit triple images, independently
  of the fixed-triple formula. The intransitive bound is checked by intersections.
- Explicit A9/S9, point-stabilizer S8,3block wreath, PGL504 and semilinear1512
  controls all have independently verified orders, orbits and generators.
- Independent physical-board transport reproduces every case map, large
  component,10fixed slots and the noninvolution path.

Producer classification0.015s after export; no timeout/incomplete result or
native solver exclusion. No unknown generating-key recovery, holdout forecast,
null p-value or independent replication among overlapping cases is claimed.
Generator/control hashes are in audit.json; all catalogue/input/code hashes
are in result.json. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

All data were exposed. Coordinates raw zero-based/header-inclusive/half-open;
H1 E2[40:71)~[75:106), H3 E4[69:102)~W4[72:105), S E1/W1[34:50), H5
W1[29:57)~E2[34:62) or W1[30:57)~E2[35:62). This is a bounded degree9
question, not permission for unbounded group catalogues. It gives no general
state-machine/Naugam exclusion and no established historical frame group.
