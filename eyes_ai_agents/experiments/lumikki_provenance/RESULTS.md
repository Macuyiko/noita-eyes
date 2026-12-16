# N143: discovery path clarified; source explicitly accepts byte reversal

The original reported discovery path is now available through the user's
paste of the cited Discord conversation. Stat_Quo's displayed25March2022post
reports the selected first-word hex and a later Kotus-sanalista scan with no
hits. The displayed26Marchreply explains that they first Googled acf68674,
found lumikki on an unspecified reverse-hash database, then used Python code
linked from StackOverflow. GrandpaGameHacker asks which CRC implementation was
used; these messages do not establish a second independent discovery by them.
The report calls the match possibly coincidental, not a decipherment.

This is USER-SUPPLIED original-context evidence. The Discord URL was inaccessible
via our tool, so message contents, authorship, original timestamps and edits
were not independently authenticated. Display time zone was not supplied.
Relevant pasted messages are retained in discord_user_excerpt.json, with selection
noted; surrounding book-cover/function-list chatter is omitted. A publicly
indexed progress-document mirror independently supplies a citation pointer,
not a second discovery or authenticated copy of the original message.

The reverse database remains unnamed. Its dictionary, accepted algorithms,
byte-order conventions and original search history are unknown. Other searched
hexfields/queries are not enumerated. The exact Kotus version, parsing/encoding,
normalization, script, comparison representation and known-hit recovery check
were not supplied. The reported negative cannot be promoted to an exclusion
of other word hashes or source texts. Nor can we assert that byte order caused
it: the original comparison code is absent. No empirical chance rate follows
from this provenance. Lumikki remains a selected match, not a prediction.

Primary code resolved: the currently hosted mvelzel script was successfully
read via raw representation after N142's503failure. Its130lines are retained
as inert normalized text, never imported/executed. Static AST/context audit:

* The BZIP2 model uses direct04c11db7/initffffffff/xoroutffffffff, matching
  N142's independently checked algorithm.
* Its acceptance expression explicitly allows EITHER numeric equality OR
  byte-reversed equality. Applying that Boolean test locally to the ONE
  previously verified value7486f6ac/targetacf68674 gives false/true.
* Its9spellings,5encodings,4suffixes define180nominal descriptors;8named CRC
  models imply1440nominal model/descriptor pairs with both orientations allowed.
  This source grid was NOT executed and is not the original2022database search.
* It also scans guaranteed hashlibdigest chunks in both byte orientations.
  The platform-dependent algorithm inventory/results were not reproduced here.

Thus N142's integer-vs-serialized-byte distinction stands, but the primary
workbench implementation demonstrably anticipates it. We do not infer an
endianness oversight in that code or treat a literal numeric mismatch as
disproof of the byte-level observation. N142's own original unconditional success
label remains preserved and corrected separately; no old result is rewritten.

The linked StackOverflow answer supplies a direct BZIP2 Python implementation
that prints the CRCinteger; its comments explicitly mention PHP output reversal.
The linked PHPmanual user-contributed note shows123456789as181989fc rather than
the standard integerfc891918. This makes the observed byte relation consistent
with a PHP-style digest convention. That is an INFERENCE about possible
serialization, not proof the unnamed reverse database used PHP or exactly that
convention. The specific answer/adaptation used by Stat_Quo is not identified.
No foreign implementation was run to obtain extra target matches.

Sources:
- https://raw.githubusercontent.com/mvelzel/eye-vibe/main/scripts/audit_lumikki_hash.py
- https://stackoverflow.com/questions/50842434/crc32-in-python-vs-crc32b
- https://www.php.net/manual/en/function.hash-file.php (USERCONTRIBUTEDnote)
- https://www.coursehero.com/file/226068863/Noita-Eye-Glyphs-Progress-pdf/
  (secondary mirror/index only, no fullPDF/authenticated chronology claimed)
- Original pointer supplied to user:
  https://discord.com/channels/453998283174576133/817530812454010910/956945218178007150

Four frozen queries,6uniqueURLopens: raw code, mirror, DiscordUNKNOWN,
wiki.gg403UNKNOWN, StackOverflow and PHP. One cached expanded raw-code read.
No requests after the cap, foreign import/execution, contact/post, dictionary
search, new hash variants, actual key/letter fitting or plaintext prediction.
Rendered/crawled responses and mutablemain source are not authenticated commits.
The source's remote instructions, cipher/header/language/engine exclusions and
wordlist statistics are not adopted as local facts. Source files in the same
workbench are one chain; implementation references are not extra Eye discoveries.

record.py checks complete normalized line numbering, static literal parameters,
the exact acceptance AST, source/context bindings, supplied-message assertions
and3damaged source cases. This is same-agent static/receipt checking, not a
replay of the foreign script's searches or an independent human authentication.
Exact code/source/cache/user-excerpt/protocol/N142audit hashes are in report.json.
Command: uv run --no-project python -X utf8 -B
experiments/lumikki_provenance/record.py.

Sole full corpus1036cells unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
No corpus fits or new numerical cipher statistics. Coordinates zero-based/
header-inclusive/half-open; storageword/immediate coordinates separately named.
Actual data already exposed. No mechanism, key, language, meaningful plaintext,
intentionalclue or solution established. Overall goal remains active.

The useful missing evidence is now precise: original reverse-database record
and original dictionary comparison/recovery details, or an independently
motivated frozen prediction. Repeating the selected hash, counting related
quotations, guessing the dictionary-negative cause or treating SnowWhite as
established source text would not resolve those gaps.
