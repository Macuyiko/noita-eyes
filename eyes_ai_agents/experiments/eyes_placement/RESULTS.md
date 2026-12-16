# The panel-selection and placement caller

One raw executable-section E8/E9 candidate targets the known Eyes storage
entry VA 0x61ed60. It is reached as a direct CALL at VA 0x620129 from the
candidate function entry 0x61fe80. Its bounded control-flow traversal contains
189 instruction records, with no outside edges, undecodable instructions,
indirect jumps, or pending instruction cap. There are no literal 32-bit
pointers to 0x61ed60 anywhere in this installed file. This is not proof that
there are no indirect/computed references or other display paths.

## Manual interpretation of this path

The caller loops over indices 0..8. Its preserved integer parameter is used
both in placement arithmetic and parity tests: parameter -1 skips even indices;
parameter +1 skips odd indices. Those two cases select four odd-numbered or
five even-numbered panels, respectively. Calling that parameter a world-side
indicator is a plausible interpretation, not an inspected upstream contract.
The caller of 0x61fe80 remains uninspected.

For each eligible index it tries up to 1000 sampled grid locations. The arithmetic
uses multiplier16807, modulus2147483647, and the exact double4.656612875e-10,
consistent with a Park-Miller-style placement RNG. The initial input comes
from a global 32-bit value XOR0x0e4bc7e0 and an uninspected helper0x44d070.
Its complete initialization semantics and the global's identity are UNKNOWN;
do not call the constant a puzzle key or a recovered cipher seed.

The location test compares an object string with the directly referenced
`data/weather_gfx/background_cave_02.png`, through an uninspected comparison
callee. On a successful branch, grid locations are scaled by512, coordinate
origins are subtracted, and offsets48 horizontally and64 vertically are added.
The integer parameter also contributes512 times the grid width to horizontal
placement. The actual path includes double/single-float conversions and
truncation; this prose is not an exact floating-point emulator.

At the call to the storage routine, the panel index is a stack argument;
the computed coordinates arrive in ECX/EDX. In the N115 storage listing those
coordinates are saved to two locals and reloaded only at the downstream draw
call, after the stored message has been selected/unpacked. The complete N115
listing has exactly those four direct references to the coordinate locals.
N158 already shows separate image construction and subsequent placement.

**No coordinate-based alteration of glyph contents was observed on this path.**
It appears to place a selected fixed panel, rather than decode its text using
its world position. A positional puzzle rule deliberately authored into the
fixed messages is still possible; the renderer neither establishes nor
excludes it. Nothing here identifies the authoring cipher.

## Evidence and limits

The independent checker reparses PE sections, repeats the complete raw
reference inventory without importing the producer, verifies every cached
instruction's source bytes and recorded edges, binds the decisive loop/call
instructions and scalar/string operands, and rechecks every old N115 source
instruction and coordinate-local occurrence. It does not independently decode
ordinary x86 instructions, prove formal dataflow equivalence, or execute the game.
The producer also recovered/damaged a synthetic relative-call reference and
replayed the six existing CFG fixtures. These are mechanical controls, not
statistical evidence or independent discovery.

The scalar-read addendum was written after inspecting the caller listing but
before reading the referenced data. The initial acquisition plan and later
addendum have separate hash bindings. Only one caller context and six direct
data operands were acquired. No recursive executable trace, target fitting,
plaintext search, game/save changes, or extra rendering key was attempted.
All1036 corpus values remain unchanged. The installation has SHA256
808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd;
it is not an authenticated historical build. VAs and file offsets are named
explicitly; corpus positions retain the usual zero-based/header-inclusive
half-open convention. All corpus data were previously exposed.

Receipts: report.json, data.json, audit.json. Reproduce source audit with
`uv.exe run --no-project python -B experiments/eyes_placement/check.py`.
The cipher remains unsolved.
