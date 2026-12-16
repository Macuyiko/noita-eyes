# Homophonic source joins and visible-memory ambiguity

One previous eye is enough to rule out a direct verbatim reading
from the two cached Grimm collections. Two previous eyes admit
every common source start in both collections. The change is
explained by a property of the ciphertext itself. **Every repeated
triple occurs at the same raw position in each panel that contains
it.** There is no cross-time recurrence to constrain a shared
literal plaintext under this decoder.

## Model and scan

A fixed stationarity rule decodes the current eye by looking at
the last m eyes and the current one. Different tuples are allowed
to mean the same letter. The test uses no proposed plaintext ties
from the isomorph clusters and no inequality between different
tuples. In each panel the scored portion is raw [m+1:n), which
has the same contexts whether the first eye is part of the cipher
or external. All nine full rows are loaded. Offsets in the
normalized source are independent for each panel.

Each panel first matches the equality constraints from literal
tuples repeated within it. Given two panels, project every
candidate passage onto their shared tuple assignments. An offset
can survive only if an exact projection matches in the other
panel. The search propagates these relations and checks every
surviving common start, with a separate independent-offset
search when needed. A domain emptied by an exact join excludes
all choices of offsets. Candidate tables can be completed
to provide every source character in each context while
preventing adjacent repeated raw eyes.

For memory one, every normalization of both cached collections
leads to an empty domain before any capped search. For memory
two through four, every possible common start survives. Both
first-cell interpretations are covered by the explicit trim.

| Source normalization | One previous eye | Two previous eyes, common starts |
|---|---|---:|
| English Grimm letters | Empty domain | 396,299 |
| English Grimm with spaces | Empty domain | 498,411 |
| Finnish Grimm letters | Empty domain | 399,234 |
| Finnish Grimm with spaces | Empty domain | 465,250 |

## Why the longer memory fits

| Previous eyes | Distinct tuples | Repeated tuples | Repeated at different raw times | Maximum observed outputs in one context |
|---:|---:|---:|---:|---:|
| 1 | 843 | 104 | 49 | 19 |
| 2 | 900 | 56 | 0 | 4 |
| 3 | 903 | 49 | 0 | 3 |
| 4 | 903 | 45 | 0 | 3 |

For memory two, give each of the 900 observed triples any of
27 meanings independently. Every such assignment is a consistent
decoding of all 1,009 scored cells. A preceding pair has at most
four observed next eyes. Excluding the previous eye leaves 82
options, so at least 78 remain available to supply missing
meanings. This proves at least **27^900** distinct abstract
plaintext streams under the model. If all 27 meanings must
actually appear, fix 27 distinct tuples to distinct meanings
and the other 873 choices are still free.

When raw 0 is retained in the state, one more triple per panel
can be read at raw 2. The ordinary-frame census there has 909
distinct triples and still zero repeats at different raw times.
The same argument gives 27^909 compatible choices over 1,018
scored cells in that framing.

In particular, for any shared text, place its initial segment in
each panel starting at raw 3. Every repeated triple automatically
agrees because all of its occurrences are at the same offset.
The existence of readable candidates from the source pools is
therefore guaranteed by the model and gives no evidence of a
historical source.

## Controls and verification

The memory-one homophonic prose control recovers all nine true
source offsets, including the different offsets between clusters.
The memory-two control retains its generating offsets and also
admits separate common-start texts. Its original source is not
identified by tuple consistency. Both controls have the full
nine panel lengths and avoid adjacent doubles.

The independent audit reconstructs the literal recurrence
census, replays the exact joins that empty the memory-one
domains, and checks full table witnesses. It independently
derives the count of common starts for memories two through
four from the zero-cross-time property rather than from
solver output. The full corpus, the cached reference texts,
the code and the fitted charts are hash-pinned. Raw coordinates
are zero-based, header-inclusive and half-open. Source starts
are offsets in their own normalized text.
The producer's JSON is stored losslessly as `result.json.gz`;
the audit accepts either form.

The memory-one exclusion is scoped to the tested direct
character source readings and the stated stationary model.
At memory two and beyond, additional restrictions on how
the table is generated would be necessary for this type of
recurrence to identify a decoder.
