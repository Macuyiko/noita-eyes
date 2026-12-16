local vec3 = require"cpml".vec3


local
function rad (deg)
	return deg * (math.pi / 180)
end


local cube = {}
local cube_ = {}


local
function new_cube (def)
	return setmetatable(def or {
		a=vec3.unit_x,
		b=vec3.unit_y,
		c=vec3.unit_z,
	}, cube_)
end


function cube_:__index (k)
	return
		cube.fs[k] or
		cube.cs[k] or
		cube.es[k] or
		cube[k]
end


function cube:rotate (...)
	return new_cube{
		a=vec3.rotate(self.a, ...),
		b=vec3.rotate(self.b, ...),
		c=vec3.rotate(self.c, ...),
	}
end


function cube:i ()
	return new_cube{
		a=self.a,
		b=self.b,
		c=self.c,
	}
end


local
function f (axis)
	return function (d, x)
		if x ~= 1 and x ~= 2 and x ~= 3 then
			error"f"
		end
		return d:rotate(rad(90 * x), axis)
	end
end


local
function c (axis)
	return function (d, x)
		if x ~= 1 and x ~= 2 then
			error"c"
		end
		return d:rotate(rad(120 * x), axis)
	end
end


local
function e (axis)
	return function (d)
		return d:rotate(rad(180), axis)
	end
end


cube.fs = {
	{name="f1", func=f(vec3.unit_x)},
	{name="f2", func=f(vec3.unit_y)},
	{name="f3", func=f(vec3.unit_z)},
}
cube.cs = {
	{name="c1", func=c(vec3.new( 1,  1,  1))},
	{name="c2", func=c(vec3.new(-1,  1,  1))},
	{name="c3", func=c(vec3.new( 1, -1,  1))},
	{name="c4", func=c(vec3.new( 1,  1, -1))},
}
cube.es = {
	{name="e1", func=e(vec3.new( 0,  1,  1))},
	{name="e2", func=e(vec3.new( 0, -1,  1))},
	{name="e3", func=e(vec3.new( 1,  0,  1))},
	{name="e4", func=e(vec3.new(-1,  0,  1))},
	{name="e5", func=e(vec3.new( 1,  1,  0))},
	{name="e6", func=e(vec3.new(-1,  1,  0))},
}


local
function nz (v)
	if v > 0.5 then
		return "+"
	end
	if v < -0.5 then
		return "-"
	end
end


function cube:read (axis)
	local a = nz(self.a[axis])
	local b = nz(self.b[axis])
	local c = nz(self.c[axis])
	if a and not b and not c then
		if a == "+" then
			return "12"
		end
		return "21"
	end
	if not a and b and not c then
		if b == "+" then
			return "34"
		end
		return "43"
	end
	if not a and not b and c then
		if c == "+" then
			return "56"
		end
		return "65"
	end
	error(string.format("cube:read(%q)", axis))
end


--- Read state of cube as "123456" register.
function cube:describe ()
	return string.format(
		"%s%s%s",
		self:read"x",
		self:read"y",
		self:read"z")
end


local rotations = {{name="i", state="123456"}}
local lookup_rotation = {["123456"]="i"}
local lookup_apply = {i=cube.i}
for _, t in ipairs(cube.fs) do
	local func = t.func
	for i=1,3 do
		local full_name = string.format("%s(%d)", t.name, i)
		local state = func(new_cube(), i):describe()
		lookup_rotation[state] = full_name
		rotations[#rotations + 1] = {name=full_name, state=state}
		lookup_apply[full_name] = function (self)
			return func(self, i)
		end
	end
end
for _, t in ipairs(cube.cs) do
	local func = t.func
	for i=1,2 do
		local full_name = string.format("%s(%d)", t.name, i)
		local state = func(new_cube(), i):describe()
		lookup_rotation[state] = full_name
		rotations[#rotations + 1] = {name=full_name, state=state}
		lookup_apply[full_name] = function (self)
			return func(self, i)
		end
	end
end
for _, t in ipairs(cube.es) do
	local state = t.func(new_cube()):describe()
	lookup_rotation[state] = t.name
	rotations[#rotations + 1] = {name=t.name, state=state}
	lookup_apply[t.name] = t.func
end


--- Apply a [[rotation]] to the cube, where rotation is as returned
--- by :identity().
function cube:apply (rotation)
	local func =
		lookup_apply[rotation] or
		error(string.format("cube:apply(%q)", rotation))
	return func(self)
end


--- cube_from(state)
--- cube_from(rotation)
local
function cube_from (x)
	if lookup_rotation[x] then
		return new_cube():apply(lookup_rotation[x])
	end
	if lookup_apply[x] then
		return new_cube():apply(x)
	end
end


local lookup_prev = {}
for prev, _ in pairs(lookup_rotation) do
	local x = cube_from(prev)
	for rotation, func in pairs(lookup_apply) do
		local next = func(x):describe()
		if not lookup_prev[next] then
			lookup_prev[next] = {}
		end
		lookup_prev[next][prev] = rotation
	end
end


--- Find rotation that would translate [[base]] to [[result]].
local
function rotation_from (base, result)
	return lookup_prev[result][base]
end


function cube:rotation_from (base)
	return rotation_from(base, self:describe())
end


function cube:rotation_to (result)
	return rotation_from(self:describe(), result)
end


cube_.__tostring = cube.describe
return setmetatable({
	new=new_cube,
	cube_from=cube_from,
	rotation_from=rotation_from,
	rotations=rotations,
}, cube_)
