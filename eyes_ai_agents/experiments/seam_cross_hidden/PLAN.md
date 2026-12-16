# Does the seam use both hidden slots?

Freeze the unique local two-destination pattern from N428 for
each repair. For each side independently require its extra
swap to touch or to leave fixed the other hidden slot. Test
all four combinations with the existing seam encoding and
literal replay. Compare whether every symbol could always
touch both hidden slots. Bound 15 seconds per case. A planted
two-destination key exercises both choices. All 1036 exposed
cells loaded, raw0 external, local constraints only.
