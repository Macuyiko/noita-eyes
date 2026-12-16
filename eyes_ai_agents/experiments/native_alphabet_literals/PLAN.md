# Bounded compiled alphabet-literal lookup

Source-only question: do the installed release/development executables contain
complete candidate character tables, especially83characters? Enumerate EVERY
NUL-delimited printableASCII string (bytes32..126), length26..95, with every
character distinct. Require bothNULboundaries; no selecting prefixes/subsets,
case folding, reversing or retuning length after outcome. Report all candidates,
their original order, file offsets, PEsection, and small literal context.
An83match is only an authored-order lead, not an Eyes key or plaintext.

Exactlytwo previously hashpinned executables, <=256MiBeach, read-only. No
game/foreigncode execution, binary patch, save/settings access, callgraph walk,
key fitting, UTF16/packed/runtime-string scan or generic alphabet exclusion.
Localinstallation isn't authenticated historical creator source.

Before source: synthetic26/83unique-string positives, repeatedchar negative,
and missing-NUL-boundary negative. Independent checker splits onNUL rather
than regex, validates every selected string/offset/section/inputhash. No
statistical null or p-value. Full1036solecorpushash/count checked butUNUSED.
This is not another imposed26alphabet;26..95is a literal inventory range.
