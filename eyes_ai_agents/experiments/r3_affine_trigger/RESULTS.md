# An affine trigger on an otherwise rotating deck

Use a shared arbitrary initial deck of 83 distinct symbols and
read any slot i in [0,K). Emit P[i], then set the new deck at
slot j to the old deck at j+s when i is nonzero, or at u*j+v
when i is zero. Arithmetic is modulo 83, with u nonzero. The
single trigger is determined by the selected input slot. This
is the compact R3 construction from N1047 with all affine
triggers in place of the particular nonaffine triggers tested
in N1048 through N1069. There are no guessed equalities, spaces
or language assumptions. Raw 0 is either encrypted or external.
The only target is the full exposed 1,036-symbol corpus.

For nonzero s and v the maximum window that guarantees no
adjacent doubles is min(s,84-s,-v/u mod 83). The normal
move must take all slots 1 through K-1 outside the window.
The trigger must take slot zero outside. A zero trigger
offset fails this universal guarantee, while zero normal
stride permits only K=1. Width one has a deterministic
output from the common reset, contradicted by the observed
panel forks in either framing.

## Exact filter and results

For each card and panel, track the possible positions backward
from that card's final occurrence. Restrict to the read window
at every occurrence of the card. At such a tick, a zero
position forces the trigger, and a nonzero position forces the
normal move. At other ticks the marked card cannot be at zero
on a trigger. First allow independent panel starts, then
intersect each card's allowed reset positions across panels
and require a perfect matching for all 83 cards. Different
tracks may use different trigger histories in this relaxation.

| Window | Settings per framing | External survivors | Ordinary survivors |
|---|---:|---:|---:|
| Each setting's maximum | 551,368 | 391,100 | 373,912 |
| Exactly 27 | 142,352 | 141,596 | 141,598 |
| Exactly 37 | 41,492 | 41,405 | 41,405 |

An exclusion at a setting's maximum also covers every narrower
window at that setting. At width 37 the filter eliminates the
same number of settings with either start convention. The
single-card test alone accounts for all those exclusions. At
each maximum width, the shared-start and matching tests add
98 external and 17,286 ordinary exclusions beyond the
independent-start test. The high survival rates at widths 27
and 37 give little basis for selecting candidates for a full
search. The filter tests compatibility conditions and supplies
no full key or decoded strings.

The budget was the entire 82-cubed parameter grid at maximum
width and all legal settings at widths 27 and 37. Each uses the
whole allowed frame. All six full-length physical controls
retain their true parameters. The independent scalar audit
validates grid coverage and recomputes sampled statuses in
every nonempty result category, using literal forward slot
moves and a different matching traversal. It independently
replays all six inserted control decks using card locations.
Results, code and inputs are pinned by SHA-256. Coordinates
are zero-based, header-inclusive and half-open. There is no
unseen evaluation split or claim of blind key recovery.
