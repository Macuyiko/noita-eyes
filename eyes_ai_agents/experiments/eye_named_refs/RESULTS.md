# N147: two eye-themed binary strings occur beside save-data paths

Observation: both installed binaries have one exact NUL-terminated occurrence
of each of ThreeEyesAreWatchingYou and SecretsOfTheAllSeeing, each with four
direct little-endian address matches. All sixteen matches coincide with literal
x86 PUSH-immediate fields in bounded prologue-based listings. No adjacent
name-pointer/executable-pointer PUSH pair was found; the frozen registration
candidate gate did not open. No candidate callee bytes were consequently read.
This is not a general absence-of-registration or absence-of-generator result.

The selected contexts also reference these literal strings, in both images:

* `??STA/_streaks.xml`, `GameStreaks`, `??STA/_streaks.salakieli`
* `??STA/_stats.xml`, `GameStats`, `??STA/_stats.salakieli`

Both names are pushed with lengths 21 and 23 respectively, followed by calls to
the same local routine (release VA 0x41dd60; development VA 0x41df90), with
different stack-local destination addresses. This is consistent with constructing
two string objects; that callee's semantics were not examined here. The release
streak-writing context later copies a stack-local object and calls VA 0xd1c6a0;
the analogous stats context calls VA 0xd1c8a0. The bounded raw and decoded listings
are in report.json/cache. These are direct next-step source leads, not confirmed
function names, calling conventions, cipher keys or runtime reachability.

Hypothesis: the names serve save-data processing, possibly as key material for
the `.salakieli` form. No full dataflow, callee implementation, algorithm or
output has established this. No link from these names to the nine Eyes messages
was found in these windows, and no broader absence is asserted. The names must
not be adopted as plaintext or ciphertext keys just because they mention eyes.

The fixed budget retained all sixteen pointer matches without truncation and
512 bytes per reference (8192 cached code bytes, with overlapping windows).
The two executables provide related builds, not independent cryptanalytic
replications. No game, DLL or foreign program was executed, no installation
modified and no cipher/language model fitted. Source hashes remain the N115/N121
installed unsigned hashes; pristine or historical build authenticity is unknown.
Sole analysis corpus data/corpus.json remains all 1036 symbols with SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
File offsets and virtual addresses are explicitly distinguished in report.json;
corpus coordinates remain zero-based/header-inclusive/half-open.

The producer's preflight used two-section PE32 mapping and both adjacent PUSH
orientations, with non-adjacent, wrong-pointer and data-pointer negatives. The
independent checker imports neither Capstone nor the producer. It reconstructs
PE section arithmetic, exact strings and all raw pointer totals, retained cache
bounds/content, prologues, all 1421 saved instruction byte records, operand
field/relative-displacement arithmetic and the sixteen literal PUSH fields.
It regenerates nearby ASCII strings from those bound operands and rejects three
damaged address/context/source artifacts. It does not independently disassemble
every instruction or certify function semantics. All checks completed normally.

Next useful step: separately bound a dataflow/implementation inspection of the
already observed processing callees. This could classify these strings and avoid
treating ordinary save code as a puzzle clue. A subsequent Eyes-model test would
still require its own frozen model, recovery check, controls and evaluation.
