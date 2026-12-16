# Testing plaintext placements with several codes per character

Allow each code one fixed character meaning in the N974 three-slot
cipher, with several codes available for the same character. The inputs
are the 536 placements that survived the N1198 return check from raw 3,
the least restrictive of the three tested starts. Every chart and every
entry order remain available. No plaintext alignment between panels is
assumed.

## Four placements fail even with unlimited aliases

Each six-cell window around a short return has an exact list of possible
input equality patterns. Combine those lists with the endpoint rules
for all returns and use the same code meanings throughout a panel.
Four E1 placements from the Finnish Grimm cache are inconsistent. The
independent equality-only SAT model confirms all four without a code cap
or component bound. All nine physical controls survive.

For example, at letters-only offset 134,975, the returns in E1 raw
`[72:77)` and `[68:76)` force the input code at raw 72 to equal that at 74,
and the code at raw 73 to equal that at 75. The window raw `[70:76)` has
three possible local code patterns, and none has both equalities. Each
one-constraint deletion admits a code assignment. This rules out that
placement regardless of how many aliases the text receives.
[Reduced equality cores](core.json)

The other 532 placements pass the combined relaxation with at most 41
codes. Their minimum extra-code counts in this relaxation range from
zero to ten. These are lower bounds for physical keys, because different
local windows can still depend on different attachment charts.
[Full source screen](result.json)

The component bound follows from the bipartite graph of proposed
characters and observed card labels. If it has H equal to the sum of
half its card counts rounded down in each component, then splitting
characters into A extra codes can reduce H by at most A. A single split
adds at most one component and decreases the rounded sum by at most one.
With D distinct characters, the refined code count D+A must therefore
be at least H−A. This contributes the lower bound `ceil((H−D)/2)`.

## The surviving Bible alignment needs at least two extra codes

N1198 found that the visible-text Bible alignment in E5 cannot replay
with one code per character. In its 20-cell obstruction, raw `[6:26)`,
the exhaustive scan of 35 one-code splits finds seven exact physical
fits. All seven split **space**. No split of another character fits this
window.

The later 24-cell interval raw `[27:51)` cannot replay with a single
extra space code. The exact test allowed any rooted chart, any entry
deck, and either code at every space. Its matched one-alias control
replayed successfully. A separate confirmation checks all 15 possible
space splits and the unsplit word with the fixed-word solver. Together,
the two windows show that the complete alignment needs at least **two
extra codes**, in either raw-1 or raw-3 framing.
[Twenty-cell split census](whole.json) · [Later interval](fragments.json)

The whole-panel solver reached active search but timed out on its
known-good control. That run supplies no full-panel exclusion, and this
work gives no physical fit with two or more extra codes.

The [audit](audit.json) checks the complete exposed source inventory,
54,443 local attachment trials, equality cores and their deletion
witnesses, all saved physical keys, and the independent later-window
confirmation. All 1,036 target cells came from `data/corpus.json`.
Coordinates are zero-based and header-inclusive. No language or
historical plaintext is established.
