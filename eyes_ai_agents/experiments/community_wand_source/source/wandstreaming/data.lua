local abc = require "alphabets"
local hermetic = require "data.hermetic"
local ws = require "wandstreaming"
local deal, take = ws.deal, ws.take
local deck = {}
for i=1,83 do
	table.insert(deck, deal(i, i - 1))
end
local results = {}
local wand = ws.wand(deck)
for n, message in ipairs(hermetic) do
	results[n] = {}
	local values = abc.to_values(
		abc.english123,
		abc.normalize(abc.english123, message:lower()))
	wand:reset()
	local budget = 82
	local previous = 0
	for i, value in ipairs(values) do
		budget = budget + 3
		results[n][i] = wand:cast(budget, 3, value)
		budget = budget - value
		previous = value
	end
end
return results
