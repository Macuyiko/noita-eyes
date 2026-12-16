--- Ensure that [[maybe_character]] is a byte value of an ASCII character.
local function byte (maybe_character)
	if type(maybe_character) == "string" then
		return string.byte(maybe_character)
	end
	if type(maybe_character) == "number" then
		return maybe_character
	end
	return nil
end


--- Create a new alphabet with [[definition]] containing terms [[definition.first]], [[definition.last]], and/or
--- [[definition.length]].
local function new (definition)
	local first = byte(definition.first) or 0
	local last = byte(definition.last) or first + (byte(definition.length) or 1) - 1
	local bet = ""
	for i=first, last do
		bet = bet .. string.char(i)
	end
	if bet == "" then
		return nil
	end
	return bet
end


--- Ensure [[str]] has only letters that are part of [[alphabet]].
local function normalize (alphabet, str)
	return (str:gsub("[^" .. alphabet .. "]", ""))
end


local alphabets = {
	new = new,
	normalize = normalize,
	digits = new{first="0", last="9"},
	english = new{first="a", last="z"},
	ENGLISH = new{first="A", last="Z"},
	ascii32 = new{first=32, length=83},
}
alphabets.english123 = alphabets.english .. alphabets.digits


--- Map each character in [[str]] to its value within [[alphabet]].
--- Value is equal to the offset of given character from the first letter
--- of given alphabet.  First letter is 0, second is 1, and so on until
--- alphabet size minus one.
function alphabets.to_values (alphabet, str)
	local values = {}
	local lookup = {}
	for i=1,#str do
		local c = str:sub(i, i)
		local v = lookup[c] or (alphabet:find(c, nil, true) - 1)
		lookup[c] = v
		values[i] = v
	end
	return values
end


--- alphabets.to_string (alphabet[, offset], values)
--- alphabets.to_string (alphabet[, offset], iterator, state, init)
---
--- Reverse operation to alphabets.to_values().  This function expects
--- offsets, values are in inclusive range from 0 to alphabet size
--- minus one.
---
--- Optionally, [[offset]] may be provided to offset the index of
--- retrieved letter, for example:
---
---     alphabets.to_string("abcdef", -1, {1, 2, 3})  --> "abc"
function alphabets.to_string (alphabet, ...)
	local offset, iter, state, init = ...
	if type(offset) == "number" then
		offset = 1 + offset
	else
		offset = 1
		iter, state, init = ...
	end
	if type(iter) == "table" then
		iter, state, init = ipairs(iter)
	end
	local str = ""
	for i, value in iter, state, init do
		str = str .. alphabet:sub(value + offset, value + offset)
	end
	return str
end


return alphabets
