# Diagnose map recovery when the starting deck is supplied

Use the byte-identical two archived training CNFs. Pin the generating root
deck only, with the same true training flags, stride, width and landing.
Do not supply any additional trigger-map rows. Use one CryptoMiniSat
5.18.0 solve, 16 workers and 40 seconds per control. Preserve native logs
and an independent parent deadline. Replay any SAT key on the train and
reserve with a literal chart. This control isolates difficulty of learning
the map when uncertainty about the starting deck is removed. It does not
reopen a real-data gate, and a fitted-but-different map is not recovery.
