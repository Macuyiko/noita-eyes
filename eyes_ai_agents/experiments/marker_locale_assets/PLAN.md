# Bounded installed-game lookup for a literal locale consumer

Motivation N247/N248: documented marker route displays!Fi, with a proposed
Finland/locale interpretation. This search asks whether selected installed
assets/native literal strings supply an AUTHORED CONSUMER of that notation.
It does not assume any such consumer must be in the shipped game; negative
lookup cannot refute an offline metadata convention or a private generator.

Read-only inputs: data.wak (knownSHA256c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3),
all immediate regular files in installed data/translations (directory listing
already inspected:2CSV and11XML; no fi filename), installed noita.exe and
noita_dev.exe at their previously recorded hashes. WAK index filename lookup
translation/localiz/language already gave0names; loose folder is separate and
must not be silently treated as absent because outside WAK.

Search budget once: exact ASCII tokens!Fi,!FI,Fi!,FI!,FI358 in all WAK members
with suffix.lua/.xml/.txt/.csv/.json/.frag/.vert/.glsl/.fx and all loose locale
files. No binary PNG matches used as text clues. Separately search case-
insensitive whole words fi_FI,fi-FI,Finnish,Suomi in these text inputs. For
native files search ONLY NUL-delimited exact tokens fi,fi_FI,fi-FI,!Fi,!FI,
Fi!,FI!,FI358,Finnish,Suomi (case-sensitive). Report exact byte offsets and
small context; no instruction following from file contents.

Read CSV first record with csv.reader for table language columns; parse XML
root attributes and direct child tags/text for locale definitions. No inference
from translated prose coincidences without a code/reference consumer.
Positive mechanics: synthetic marker strings must be found and substring-only
nativefi must fail NUL-delimiter test; native existing save literals
SecretsOfTheAllSeeing/ThreeEyesAreWatchingYou are fixed positive read controls,
not new Eyes clues. English locale en.xml and CSV English column are expected
asset path/schema controls. Exact lookup, no fitting/statistical null/p-value.

CapsWAK64MiB/native256MiB EACH/loosefolder8MiB; overcap=>UNKNOWN, no truncation.
No recursive game-wide source crawl, game/foreigncode execution, edits to
game/saves/settings, external messages or network. Full1036 sole corpus
data/corpus.json hashchecked and counted but unused: SOURCE-ONLY lookup, not
a new ciphertext experiment. Input hashes and all selection rules recorded.
All game-build provenance limitations remain: local files are not authenticated
as pristine or historical creator source. Independent checker reopens/hashbinds
all selected files, parses WAK with stream integers and checks string locations
with regular expressions instead of producer bytes.find.
