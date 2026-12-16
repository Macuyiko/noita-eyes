# Placement seed global references

Inventory absolute 32-bit operand candidates for the two known
placement globals in executable sections of N524's two verified
release images. Retain only direct scalar write forms A3, 89 /r
and C7 /0 with absolute addressing. Decode the anchored instruction
and at most 256 nearby bytes for source hints. Compare counts and
look for a directly referenced seed name. A source string is
context, not a full dataflow proof. No runtime, user save access,
or fitting. Full corpus remains unchanged and previously exposed.
