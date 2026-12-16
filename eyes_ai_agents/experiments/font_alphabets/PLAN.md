# Bounded native font-character table inventory

Question: do installed font descriptors or their actual visible glyph inventory
supply a concrete83-character lookup/order? This is a source-construction lead,
not evidence that the cipher must use26letters or any known language. The
main font XML and rune texture were already previewed; numeric inventories
have NOT been evaluated. Exact83is an intentionally selected target, not a
discovery p-value.

Scope: all immediate .xml files in installed data/fonts, plus any WAK .xml
under data/fonts/. Read directly referenced PNG textures only; resolve refs
inside data/fonts. No recursive asset-count search or generated.bin format
guessing. Generated Unicode binary font files were listed but remainUNREAD;
absence among XML does not establish absence among all possible game fonts.

For each FontData descriptor record orderedQuadChar integer IDs, duplicates,
Texture, all glyph rectangles and input hashes. Report character count, visible
glyph count, distinct exact trimmedRGBAglyphs, blankglyph count, and distinct
glyphs INCLUDINGone blank representative if present. Invisible RGB under
alpha0canonicalizedtozero; trim only transparent border by alpha boundingbox;
preserve visible colors/shadows/no rescaling/reflection/shape fitting. Report
all counts, not only83matches. A count83gives a candidate ordered representative
codepoint list (firstoccurrence descriptor order), NOT an established key.
No subsequent cipher fit in this inventory pass.

Before native: in-memory83onepixel distinctRGBAglyph fixture must count83;
duplicate finalpixel=>82; blankfinalpixel=>82visible+oneblank. Exact source
mechanics controls, not statistical nulls. Independently recount XML via DOM
and manually pack nontransparent pixel extents instead of producer ElementTree
and image.crop. Same PNG decoder reused; not independent PNG-format validation.

Budget fontXML<=2MiB/textures<=16MiB; WAK index only outside selectedmembers.
Keep parser bounds/currentWAKhash checks. No game/save/settings edits or source
execution. Sole full1036data/corpus.json hash/count checked butUNUSED; source-
onlylookup no substitute ciphertext. Input/source/code/plan hashes recorded.
Raw/font ID order isn't a new coordinate convention for the analysis corpus.
Localinstallation not authenticated as historical creator source.
