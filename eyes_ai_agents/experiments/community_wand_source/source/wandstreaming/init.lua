local cast = {}
local deck = {}
local wand = {}
local __action = {}
local __cast = {__index=cast}
local __deck = {__index=deck}
local __wand = {__index=wand}


function __action:__call (ctx)
	return ctx[self.func](ctx, table.unpack(self))
end


--- new_action(2, "take", 3) - create an action that takes additional 3 cards
--- new_action(10, "deal", 55) - create an action that deals (sums) value of 55
local function new_action (cost, func, ...)
	return setmetatable({cost=cost, func=func, ...}, __action)
end


local function new_take (cost, value)
	return new_action(cost, "take", value)
end


local function new_deal (cost, value)
	return new_action(cost, "deal", value)
end


local function shuffle (deck)
	local len = #deck
	local copy = {deck[1]}
	for i=2, len do
		copy[i] = deck[i]
	end
	for i=1, len do
		local pos = math.random(1, len)
		copy[i], copy[pos] = copy[pos], copy[i]
	end
	return copy
end


local function new_wand (deck)
	local shuffles = {}
	math.randomseed(55, 66)
	for i=1,83 do
		deck = shuffle(deck)
		table.insert(shuffles, deck)
	end
	return setmetatable(shuffles, __wand):reset()
end


local function new_cast (wand, budget)
	return setmetatable({wand=wand, budget=budget, value=0}, __cast)
end


function cast:deal (value)
	self.value = self.value + value
end


function cast:take (number)
	for i=1, number do
		local action = self.wand:next()
		if action and action.cost <= self.budget then
			action(self)
			self.budget = self.budget - action.cost
		end
	end
end


function wand:cast (budget, take, value)
	self.current_cast = new_cast(self, budget or 10)
	self.current_cast:deal(value or 0)
	self.current_cast:take(take or 1)
	return self.current_cast.value
end


function wand:reset ()
	self.current_shuffle = 1
	self.current_action = 1
	return self
end


function wand:next ()
	local shuffle = self[self.current_shuffle]
	local action = shuffle[self.current_action]
	self.current_action = self.current_action + 1
	if self.current_action > #shuffle then
		self.current_action = 1
		self.current_shuffle = self.current_shuffle + 1
		if self.current_shuffle > #self then
			self.current_shuffle = 1
		end
	end
	return action
end


return {wand=new_wand, action=new_action, take=new_take, deal=new_deal}
