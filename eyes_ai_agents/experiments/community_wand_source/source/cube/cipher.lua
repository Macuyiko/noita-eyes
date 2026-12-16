local abc = require"alphabets"
local cube = require"cube"
local cipher = {}
local bet = abc.english:gsub("j", ""):gsub("v", "")
local state_to_bet = {}
local bet_to_state = {}
local rot_to_bet = {}
local bet_to_rot = {}
local i = 1
if #bet ~= 24 then
	error(string.format("alphabet order is %d ~= 24", #bet))
end
for _, rot in ipairs(cube.rotations) do
	local c = bet:sub(i, i)
	bet_to_rot[c] = rot.name
	rot_to_bet[rot.name] = c
	bet_to_state[c] = rot.state
	state_to_bet[rot.state] = c
	i = i + 1
end


function cipher.normalize (text)
	text = text:lower()
	text = text:gsub("j", "i"):gsub("v", "u")
	return abc.normalize(bet, text)
end


local
function rot (text, i)
	local c = text:sub(i, i)
	return bet_to_rot[c] or error(c)
end


local
function read (cube_)
	return state_to_bet[cube_:describe()]
end


local
function build (text, i)
	local c = text:sub(i, i)
	local state = bet_to_state[c] or error(c)
	return cube.cube_from(state)
end


local
function plain (rot)
	return rot_to_bet[rot]
end


function cipher:encipher (text)
	text = self.normalize(text)
	local result = ""
	local state = cube.new()
	for i=1, #text do
		state = state:apply(rot(text, i))
		result = result .. read(state)
	end
	return result
end


function cipher:decipher (text)
	local result = ""
	local state = cube.new()
	for i=1, #text do
		local rot = state:rotation_to(build(text, i):describe())
		result = result .. plain(rot)
		state = state:apply(rot)
	end
	return result
end


cipher.abc = bet
return cipher
