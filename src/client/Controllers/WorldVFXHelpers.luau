--!strict
-- Shared client-only 3D VFX builders for NPCAnimatorController and TableVFXController (Pack 2).
-- Everything is anchored, non-colliding, non-queryable, and every transient has a fixed lifetime.
-- LowFXMode: no ParticleEmitters, a much lower transient cap; callers keep their CFrame animations.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)

local Helpers = {}

Helpers.MAX_TRANSIENT = 48
Helpers.MAX_TRANSIENT_LOWFX = 12

Helpers.Gold = Color3.fromHex("F5B841")
Helpers.Crimson = Color3.fromHex("C8261E")
Helpers.Cream = Color3.fromHex("FFF8EE")
Helpers.Jade = Color3.fromHex("2E8B57")
Helpers.Turquoise = Color3.fromHex("3FD8F5")
Helpers.Green = Color3.fromHex("4EE44E")
Helpers.RoyalBlue = Color3.fromHex("2B5BD7")
Helpers.Ember = Color3.fromHex("FF6A1F")

local SPARKLE_TEXTURE = "rbxasset://textures/particles/sparkles_main.dds"
local SMOKE_TEXTURE = "rbxasset://textures/particles/smoke_main.dds"
local FIRE_TEXTURE = "rbxasset://textures/particles/fire_main.dds"
Helpers.SparkleTexture = SPARKLE_TEXTURE
Helpers.SmokeTexture = SMOKE_TEXTURE
Helpers.FireTexture = FIRE_TEXTURE

local lowFX = false
local liveTransients = 0

function Helpers.SetLowFX(enabled: boolean)
	lowFX = enabled
end

function Helpers.IsLowFX(): boolean
	return lowFX
end

---------------------------------------------------------------------------
-- Plot geometry
---------------------------------------------------------------------------
local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

function Helpers.PlotOrigin(plotIndex: number): CFrame?
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return nil
	end
	return CFrame.new(info.Pos) * CFrame.Angles(0, if info.Side == 1 then 0 else math.pi, 0)
end

-- Floor slab height under a table. PadConfig is what PlotService builds from (0 / 14.5 / 28.5).
function Helpers.FloorBaseY(pad: any): number
	local y = PadConfig.GetTableAnchor(pad)[2]
	local floors = PadConfig.FLOOR_Y
	if y >= floors[3] - 2 then
		return floors[3]
	elseif y >= floors[2] - 2 then
		return floors[2]
	end
	return floors[1]
end

---------------------------------------------------------------------------
-- Easing + a tiny scheduler (one per controller, stepped from its Heartbeat)
---------------------------------------------------------------------------
function Helpers.OutQuad(a: number): number
	return 1 - (1 - a) * (1 - a)
end

function Helpers.OutBack(a: number): number
	local c = 1.70158
	local t = a - 1
	return 1 + (c + 1) * t * t * t + c * t * t
end

type Job = {
	Owner: Instance,
	Elapsed: number,
	Duration: number,
	Step: ((number) -> ())?,
	Done: (() -> ())?,
}

export type Scheduler = {
	Run: (owner: Instance, duration: number, step: ((number) -> ())?, done: (() -> ())?) -> (),
	Step: (dt: number) -> (),
}

-- A job is dropped as soon as its owner leaves the DataModel, so destroying a folder cancels its animation.
function Helpers.NewScheduler(): Scheduler
	local jobs: { Job } = {}
	return {
		Run = function(owner: Instance, duration: number, step: ((number) -> ())?, done: (() -> ())?)
			table.insert(jobs, {
				Owner = owner,
				Elapsed = 0,
				Duration = math.max(duration, 0.001),
				Step = step,
				Done = done,
			})
		end,
		Step = function(dt: number)
			local current = jobs
			jobs = {}
			for _, job in ipairs(current) do
				if job.Owner.Parent == nil then
					continue
				end
				job.Elapsed += dt
				local alpha = math.min(job.Elapsed / job.Duration, 1)
				local step = job.Step
				if step then
					local ok, err = pcall(step, alpha)
					if not ok then
						warn("[WorldVFX] step: " .. tostring(err))
						continue
					end
				end
				if alpha < 1 then
					table.insert(jobs, job)
				else
					local done = job.Done
					if done then
						local ok, err = pcall(done)
						if not ok then
							warn("[WorldVFX] done: " .. tostring(err))
						end
					end
				end
			end
		end,
	}
end

---------------------------------------------------------------------------
-- Primitives
---------------------------------------------------------------------------
function Helpers.Part(parent: Instance, size: Vector3, cf: CFrame, color: Color3, transparency: number?, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Transparency = transparency or 0
	p.Material = material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Parent = parent
	return p
end

-- Flat disc (Roblox cylinders run along X, so roll 90 degrees).
function Helpers.Disc(parent: Instance, pos: Vector3, radius: number, height: number, color: Color3, transparency: number?): Part
	local p = Helpers.Part(parent, Vector3.new(height, radius * 2, radius * 2), CFrame.new(pos) * CFrame.Angles(0, 0, math.pi / 2), color, transparency, Enum.Material.Neon)
	p.Shape = Enum.PartType.Cylinder
	return p
end

-- A true hollow ring from one invisible part + one adornment.
function Helpers.Ring(parent: Instance, pos: Vector3, radius: number, color: Color3, transparency: number?): (Part, CylinderHandleAdornment)
	local holder = Helpers.Part(parent, Vector3.new(0.1, 0.1, 0.1), CFrame.new(pos), color, 1)
	local ring = Instance.new("CylinderHandleAdornment")
	ring.Adornee = holder
	ring.CFrame = CFrame.Angles(math.pi / 2, 0, 0)
	ring.Radius = radius
	ring.InnerRadius = radius * 0.86
	ring.Height = 0.12
	ring.Color3 = color
	ring.Transparency = transparency or 0.2
	ring.Parent = holder
	return holder, ring
end

export type EmitterSpec = {
	Color: Color3,
	Rate: number?,
	Size: number?,
	Speed: number?,
	Lifetime: number?,
	Spread: number?,
	Lift: number?, -- upward (+) or downward (-) acceleration
	Texture: string?,
	Glow: number?,
}

-- Returns nil in LowFXMode, so no caller can accidentally add particles there.
function Helpers.Emitter(parent: BasePart, spec: EmitterSpec): ParticleEmitter?
	if lowFX then
		return nil
	end
	local size = spec.Size or 0.4
	local life = spec.Lifetime or 1.0
	local e = Instance.new("ParticleEmitter")
	e.Texture = spec.Texture or SPARKLE_TEXTURE
	e.Color = ColorSequence.new(spec.Color)
	e.Rate = spec.Rate or 0
	e.Size = NumberSequence.new(size, size * 0.3)
	e.Transparency = NumberSequence.new(0.15, 1)
	e.Lifetime = NumberRange.new(life * 0.7, life)
	local speed = spec.Speed or 2
	e.Speed = NumberRange.new(speed * 0.6, speed)
	local spread = spec.Spread or 25
	e.SpreadAngle = Vector2.new(spread, spread)
	e.Acceleration = Vector3.new(0, spec.Lift or 0, 0)
	e.LightEmission = spec.Glow or 0.5
	e.Parent = parent
	return e
end

-- Folder that destroys itself after `lifetime`. Returns nil when the global cap is reached.
function Helpers.Transient(parent: Instance, lifetime: number): Folder?
	local cap = if lowFX then Helpers.MAX_TRANSIENT_LOWFX else Helpers.MAX_TRANSIENT
	if liveTransients >= cap then
		return nil
	end
	liveTransients += 1
	local f = Instance.new("Folder")
	f.Name = "FX"
	f.Parent = parent
	task.delay(lifetime, function()
		liveTransients -= 1
		f:Destroy()
	end)
	return f
end

function Helpers.Burst(parent: Instance, pos: Vector3, count: number, spec: EmitterSpec)
	if lowFX then
		return
	end
	local life = spec.Lifetime or 1.0
	local f = Helpers.Transient(parent, life + 0.3)
	if not f then
		return
	end
	local holder = Helpers.Part(f, Vector3.new(0.6, 0.2, 0.6), CFrame.new(pos), spec.Color, 1)
	local e = Helpers.Emitter(holder, spec)
	if e then
		e:Emit(count)
	end
end

-- Cheap expanding glow used everywhere, including LowFXMode.
function Helpers.Flash(parent: Instance, pos: Vector3, radius: number, color: Color3)
	local f = Helpers.Transient(parent, 0.45)
	if not f then
		return
	end
	local ball = Helpers.Part(f, Vector3.one * radius * 0.4, CFrame.new(pos), color, 0.35, Enum.Material.Neon)
	ball.Shape = Enum.PartType.Ball
	TweenService:Create(ball, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * radius * 2,
		Transparency = 1,
	}):Play()
end

---------------------------------------------------------------------------
-- Themed builders
---------------------------------------------------------------------------
-- Stacked-disc golden dome + finial; the Model pivot sits at the rim centre.
function Helpers.Cloche(parent: Instance, cf: CFrame, radius: number): Model
	local model = Instance.new("Model")
	model.Name = "GoldenCloche"
	local function layer(y: number, r: number, h: number)
		local p = Helpers.Part(model, Vector3.new(h, r * 2, r * 2), cf * CFrame.new(0, y, 0) * CFrame.Angles(0, 0, math.pi / 2), Helpers.Gold, 0, Enum.Material.Metal)
		p.Shape = Enum.PartType.Cylinder
		p.Reflectance = 0.25
	end
	layer(radius * 0.06, radius * 1.08, radius * 0.12)
	layer(radius * 0.26, radius, radius * 0.28)
	layer(radius * 0.52, radius * 0.86, radius * 0.24)
	layer(radius * 0.72, radius * 0.62, radius * 0.18)
	layer(radius * 0.85, radius * 0.34, radius * 0.10)
	local knob = Helpers.Part(model, Vector3.one * radius * 0.3, cf * CFrame.new(0, radius * 1.02, 0), Helpers.Gold, 0, Enum.Material.Neon)
	knob.Shape = Enum.PartType.Ball
	Helpers.Ring(model, (cf * CFrame.new(0, radius * 1.2, 0)).Position, radius * 0.22, Helpers.Gold, 0)
	model.WorldPivot = cf
	model.Parent = parent
	return model
end

-- Arched broth beam plus a small tilted kettle. Removed after `duration`.
function Helpers.PourStream(parent: Instance, target: Vector3, color: Color3, golden: boolean, duration: number)
	local f = Helpers.Transient(parent, duration)
	if not f then
		return
	end
	local from = target + Vector3.new(1.3, 2.4, 0)
	local kettle = Helpers.Part(f, Vector3.new(0.9, 0.7, 0.7), CFrame.new(from) * CFrame.Angles(0, 0, math.rad(35)), Helpers.Gold, 0, Enum.Material.Metal)
	local drop = Helpers.Part(f, Vector3.new(0.1, 0.1, 0.1), CFrame.new(target), color, 1)
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(-0.5, 0, 0)
	a0.Parent = kettle
	local a1 = Instance.new("Attachment")
	a1.Parent = drop
	local beam = Instance.new("Beam")
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	beam.Color = ColorSequence.new(color, if golden then Helpers.Gold else color)
	beam.Width0 = 0.18
	beam.Width1 = 0.42
	beam.CurveSize0 = -1.2
	beam.CurveSize1 = 0.4
	beam.FaceCamera = true
	beam.LightEmission = 0.6
	beam.Transparency = NumberSequence.new(0.1)
	beam.Parent = drop
	Helpers.Burst(parent, target, if golden then 22 else 10, {
		Color = if golden then Helpers.Gold else color,
		Size = 0.3,
		Speed = 5,
		Lifetime = 0.7,
		Spread = 70,
		Lift = -12,
	})
end

function Helpers.WokFlame(parent: Instance, pos: Vector3, scale: number)
	Helpers.Flash(parent, pos, 1.6 * scale, Helpers.Ember)
	Helpers.Burst(parent, pos, math.floor(24 * scale), {
		Color = Helpers.Ember,
		Texture = FIRE_TEXTURE,
		Size = 1.4 * scale,
		Speed = 7 * scale,
		Lifetime = 0.7,
		Spread = 18,
		Lift = 6,
		Glow = 1,
	})
	Helpers.Burst(parent, pos + Vector3.new(0, 1, 0), math.floor(10 * scale), {
		Color = Helpers.Gold,
		Texture = SMOKE_TEXTURE,
		Size = 1.6 * scale,
		Speed = 3,
		Lifetime = 1.3,
		Spread = 30,
		Lift = 2,
	})
end

-- Translucent cone beam + spotlight. Returns a function that re-aims it.
function Helpers.Spotlight(parent: Instance, origin: Vector3, target: Vector3, color: Color3): (Vector3) -> ()
	local src = Helpers.Part(parent, Vector3.new(0.7, 0.7, 1), CFrame.lookAt(origin, target), color, 0, Enum.Material.Neon)
	local dst = Helpers.Part(parent, Vector3.new(0.1, 0.1, 0.1), CFrame.new(target), color, 1)
	local a0 = Instance.new("Attachment")
	a0.Parent = src
	local a1 = Instance.new("Attachment")
	a1.Parent = dst
	local beam = Instance.new("Beam")
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	beam.Color = ColorSequence.new(color)
	beam.Width0 = 0.5
	beam.Width1 = 4.5
	beam.FaceCamera = true
	beam.LightEmission = 0.8
	beam.Transparency = NumberSequence.new(0.45, 0.9)
	beam.Parent = src
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Front
	light.Color = color
	light.Range = 18
	light.Angle = 35
	light.Brightness = 3
	light.Parent = src
	return function(aim: Vector3)
		src.CFrame = CFrame.lookAt(origin, aim)
		dst.CFrame = CFrame.new(aim)
	end
end

-- Safe lookup of Pack 1's TableActivityVFX event; never blocks the caller or errors without it.
function Helpers.OnTableActivity(callback: (any) -> ())
	task.spawn(function()
		local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15)
		local ev = if folder then folder:WaitForChild("TableActivityVFX", 20) else nil
		if ev and ev:IsA("RemoteEvent") then
			ev.OnClientEvent:Connect(function(payload: any)
				if type(payload) == "table" and Helpers.PlotOrigin(payload.PlotIndex) then
					callback(payload)
				end
			end)
		end
	end)
end

function Helpers.WorldFolder(name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = Workspace
	return f
end

return Helpers
