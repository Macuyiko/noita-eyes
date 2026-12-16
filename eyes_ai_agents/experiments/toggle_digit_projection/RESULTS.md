# Digit dependence of the phase toggle

The seam condition alone admits a clock. Toggling after every
read makes the phases opposite throughout the seam, because its
two entrances differ by one body read. This lookup includes 27
and so is consistent with N453's necessity statement. The
statement does not require 27 to be the only trigger. The clock
test here concerns only phase and toggle equalities, with no
physical deck replay.

If the trigger must be a nonconstant function of the current eye
alone, every one- and two-digit projection fails under all four
policies. Three current digits admit a sparse trigger, including
27 by itself. With previous-eye context allowed, any rule using
at most two digits must toggle on at least 1018 of 1027 body
reads. The 1018 case skips only the first body read of each
panel. These bounds count observed reads, not possible future
contexts.

One mixed three-digit rule flips exactly once and omits 27.
It tests whether the middle and last digits of the previous eye
are 1 and 3 and the first digit of the current eye is 3. The
sole occurrence is E4 raw 33, previous eye 58 and current eye
80. It preserves the assumed toggle equalities in full139, both
repairs and the four-window policy, and the opposite phases
through the entire E4/E5 seam. The previous-eye sentinel at the
first body read is distinct from all eye digits.

An independent graph traversal checked all 256 projection/policy
cases. Direct phase replay checked the empty projection and the
full-current and mixed singleton candidates. All 1036 cells
were exposed, with raw 0 external and zero-based coordinates.
There was no prediction split or deck-key recovery. Input and
program hashes are in result.json.
