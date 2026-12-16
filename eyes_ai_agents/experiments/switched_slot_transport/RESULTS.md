# N386. Shared slot transport leaves all 32 minimum switch cases open

Each of the four N385 minimum sets has eight orientations once the names
of the two slots are fixed by the first exceptional read. All 32 survive
slot transport over the full legacy equal-update policy. Each reaches a
fixed point with distinct slots in every deck and distinct A and B.
The checker independently verifies every union and every terminal transport
condition. The planted reversible switch passes and the contradictory
slot assignment collides. Card relabeling preserves all outcomes.

The four exceptional read pairs use A and B in opposite orientations.
The 43 remaining pairs in the E4/E5 run read equal slots. Outside this run
read choices are free. The relaxation allows arbitrary initial decks and
gate values. It transports along all updates tied by the 139 legacy groups,
with no additional shared-update constraints between the exceptional
input classes. An actual two-slot switch requires those classes to be
assigned to at most two plaintext symbols, with one permutation per symbol.
It also requires one fixed rule for the gate. Both requirements remain open.

All 1036 canonical raw cells are loaded, with raw zero treated as external.
Trace times equal raw positions minus one. Source, plan and code hashes
are in result.json. All corpus observations were previously exposed.
