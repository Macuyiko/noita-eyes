# Placement reads the world-seed global

In the launch and current releases, a routine stores EAX into
the same global later read by Eye placement. In both builds
the next sequence passes that global's address alongside the
literal new worldseed gen: to a downstream call. Independent
byte checks tie each store, the address passed, the string and
the placement read to the two manifest-bound images.

This identifies the placement value as the world seed in
the inspected path. N229 and N275 show its XOR and RNG use
before the location search. The constructor selects fixed words
by panel index. This trace provides no authoring cipher key.
It does not establish every use or writer of the global.
The scan covered three scalar write encodings only, with
six launch and seven current candidates. No game execution,
save access or corpus changes were involved.

The raw audit initially counted one byte too few for the
NUL-terminated label. Its corrected length-derived check passes.
