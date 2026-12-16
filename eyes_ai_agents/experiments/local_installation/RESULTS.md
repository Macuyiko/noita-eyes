# N114: local archive checked; puzzle source still unauthenticated

Local Steam metadata identifies a Noita installation at
D:/SteamLibrary/steamapps/common/Noita, reporting build17130612, depot881101
manifest1707227655636660075, branchmaster, version text
9dbd52ced019a643169a2db02f46c77f8766c6e5. These local unsigned records have not been
verified against depot contents. They do not authenticate a pristine or historical
game build. Account identifiers and unrelated library inventory were not retained
in this experiment's artifacts. Game/foreign code was never executed or imported.

The42467033byte data/data.wak has SHA256
c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3.
Own strict parser reads14745index entries; header word2 and index end both797859.
Independent sequential byte-to-integer parsing reproduces every index entry and
all4selected member ranges/bytes/hashes. The parser first passed256generated
archives and768malformed/truncation negatives; selected-member audit rejects
changed offset, size and body bytes. This validates the named format/ranges,
not content provenance or cipher authorship.

Bounded signature scan used all150pinned N11[low32,high32]words in two declared
forms: little-endian raw paired words and low-word0xhex text. Only the very short
final pair[140,0]matched, twice, in gourd_room.png and player_amulet_gem.png. No
other word pair or low-hex signature matched. These two single-word occurrences
do not identify the Eyes table; no image/steganography claim is made.

Two additional name-selected Lua members were read as text. eye_check.lua checks
nearby evil_eye LightComponents to enable magic_eye components. eyespot_check.lua
checks player/tripping tags and spawns a book through a stored filename. Neither
inspected script supplies the Eyes integer table or a cipher construction.
This is limited to the fixed signatures and4members, not all archive/game logic.
No executable-byte inspection, broad source search, game launch or extraction
outside the workspace was performed. Original-build authentication remains open.

Archive-format lookup used1query and3page opens (budget2/4). Primary LuaWAK root
and wak.lua rendered successfully; docs.rs returned an internal access error,
retained as UNKNOWN. The library's index-reader source was read, not executed.
Rendered responses are cached/hash-bound, not raw HTTP/commit authentication.
[LuaWAK source](https://github.com/zatherz/luawak/blob/master/wak.lua) documents
the index reader used as a format reference; it is not a Noita cipher source.

Reproduce read-only checks:
`uv run --no-project python -X utf8 -B experiments/local_installation/check.py`.
audit.json binds code/index/selection/extraction/source-rendered hashes and exact
coverage. Parser/inventory/selection scripts record their input/code hashes.
Sole analysis corpus remains the unchanged full1036symbols in data/corpus.json;
no analysis corpus was replaced and no plaintext, key, language or mechanism was
recovered. Source comparison is retrospective. N11/N12 remain unchanged.
