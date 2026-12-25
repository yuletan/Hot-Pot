--!strict
-- Client-Side Zero-Humanoid NPC, Table Service Choreography, VIP Ceremony, Staff Motion & Pot Ambience
-- * v2.2 72 x 60 plots: X = +-53, Z = -72 / 0 / +72. Floor heights come from PadConfig (0 / 14.5 / 28.5).
-- * Every table owns ONE folder. Runners, pots, dishes, cloche, guests and FX live inside it, so a new
--   SeatParty (or clear) destroys the folder and cancels every animation that belongs to it.
-- * Zero Roblox Humanoids or PathfindingService calls on either server or client!

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local PotConfig = require(Shared.Config.PotConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local Remotes = require(Shared.Net.Remotes)
local FX = require(script.Parent.WorldVFXHelpers)

local MAX_RUNNERS = 12
local MAX_RUNNERS_LOWFX = 4
local MAX_STEAM_PER_PLOT = 18
local CHOREO_CULL_DIST = 220
local STAFF_CULL_DIST = 180

-- A movable asset; Lift raises greybox Parts whose pivot is their centre.
type Prop = { Inst: PVInstance, Lift: number }
type Carried = { Prop: Prop, Offset: CFrame }
type TableRec = {
	Key: string,
	Folder: Folder,
	Plot: number,
	Pad: any,
	Origin: CFrame,
	Top: CFrame,
	Scale: number,
	PotTier: number,
	IsVIP: boolean,
	Seats: number,
	Path: { Vector3 },
	Pot: Prop?,
	Dish: Prop?,
	SurfaceY: number,
	Broth: Part?,
	Ambient: Folder?,
	Halo: { Part },
	Hidden: { BasePart },
	Bear: { { Part: BasePart, Base: CFrame } },
	Landed: boolean,
	WantPour: boolean,
	ByPlayer: boolean,
	Poured: boolean,
	Clearing: boolean,
}
type StaffAnim = {
	Role: string,
	Body: Prop,
	Base: CFrame,
	Acc: Prop?,
	AccRel: CFrame,
	Clock: number,
	LastCycle: number,
	Mask: Part?,
	Cape: Part?,
}

type StreetWalker = {
	Root: Instance,
	IsModel: boolean,
	BaseY: number,
	LaneX: number,
	DirZ: number,
	PosZ: number,
	Speed: number,
	BobPhase: number,
}

type ShimmerAgent = {
	Part: BasePart,
	FromPos: Vector3,
	ToPos: Vector3,
	Elapsed: number,
	Duration: number,
	Followers: { { Part: BasePart, Offset: Vector3 } },
}

type DropoffTaxi = {
	Root: Instance,
	IsModel: boolean,
	HalfHeight: number,
	Side: number,
	CurbX: number,
	StopZ: number,
	Elapsed: number,
	TotalDur: number,
	SpawnedDiners: boolean,
	PlotIndex: number,
}

local NPCAnimatorController = {}

local npcFolder: Folder
local staffFolder: Folder
local serviceFolder: Folder
local streetWalkers: { StreetWalker } = {}
local activeTrips: { ShimmerAgent } = {}
local activeTaxis: { DropoffTaxi } = {}
local tables: { [string]: TableRec } = {}
local runners: { Folder } = {}
local animatedStaff: { StaffAnim } = {}
local staticPotCache: { [string]: { Parts: { BasePart }, At: number } } = {}
local scheduler = FX.NewScheduler()
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local lastStaffSignature = ""
local staffPlot: number? = nil
local cookSurgeUntil = 0
local bianLianUntil = 0
local sawTableClearing = false

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

local STAFF_STATIONS = {
	Cook = { Offset = Vector3.new(27.5, 0, 8.5), YawDeg = 90 },
	Server = { Offset = Vector3.new(-8.0, 0, 0.0), YawDeg = 0 },
	Manager = { Offset = Vector3.new(-24.5, 0, -10.0), YawDeg = 180 },
	Performer = { Offset = Vector3.new(0.0, 1.2, 24.25), YawDeg = 0 },
}

local function currentLOD(): AssetCatalog.LODTier
	return AssetCatalog.GetPreferredLOD(lowFXMode, isTouchOnly)
end

local plotOrigin = FX.PlotOrigin

local function place(prop: Prop, cf: CFrame)
	prop.Inst:PivotTo(cf * CFrame.new(0, prop.Lift, 0))
end

local function eachPart(inst: Instance, fn: (BasePart) -> ())
	if inst:IsA("BasePart") then
		fn(inst)
	end
	for _, d in ipairs(inst:GetDescendants()) do
		if d:IsA("BasePart") then
			fn(d)
		end
	end
end

local function setFade(inst: Instance, amount: number)
	eachPart(inst, function(p)
		p.LocalTransparencyModifier = amount
	end)
end

-- Returns a function that rescales a prop relative to its current size.
local function scaler(prop: Prop): (number) -> ()
	local inst = prop.Inst
	local lift = prop.Lift
	if inst:IsA("Model") then
		local base = inst:GetScale()
		return function(f: number)
			inst:ScaleTo(base * math.max(f, 0.05))
		end
	end
	local part = inst :: BasePart
	local size = part.Size
	return function(f: number)
		part.Size = size * math.max(f, 0.05)
		prop.Lift = lift * f
	end
end

-- Tries each asset id as an imported model, then builds a greybox Part from the first catalogued id.
local function spawnProp(assetIds: { string }, cf: CFrame, parent: Instance, scaleVal: number): Prop
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	for _, assetId in ipairs(assetIds) do
		local template = AssetCatalog.FindTemplate(assetFolder, assetId, currentLOD())
		if template and (template:IsA("Model") or template:IsA("BasePart")) then
			local clone = (template :: Instance):Clone()
			clone.Name = assetId
			eachPart(clone, function(p)
				p.Anchored = true
				p.CanCollide = false
				p.CanQuery = false
				p.CanTouch = false
			end)
			local pv = clone :: PVInstance
			if math.abs(scaleVal - 1) > 0.001 then
				if clone:IsA("Model") then
					clone:ScaleTo(clone:GetScale() * scaleVal)
				elseif clone:IsA("BasePart") then
					clone.Size *= scaleVal
				end
			end
			pv:PivotTo(cf)
			clone.Parent = parent
			return { Inst = pv, Lift = 0 }
		end
	end

	local id = assetIds[1]
	local entry: AssetCatalog.AssetEntry? = nil
	for _, assetId in ipairs(assetIds) do
		entry = AssetCatalog.Get(assetId)
		if entry then
			id = assetId
			break
		end
	end
	local raw = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(2, 4, 2)
	local size = raw * scaleVal
	local lift = if entry and entry.PivotNote == "flange_y0" then 0 else size.Y * 0.5
	local color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("8B1E14")
	local p = FX.Part(parent, size, cf * CFrame.new(0, lift, 0), color)
	p.Name = id
	return { Inst = p, Lift = lift }
end

local function makeDinerCapsule(color: Color3): Part
	local p = FX.Part(npcFolder, Vector3.new(1.5, 4.2, 1.5), CFrame.new(), color)
	return p
end

local function nearCamera(pos: Vector3, dist: number): boolean
	local cam = Workspace.CurrentCamera
	return cam == nil or (cam.CFrame.Position - pos).Magnitude <= dist
end

---------------------------------------------------------------------------
-- Runners and waypoint walking
---------------------------------------------------------------------------
local function newRunner(rec: TableRec): Folder?
	for i = #runners, 1, -1 do
		if runners[i].Parent == nil then
			table.remove(runners, i)
		end
	end
	if #runners >= (if lowFXMode then MAX_RUNNERS_LOWFX else MAX_RUNNERS) then
		return nil
	end
	local f = Instance.new("Folder")
	f.Name = "Runner"
	f.Parent = rec.Folder
	table.insert(runners, f)
	return f
end

local function pathAt(points: { Vector3 }, alpha: number): (Vector3, Vector3)
	local total = 0
	for i = 2, #points do
		total += (points[i] - points[i - 1]).Magnitude
	end
	local want = total * alpha
	local dir = Vector3.new(0, 0, -1)
	for i = 2, #points do
		local seg = points[i] - points[i - 1]
		local len = seg.Magnitude
		if len > 0.01 then
			dir = seg.Unit
			if want <= len then
				return points[i - 1] + dir * want, dir
			end
			want -= len
		end
	end
	return points[#points], dir
end

local function walk(owner: Instance, items: { Carried }, points: { Vector3 }, duration: number, done: (() -> ())?)
	scheduler.Run(owner, duration, function(a: number)
		local pos, dir = pathAt(points, a * a * (3 - 2 * a))
		local bob = math.abs(math.sin(a * duration * 9)) * 0.18
		local cf = CFrame.lookAt(pos, pos + Vector3.new(dir.X, 0, dir.Z + 0.0001)) + Vector3.new(0, bob, 0)
		for _, it in ipairs(items) do
			if it.Prop.Inst.Parent then
				place(it.Prop, cf * it.Offset)
			end
		end
	end, done)
end

local function reversed(points: { Vector3 }): { Vector3 }
	local out: { Vector3 } = {}
	for i = #points, 1, -1 do
		table.insert(out, points[i])
	end
	return out
end

-- Kitchen Pass (floor 1) or Express Elevator (floors 2/3) -> central aisle -> table edge.
local function servicePath(origin: CFrame, pad: any, scaleVal: number): { Vector3 }
	local anchor = PadConfig.GetTableAnchor(pad)
	local floorY = FX.FloorBaseY(pad)
	local x, z = anchor[1], anchor[3]
	local elev = PadConfig.ELEVATOR_POS
	local standOff = 1.2 * scaleVal + 2.6
	local locals: { Vector3 }
	if pad.RoomType == "Presidential" then
		-- Enter the water pavilion through its west double doors, then step up onto the dais.
		locals = {
			Vector3.new(elev[1], floorY, elev[3]),
			Vector3.new(2, floorY, elev[3]),
			Vector3.new(2, floorY, 0),
			Vector3.new(x - standOff, anchor[2], z),
		}
	else
		local start = if floorY < 1 then Vector3.new(27.5, 0, 8.5) else Vector3.new(elev[1], floorY, elev[3])
		local side = if z >= 0 then 1 else -1
		locals = {
			start,
			Vector3.new(start.X, floorY, 0),
			Vector3.new(x, floorY, 0),
			Vector3.new(x, floorY, z - side * standOff),
		}
	end
	local out: { Vector3 } = {}
	for _, v in ipairs(locals) do
		table.insert(out, (origin:PointToWorldSpace(v)))
	end
	return out
end

local function rimCF(rec: TableRec): CFrame
	return rec.Top * CFrame.new(2.1 * rec.Scale * 0.85, 0, 1.2 * rec.Scale * 0.85)
end

---------------------------------------------------------------------------
-- PlotService already mounts a static pot in each table well. Hide it (client-only) while a live
-- pot is in service, so the drop-in lands in an empty well. No match = nothing happens.
---------------------------------------------------------------------------
local function hideStaticPot(rec: TableRec)
	local cached = staticPotCache[rec.Key]
	if not cached or (#cached.Parts == 0 and os.clock() - cached.At > 30) then
		local found: { BasePart } = {}
		local plots = Workspace:FindFirstChild("TycoonPlots")
		if plots then
			for _, plot in ipairs(plots:GetChildren()) do
				if tonumber(string.match(plot.Name, "%d+")) == rec.Plot then
					for _, d in ipairs(plot:GetDescendants()) do
						if string.match(d.Name, "^Pot_0") and (d:IsA("Model") or d:IsA("BasePart")) then
							local delta = (d :: PVInstance):GetPivot().Position - rec.Top.Position
							if math.abs(delta.X) < 0.7 and math.abs(delta.Z) < 0.7 and math.abs(delta.Y) < 1.6 then
								eachPart(d, function(p)
									table.insert(found, p)
								end)
							end
						end
					end
				end
			end
		end
		cached = { Parts = found, At = os.clock() }
		staticPotCache[rec.Key] = cached
	end
	local parts = (cached :: { Parts: { BasePart }, At: number }).Parts
	for _, p in ipairs(parts) do
		p.LocalTransparencyModifier = 1
	end
	rec.Hidden = parts
end

---------------------------------------------------------------------------
-- Broth pour + simmering ambience
---------------------------------------------------------------------------
local function steamCount(plot: number): number
	local n = 0
	for _, r in pairs(tables) do
		if r.Plot == plot and r.Ambient and r.Ambient.Parent then
			n += 1
		end
	end
	return n
end

local function startAmbient(rec: TableRec)
	if lowFXMode or rec.Clearing or not rec.Poured or steamCount(rec.Plot) >= MAX_STEAM_PER_PLOT then
		return
	end
	if rec.Ambient and rec.Ambient.Parent then
		return
	end
	local f = Instance.new("Folder")
	f.Name = "Ambient"
	f.Parent = rec.Folder
	rec.Ambient = f
	local surface = rec.Top.Position + Vector3.new(0, rec.SurfaceY + 0.1, 0)
	local holder = FX.Part(f, Vector3.new(1.4, 0.1, 1.4) * rec.Scale, CFrame.new(surface), FX.Cream, 1)
	FX.Emitter(holder, {
		Color = if rec.PotTier >= 5 then FX.Gold else FX.Cream,
		Texture = FX.SmokeTexture,
		Rate = 4 + rec.PotTier % 3,
		Size = 0.8 * rec.Scale,
		Speed = 1.4,
		Lifetime = 1.6,
		Spread = 12,
		Lift = 0.6,
		Glow = 0.2,
	})
	if rec.PotTier == 4 then
		FX.Emitter(holder, { Color = FX.Ember, Rate = 3, Size = 0.18, Speed = 2.6, Lifetime = 0.9, Spread = 35, Glow = 1 })
	elseif rec.PotTier >= 5 then
		table.clear(rec.Halo)
		for _ = 1, 10 do
			local bead = FX.Part(f, Vector3.new(0.28, 0.14, 0.5), CFrame.new(surface), FX.Gold, 0.1, Enum.Material.Neon)
			table.insert(rec.Halo, bead)
		end
	end
end

-- Uses named "Bear" parts from the GLB; greybox pots get a tiny stand-in topper.
local function setupBear(rec: TableRec)
	local pot = rec.Pot
	if rec.PotTier ~= 4 or not pot then
		return
	end
	eachPart(pot.Inst, function(p)
		if string.find(p.Name, "Bear") and p ~= pot.Inst then
			table.insert(rec.Bear, { Part = p, Base = p.CFrame })
		end
	end)
	if #rec.Bear == 0 and pot.Inst:IsA("BasePart") then
		local base = rec.Top * CFrame.new(0, rec.SurfaceY + 0.3, 0)
		local color = Color3.fromHex("FFE3A3")
		for _, spec in ipairs({ { 0, 0, 0.75 }, { -0.3, 0.35, 0.32 }, { 0.3, 0.35, 0.32 } }) do
			local cf = base * CFrame.new(spec[1], spec[2], 0)
			local ball = FX.Part(rec.Folder, Vector3.one * spec[3], cf, color)
			ball.Shape = Enum.PartType.Ball
			table.insert(rec.Bear, { Part = ball, Base = cf })
		end
	end
end

local function pour(rec: TableRec, byPlayer: boolean)
	if rec.Poured or rec.Clearing then
		return
	end
	if not rec.Landed then
		rec.WantPour = true
		rec.ByPlayer = rec.ByPlayer or byPlayer
		return
	end
	rec.Poured = true
	local target = rec.Top.Position + Vector3.new(0, rec.SurfaceY, 0)
	local color = if rec.PotTier >= 4 then FX.Crimson else Color3.fromHex("E8922C")
	FX.PourStream(rec.Folder, target, color, byPlayer, 0.65)
	scheduler.Run(rec.Folder, 0.65, nil, function()
		if rec.Clearing then
			return
		end
		rec.Broth = FX.Disc(rec.Folder, target, 0.9 * rec.Scale, 0.06, color, 0.5)
		if byPlayer then
			FX.Flash(rec.Folder, target, 1.6 * rec.Scale, FX.Gold)
		end
		setupBear(rec)
		startAmbient(rec)
	end)
end

local function land(rec: TableRec)
	rec.Landed = true
	if rec.WantPour then
		pour(rec, rec.ByPlayer)
	else
		-- Safety net if PourSoup is never received.
		scheduler.Run(rec.Folder, 6, nil, function()
			pour(rec, false)
		end)
	end
end

local function dropPot(rec: TableRec)
	local pot = rec.Pot
	if not pot then
		land(rec)
		return
	end
	scheduler.Run(rec.Folder, 0.45, function(a: number)
		place(pot, rec.Top * CFrame.new(0, 1.4 * (1 - FX.OutBack(a)), 0))
	end, function()
		land(rec)
	end)
end

---------------------------------------------------------------------------
-- VIP Grand Cloche ceremony
---------------------------------------------------------------------------
local function cheerGuests(rec: TableRec)
	local pieces: { any }? = rec.Pad.ModularPieces
	if lowFXMode or not pieces then
		return
	end
	local guests: { { Part: Part, Base: CFrame } } = {}
	for _, piece: any in ipairs(pieces :: { any }) do
		if #guests < 8 and string.match(piece.AssetId, "^Seat_") and piece.PlotRelative then
			local o = piece.Offset
			local cf = rec.Origin * CFrame.new(o[1], o[2] + 3, o[3])
			local color = if #guests % 2 == 0 then FX.Crimson else FX.Gold
			table.insert(guests, { Part = FX.Part(rec.Folder, Vector3.new(1.2, 2.4, 1.2), cf, color), Base = cf })
		end
	end
	scheduler.Run(rec.Folder, 1.4, function(a: number)
		local hop = math.abs(math.sin(a * math.pi * 3)) * 0.8
		for _, g in ipairs(guests) do
			g.Part.CFrame = g.Base + Vector3.new(0, hop, 0)
			g.Part.Transparency = math.clamp((a - 0.75) * 4, 0, 1)
		end
	end, function()
		for _, g in ipairs(guests) do
			g.Part:Destroy()
		end
	end)
end

local function reveal(rec: TableRec, cloche: Model)
	local rim = rimCF(rec)
	local dish = rec.Dish
	local from = cloche:GetPivot()
	scheduler.Run(rec.Folder, 0.3, function(a: number)
		cloche:PivotTo(from:Lerp(rim, FX.OutQuad(a)))
		if dish then
			place(dish, rim)
		end
	end, function()
		local center = rim.Position + Vector3.new(0, 0.8, 0)
		local grow = if dish then scaler(dish) else nil
		if dish then
			setFade(dish.Inst, 0)
		end
		if lowFXMode then
			FX.Flash(rec.Folder, center, 2.4, FX.Gold)
		else
			FX.Flash(rec.Folder, center, 3, FX.Gold)
			FX.Burst(rec.Folder, center, 30, {
				Color = Color3.fromHex("FFE9B0"),
				Texture = FX.SmokeTexture,
				Size = 2,
				Speed = 5,
				Lifetime = 1.4,
				Spread = 180,
				Lift = -2,
			})
			FX.Burst(rec.Folder, center, 24, { Color = FX.Gold, Size = 0.45, Speed = 9, Lifetime = 0.8, Spread = 180 })
			local holder, ring = FX.Ring(rec.Folder, center, 1, FX.Gold, 0.1)
			scheduler.Run(holder, 0.6, function(a: number)
				ring.Radius = 1 + 4 * a
				ring.InnerRadius = ring.Radius * 0.92
				ring.Transparency = a
			end, function()
				holder:Destroy()
			end)
		end
		if rec.Seats >= 8 then
			cheerGuests(rec)
		end
		scheduler.Run(rec.Folder, 0.55, function(a: number)
			local e = FX.OutQuad(a)
			cloche:PivotTo(rim * CFrame.new(0, 2.2 * e, 0) * CFrame.Angles(0, 0, math.rad(18) * e))
			if grow and not lowFXMode then
				grow(0.3 + 0.7 * FX.OutBack(a))
			end
		end, function()
			scheduler.Run(rec.Folder, 0.6, function(a: number)
				setFade(cloche, math.clamp((a - 0.4) / 0.6, 0, 1))
			end, function()
				cloche:Destroy()
			end)
		end)
	end)
end

---------------------------------------------------------------------------
-- SeatParty delivery run
---------------------------------------------------------------------------
local function deliver(rec: TableRec, potModel: string, dishIds: { string })
	local runner = if nearCamera(rec.Top.Position, CHOREO_CULL_DIST) then newRunner(rec) else nil
	if not runner then
		-- Over the runner cap or far off-screen: place instantly.
		local placed = spawnProp({ potModel }, rec.Top, rec.Folder, rec.Scale)
		rec.Pot = placed
		rec.Dish = spawnProp(dishIds, rimCF(rec), rec.Folder, 1.0)
		rec.SurfaceY = if placed.Inst:IsA("BasePart") then placed.Inst.Size.Y * 0.5 + 0.04 else 0.08
		land(rec)
		return
	end

	local points = rec.Path
	local startCF = CFrame.new(points[1])
	local floorY = FX.FloorBaseY(rec.Pad)
	local bodyIds = { "StaffAnchor_Lv01_Rookie" }
	if not rec.IsVIP and floorY > 20 then
		bodyIds = { "Prop_RollingSideCart", "Prop_RollingCart" }
	elseif not rec.IsVIP and floorY > 1 then
		bodyIds = { "Prop_DeliveryRobot" }
	end
	local body = spawnProp(bodyIds, startCF, runner, 1.0)
	local pot = spawnProp({ potModel }, startCF, rec.Folder, rec.Scale)
	local dish = spawnProp(dishIds, startCF, rec.Folder, 1.0)
	rec.Pot = pot
	rec.Dish = dish
	rec.SurfaceY = if pot.Inst:IsA("BasePart") then pot.Inst.Size.Y * 0.5 + 0.04 else 0.08

	local carried: { Carried } = {
		{ Prop = body, Offset = CFrame.new() },
		{ Prop = pot, Offset = CFrame.new(0, 3.4, -2.2) },
		{ Prop = dish, Offset = CFrame.new(-2.4, 3.4, -1.2) },
	}
	local cloche: Model? = nil
	if rec.IsVIP then
		local radius = if rec.Scale > 1.5 then 1.9 else 1.6
		local model = FX.Cloche(rec.Folder, startCF, radius)
		cloche = model
		setFade(dish.Inst, 1)
		table.insert(carried, { Prop = { Inst = model, Lift = 0 }, Offset = CFrame.new(-2.4, 3.4, -1.2) })
		local aura = FX.Ring(runner, points[1], 1.7, FX.Gold, 0.15)
		if not lowFXMode then
			local light = Instance.new("PointLight")
			light.Color = FX.Gold
			light.Range = 10
			light.Parent = aura
		end
		table.insert(carried, { Prop = { Inst = aura :: PVInstance, Lift = 0 }, Offset = CFrame.new(0, 0.15, 0) })
	end
	for _, it in ipairs(carried) do
		place(it.Prop, startCF * it.Offset)
	end

	local function arrive()
		-- Hand-off: the runner keeps only its own body/aura and walks off.
		local leaving: { Carried } = { carried[1] }
		if cloche then
			table.insert(leaving, carried[#carried])
		end
		dropPot(rec)
		if cloche then
			reveal(rec, cloche)
		else
			local from = dish.Inst:GetPivot() * CFrame.new(0, -dish.Lift, 0)
			scheduler.Run(rec.Folder, 0.3, function(a: number)
				place(dish, from:Lerp(rimCF(rec), FX.OutQuad(a)))
			end)
		end
		local back = { points[#points], points[#points - 1] }
		walk(runner, leaving, back, 0.6, function()
			runner:Destroy()
		end)
	end

	if floorY > 1 then
		-- 0.4s Gold Lantern shimmer out of the Express Elevator.
		for _, it in ipairs(carried) do
			setFade(it.Prop.Inst, 1)
		end
		FX.Flash(rec.Folder, points[1] + Vector3.new(0, 3, 0), 3, FX.Gold)
		scheduler.Run(runner, 0.4, nil, function()
			for _, it in ipairs(carried) do
				if it.Prop ~= dish or not rec.IsVIP then
					setFade(it.Prop.Inst, 0)
				end
			end
			walk(runner, carried, points, 1.4, arrive)
		end)
	else
		walk(runner, carried, points, 1.8, arrive)
	end
end

local function removeTable(rec: TableRec)
	if tables[rec.Key] == rec then
		tables[rec.Key] = nil
	end
	-- Restored synchronously (not via Destroying) so a following SeatParty can hide it again.
	for _, p in ipairs(rec.Hidden) do
		p.LocalTransparencyModifier = 0
	end
	rec.Folder:Destroy()
end

local function seatTable(ev: any)
	local plot: number = ev.PlotIndex
	local origin = plotOrigin(plot)
	local pad = PadConfig.ById[ev.TableId]
	local key = tostring(plot) .. "_" .. ev.TableId
	local old = tables[key]
	if old then
		removeTable(old)
	end
	if not origin or not pad or type(ev.PotModel) ~= "string" then
		return
	end

	local anchor = PadConfig.GetTableAnchor(pad)
	local topY = ev.TableTopY or PotConfig.GetTableTopYForRoomType(pad.RoomType)
	local scaleVal = ev.PotScale or PotConfig.GetScaleForRoomType(pad.RoomType)
	local potTier = ev.PotTier or tonumber(string.match(ev.PotModel, "Pot_0(%d)")) or 1
	local isVIP: boolean
	if ev.IsVIP ~= nil then
		isVIP = ev.IsVIP == true
	else
		local room = pad.RoomType
		isVIP = room == "VIP" or room == "Banquet" or room == "Rooftop" or room == "Presidential"
			or ev.DishRarity == "Legendary" or ev.DishRarity == "Mythic" or potTier >= 4
	end

	local folder = Instance.new("Folder")
	folder.Name = "Service_" .. key
	folder.Parent = serviceFolder
	local rec: TableRec = {
		Key = key,
		Folder = folder,
		Plot = plot,
		Pad = pad,
		Origin = origin,
		-- Floor slab + tabletop height (the Presidential 4.61 already includes its plinth).
		Top = origin * CFrame.new(anchor[1], FX.FloorBaseY(pad) + topY, anchor[3]),
		Scale = scaleVal,
		PotTier = potTier,
		IsVIP = isVIP,
		Seats = ev.Seats or 4,
		Path = servicePath(origin, pad, scaleVal),
		SurfaceY = 0.08,
		Halo = {},
		Hidden = {},
		Bear = {},
		Landed = false,
		WantPour = ev.SoupState ~= "Pending",
		ByPlayer = false,
		Poured = false,
		Clearing = false,
	}
	tables[key] = rec
	hideStaticPot(rec)

	local heroId = AssetCatalog.GetHeroDishModel(ev.DishRarity, ev.DishId)
	local alias = if heroId == "Dish_ImperialDragonTower"
		then "Dish_03_ImperialDragonTower"
		elseif heroId == "Dish_KingCrabPlatter" then "Dish_02_SeafoodBoatPlatter"
		else "Dish_01_BeefRollsPlatter"
	deliver(rec, ev.PotModel, { heroId, alias })
end

---------------------------------------------------------------------------
-- Table clearing
---------------------------------------------------------------------------
local function clearTable(rec: TableRec, byPlayer: boolean)
	if rec.Clearing then
		return
	end
	rec.Clearing = true
	if not rec.Landed then
		removeTable(rec)
		return
	end
	if rec.Ambient then
		rec.Ambient:Destroy()
	end
	if rec.Broth then
		rec.Broth:Destroy()
	end
	for _, b in ipairs(rec.Bear) do
		if b.Part.Parent == rec.Folder then
			b.Part:Destroy()
		end
	end
	table.clear(rec.Bear)

	local items: { Prop } = {}
	if rec.Pot then
		table.insert(items, rec.Pot)
	end
	if rec.Dish then
		table.insert(items, rec.Dish)
	end
	local gleam = rec.Top.Position + Vector3.new(0, 0.6, 0)

	local runner = if not byPlayer and nearCamera(gleam, CHOREO_CULL_DIST) then newRunner(rec) else nil
	if not runner then
		if byPlayer then
			FX.Flash(rec.Folder, gleam, 2.2 * rec.Scale, FX.Turquoise)
			FX.Burst(rec.Folder, gleam, 18, { Color = FX.Turquoise, Size = 0.4, Speed = 7, Lifetime = 0.6, Spread = 120 })
			FX.Burst(rec.Folder, gleam, 12, { Color = FX.Gold, Size = 0.3, Speed = 5, Lifetime = 0.6, Spread = 90 })
		end
		local starts, scalers = {}, {}
		for i, item in ipairs(items) do
			starts[i] = item.Inst:GetPivot() * CFrame.new(0, -item.Lift, 0)
			scalers[i] = scaler(item)
		end
		-- Sparkles get 0.7s to finish; the plates themselves are gone after 0.35s.
		scheduler.Run(rec.Folder, 0.7, function(a: number)
			local t = math.min(a * 2, 1)
			for i, item in ipairs(items) do
				scalers[i](1 - 0.9 * t)
				setFade(item.Inst, t)
				place(item, starts[i] + Vector3.new(0, 3 * t * t, 0))
			end
		end, function()
			removeTable(rec)
		end)
		return
	end

	local points = rec.Path
	local home = reversed(points)
	local edge, aisle = points[#points], points[#points - 1]
	local cart = spawnProp({ "Prop_RollingSideCart", "Prop_RollingCart" }, CFrame.new(aisle), runner, 1.0)
	local carried: { Carried } = { { Prop = cart, Offset = CFrame.new() } }
	walk(runner, carried, { aisle, edge }, 0.9, function()
		local tray = CFrame.lookAt(edge, Vector3.new(rec.Top.Position.X, edge.Y, rec.Top.Position.Z + 0.001))
		local starts, scalers = {}, {}
		for i, item in ipairs(items) do
			starts[i] = item.Inst:GetPivot() * CFrame.new(0, -item.Lift, 0)
			scalers[i] = scaler(item)
		end
		local offsets = { CFrame.new(-0.6, 4.2, 0), CFrame.new(0.9, 4.2, 0) }
		scheduler.Run(rec.Folder, 0.4, function(a: number)
			for i, item in ipairs(items) do
				scalers[i](1 - 0.55 * a)
				local pos = starts[i].Position:Lerp((tray * offsets[i]).Position, FX.OutQuad(a))
				place(item, starts[i].Rotation + pos + Vector3.new(0, math.sin(a * math.pi), 0))
			end
		end, function()
			for i, item in ipairs(items) do
				table.insert(carried, { Prop = item, Offset = offsets[i] })
			end
			walk(runner, carried, home, 0.9, function()
				FX.Flash(rec.Folder, gleam, 2 * rec.Scale, FX.Cream)
				for _, it in ipairs(carried) do
					it.Prop.Inst:Destroy()
				end
				runner:Destroy()
				scheduler.Run(rec.Folder, 0.5, nil, function()
					removeTable(rec)
				end)
			end)
		end)
	end)
end

-- Attempts to spawn 1 curbside drop-off taxi per plot side (zero collision, pulls in, pauses ~1.5s, drops off 1-2 diners)
local function trySpawnCurbsideTaxi(plotIndex: number)
	if lowFXMode then
		return
	end
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return
	end
	for _, tx in ipairs(activeTaxis) do
		if tx.Side == info.Side then
			return -- Cap to 1 stopping taxi per plot side
		end
	end
	local prop = spawnProp({ "Veh_AmbientCar" }, CFrame.new(info.Side * 8.5, 0, info.Pos.Z - 36), npcFolder, 1.0)
	local inst = prop.Inst
	local isModel = inst:IsA("Model")
	local entry = AssetCatalog.Get("Veh_AmbientCar")
	local halfH = if (not isModel and entry) then entry.SizeStuds[2] * 0.5 else 0
	table.insert(activeTaxis, {
		Root = inst :: Instance,
		IsModel = isModel,
		HalfHeight = halfH,
		Side = info.Side,
		CurbX = info.Side * 8.5,
		StopZ = info.Pos.Z,
		Elapsed = 0,
		TotalDur = 6.5, -- 2.5s pull in + 1.5s drop-off pause + 2.5s pull away
		SpawnedDiners = false,
		PlotIndex = plotIndex,
	})
end

---------------------------------------------------------------------------
-- Procedural staff animation (PivotTo offsets only, so GLB rigs and greybox Parts both work)
---------------------------------------------------------------------------
local MASK_COLORS = { FX.Crimson, FX.Gold, FX.Jade, FX.RoyalBlue, Color3.new(1, 1, 1) }

local function updateStaff(dt: number)
	local now = os.clock()
	local performing = now < bianLianUntil
	local surging = now < cookSurgeUntil
	for _, s in ipairs(animatedStaff) do
		if not s.Body.Inst.Parent or not nearCamera(s.Base.Position, STAFF_CULL_DIST) then
			continue
		end
		s.Clock += dt
		local t = s.Clock
		local offset = CFrame.new()
		if s.Role == "Cook" then
			local period = if surging then 0.55 else 1.8
			local phase = (t % period) / period
			local pulse = if phase < 0.35 then math.sin(phase / 0.35 * math.pi) else 0
			local amp = if surging then 2.2 else 1
			if not lowFXMode or surging then
				offset = CFrame.new(0, (math.sin(t * 3.5) * 0.06 + pulse * 0.25) * amp, 0)
					* CFrame.Angles(-pulse * math.rad(9) * amp, math.sin(t * 2.2) * math.rad(7) + pulse * math.rad(8), 0)
			end
			local cycle = math.floor(t / period)
			if cycle ~= s.LastCycle then
				s.LastCycle = cycle
				local wok = (s.Base * CFrame.new(0, 3, -2)).Position
				FX.Burst(staffFolder, wok, if surging then 8 else 3, {
					Color = FX.Ember,
					Texture = FX.FireTexture,
					Size = if surging then 1 else 0.45,
					Speed = 3,
					Lifetime = 0.5,
					Lift = 4,
					Glow = 1,
				})
			end
		elseif s.Role == "Server" then
			if not lowFXMode then
				local bowPhase = t % 5
				local bow = if bowPhase < 0.8 then math.sin(bowPhase / 0.8 * math.pi) else 0
				offset = CFrame.Angles(-bow * math.rad(14), 0, math.sin(t * 1.7) * math.rad(3))
			end
		elseif s.Role == "Manager" then
			if not lowFXMode then
				local nodPhase = t % 3.5
				local nod = if nodPhase < 0.6 then math.sin(nodPhase / 0.6 * math.pi * 2) else 0
				offset = CFrame.Angles(-math.abs(nod) * math.rad(8), math.sin(t * 0.6) * math.rad(25), 0)
			end
		elseif s.Role == "Performer" then
			local mask, cape = s.Mask, s.Cape
			local spinning = performing and (t % 2.5) < 0.8
			if spinning then
				local a = (t % 2.5) / 0.8
				offset = CFrame.new(0, math.sin(a * math.pi) * 0.7, 0) * CFrame.Angles(0, a * math.pi * 2, 0)
			elseif not lowFXMode then
				offset = CFrame.Angles(0, math.sin(t * 0.9) * math.rad(14), math.sin(t * 1.4) * math.rad(4))
			end
			local cf = s.Base * offset
			if mask then
				mask.Transparency = if performing then 0 else 1
				mask.Color = MASK_COLORS[math.floor(t / 0.3) % #MASK_COLORS + 1]
				mask.CFrame = cf * CFrame.new(0, 5.2, -1.1)
			end
			if cape then
				cape.Transparency = if spinning then 0.25 else 1
				cape.CFrame = cf * CFrame.new(0, 2.8, 1.5) * CFrame.Angles(math.rad(28), 0, 0)
			end
		end
		local root = s.Base * offset
		place(s.Body, root)
		if s.Acc then
			place(s.Acc, root * s.AccRel)
		end
	end
end

local function updatePotAmbience()
	local t = os.clock()
	for _, rec in pairs(tables) do
		if rec.Ambient and rec.Ambient.Parent then
			local center = rec.Top.Position + Vector3.new(0, rec.SurfaceY + 1.3 * rec.Scale, 0)
			for i, bead in ipairs(rec.Halo) do
				local ang = t * 1.1 + i / #rec.Halo * math.pi * 2
				local r = 1.35 * rec.Scale
				local pos = center + Vector3.new(math.cos(ang) * r, math.sin(ang * 2) * 0.12, math.sin(ang) * r)
				bead.CFrame = CFrame.new(pos) * CFrame.Angles(0, -ang, 0)
			end
		end
		if not lowFXMode and not rec.Clearing then
			for _, b in ipairs(rec.Bear) do
				b.Part.CFrame = b.Base + Vector3.new(0, math.sin(t * 2.4) * 0.09 - 0.05, 0)
			end
		end
	end
end

function NPCAnimatorController.SyncStaffVisuals(plotIndex: number?, profile: any)
	if not plotIndex or type(profile) ~= "table" or type(profile.Staff) ~= "table" then
		return
	end
	local origin = plotOrigin(plotIndex)
	if not origin or not staffFolder then
		return
	end
	staffPlot = plotIndex

	local roleTiers: { [string]: number } = {
		Cook = StaffConfig.GetHighestRoleTier(profile.Staff.Cook),
		Server = StaffConfig.GetHighestRoleTier(profile.Staff.Server),
		Manager = StaffConfig.GetHighestRoleTier(profile.Staff.Manager),
		Performer = StaffConfig.GetHighestRoleTier(profile.Staff.Performer),
	}
	local sig = string.format("%d|%s|%d|%d|%d|%d", plotIndex, currentLOD(), roleTiers.Cook, roleTiers.Server, roleTiers.Manager, roleTiers.Performer)
	if sig == lastStaffSignature then
		return
	end
	lastStaffSignature = sig

	staffFolder:ClearAllChildren()
	table.clear(animatedStaff)
	for role, tier in pairs(roleTiers) do
		local st = (STAFF_STATIONS :: any)[role]
		if st then
			local rigId = (StaffConfig.AnchorRigByTier :: any)[tier] or "StaffAnchor_Lv01_Rookie"
			local rigCF = origin * CFrame.new(st.Offset) * CFrame.Angles(0, math.rad(st.YawDeg), 0)
			local body = spawnProp({ rigId }, rigCF, staffFolder, 1.0)

			local acc: Prop? = nil
			local accRel = CFrame.new(0, 3.8, -1.2)
			local accMap = (StaffConfig.AccessoryByRoleAndTier :: any)[role]
			local accId = if accMap then accMap[tier] else nil
			if accId then
				acc = spawnProp({ accId }, rigCF * accRel, staffFolder, 1.0)
			end

			local mask: Part? = nil
			local cape: Part? = nil
			if role == "Performer" then
				local m = FX.Part(staffFolder, Vector3.one * 1.1, rigCF * CFrame.new(0, 5.2, -1.1), FX.Crimson, 1, Enum.Material.Neon)
				m.Shape = Enum.PartType.Ball
				mask = m
				cape = FX.Part(staffFolder, Vector3.new(3.4, 4, 0.15), rigCF, FX.Crimson, 1)
			end

			table.insert(animatedStaff, {
				Role = role,
				Body = body,
				Base = rigCF,
				Acc = acc,
				AccRel = accRel,
				Clock = math.random() * 4,
				LastCycle = 0,
				Mask = mask,
				Cape = cape,
			})
		end
	end
end

function NPCAnimatorController.SetLowFX(enabled: boolean)
	if lowFXMode == enabled then
		return
	end
	lowFXMode = enabled
	FX.SetLowFX(enabled)
	lastStaffSignature = ""
	for _, rec in pairs(tables) do
		if enabled then
			if rec.Ambient then
				rec.Ambient:Destroy()
				rec.Ambient = nil
			end
			table.clear(rec.Halo)
			for _, d in ipairs(rec.Folder:GetDescendants()) do
				if d:IsA("PointLight") then
					d:Destroy()
				end
			end
		else
			startAmbient(rec)
		end
	end
end

function NPCAnimatorController.Init()
	npcFolder = FX.WorldFolder("ClientAnimatedNPCs")
	staffFolder = FX.WorldFolder("ClientStaffVisuals")
	serviceFolder = FX.WorldFolder("ClientTableServiceVisuals")

	-- Lightweight ambient pedestrians strolling the Yu Garden sidewalks (outside Env_Road_20 vehicle lanes!)
	local palette = {
		Color3.fromHex("8B1E14"),
		Color3.fromHex("F5B841"),
		Color3.fromHex("FFF8EE"),
		Color3.fromHex("2E8B57"),
		Color3.fromHex("3FD8F5"),
	}
	local walkerCount = if (lowFXMode or isTouchOnly) then 12 else 18
	for i = 1, walkerCount do
		local side = if i % 2 == 0 then 1 else -1
		local dir = if i % 3 == 0 then -1 else 1
		local laneX = side * (12.8 + (i % 3) * 1.1) -- Sidewalk corridor |X| in [12.8..15.0], clear of bollards & road
		local p = makeDinerCapsule(palette[(i % #palette) + 1])
		table.insert(streetWalkers, {
			Root = p :: Instance,
			IsModel = false,
			BaseY = 2.2,
			LaneX = laneX,
			DirZ = dir,
			PosZ = -102 + (i * (204 / walkerCount)),
			Speed = 6.8 + (i % 3) * 1.3,
			BobPhase = i * 0.7,
		})
	end

	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(function(ev: any)
		if type(ev) ~= "table" or not PLOT_LAYOUT[ev.PlotIndex] or type(ev.TableId) ~= "string" then
			return
		end
		local origin = plotOrigin(ev.PlotIndex)
		local info = PLOT_LAYOUT[ev.PlotIndex]
		if not origin or not info then
			return
		end
		local rec = tables[tostring(ev.PlotIndex) .. "_" .. ev.TableId]
		local action = ev.Action

		if action == "SeatParty" then
			seatTable(ev)
			if (ev.CustomerLv or 1) >= 10 then
				trySpawnCurbsideTaxi(ev.PlotIndex)
			end
		elseif action == "PourSoup" then
			if rec then
				pour(rec, ev.ByPlayer == true)
			end
			return
		elseif action == "TableClearing" then
			sawTableClearing = true
			if rec then
				clearTable(rec, ev.ByPlayer == true)
			end
			return
		elseif action == "Checkout" or action == "CheckoutViaCashier" then
			if rec then
				local pending = rec
				-- Give Pack 1's TableClearing time to arrive; auto-clear if it does not.
				scheduler.Run(pending.Folder, if sawTableClearing then 4 else 0.2, nil, function()
					clearTable(pending, false)
				end)
			end
		else
			return
		end

		-- Diner walk-in / walk-to-cashier trips (unchanged behaviour)
		if lowFXMode and #activeTrips >= 8 then
			return
		end
		local floorY = if ev.Floor == 3 or ev.FromFloor == 3 then 30.7 elseif ev.Floor == 2 or ev.FromFloor == 2 then 16.7 else 2.2
		local elevLocal = PadConfig.ELEVATOR_POS
		local cashLocal = PadConfig.CASHIER_COLLECT_POS

		if action == "SeatParty" then
			local leader = makeDinerCapsule(if (ev.CustomerLv or 1) >= 16 then FX.Gold else Color3.fromHex("8B1E14"))
			local followers = {}
			if ev.IsBanquetGroup then
				local followerCount = if lowFXMode then 2 else 4
				for f = 1, followerCount do
					local offset = Vector3.new((f % 2 == 0 and 1.8 or -1.8), 0, -f * 1.4)
					table.insert(followers, { Part = makeDinerCapsule(FX.Cream) :: BasePart, Offset = offset })
				end
			end
			table.insert(activeTrips, {
				Part = leader :: BasePart,
				FromPos = Vector3.new(info.Side * 14.0, 2.2, info.Pos.Z),
				ToPos = (origin * CFrame.new(0, floorY, 0)).Position,
				Elapsed = 0,
				Duration = if (ev.Floor or 1) > 1 then 1.4 else 1.8,
				Followers = followers,
			})
		elseif action == "CheckoutViaCashier" then
			local leader = makeDinerCapsule(FX.Green)
			table.insert(activeTrips, {
				Part = leader :: BasePart,
				FromPos = (origin * CFrame.new(elevLocal[1], floorY, elevLocal[3])).Position,
				ToPos = (origin * CFrame.new(cashLocal[1], 2.2, cashLocal[3])).Position,
				Elapsed = 0,
				Duration = if ev.UsedExpressElevator then 0.5 else 1.2,
				Followers = {} :: { { Part: BasePart, Offset: Vector3 } },
			})
		end
	end)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(state: any)
		if type(state) == "table" and state.PlotIndex == staffPlot then
			bianLianUntil = os.clock() + (tonumber(state.ActiveDurationSec) or 25)
		end
	end)

	FX.OnTableActivity(function(payload: any)
		if payload.Kind == "KitchenCook" and payload.PlotIndex == staffPlot then
			cookSurgeUntil = os.clock() + 1.6
		end
	end)

	RunService.Heartbeat:Connect(function(dt: number)
		scheduler.Step(dt)
		updateStaff(dt)
		updatePotAmbience()

		-- 1. Sidewalk ambient pedestrians
		for _, w in ipairs(streetWalkers) do
			w.PosZ += w.DirZ * w.Speed * dt
			if w.PosZ > 104 then
				w.PosZ = -104
			elseif w.PosZ < -104 then
				w.PosZ = 104
			end
			w.BobPhase += dt * 7.2
			local bobY = w.BaseY + math.abs(math.sin(w.BobPhase)) * 0.25
			local cf = CFrame.new(w.LaneX, bobY, w.PosZ)
			if w.IsModel then
				(w.Root :: Model):PivotTo(cf)
			else
				(w.Root :: BasePart).CFrame = cf
			end
		end

		-- 2. Curbside taxi drop-offs (pull in -> 1.5s pause + spawn 1-2 diners -> pull away)
		for i = #activeTaxis, 1, -1 do
			local tx = activeTaxis[i]
			tx.Elapsed += dt
			local z: number
			if tx.Elapsed < 2.5 then
				local a = tx.Elapsed / 2.5
				z = (tx.StopZ - 36) + 36 * (1 - (1 - a) * (1 - a))
			elseif tx.Elapsed < 4.0 then
				z = tx.StopZ
				if not tx.SpawnedDiners then
					tx.SpawnedDiners = true
					local origin = plotOrigin(tx.PlotIndex)
					if origin then
						local leader = makeDinerCapsule(Color3.fromHex("F5B841"))
						table.insert(activeTrips, {
							Part = leader :: BasePart,
							FromPos = Vector3.new(tx.Side * 11.2, 2.2, tx.StopZ),
							ToPos = (origin * CFrame.new(-32.0, 2.2, 0)).Position,
							Elapsed = 0,
							Duration = 1.6,
							Followers = {
								{ Part = makeDinerCapsule(Color3.fromHex("FFF8EE")) :: BasePart, Offset = Vector3.new(0, 0, -1.6) },
							},
						})
					end
				end
			else
				local a = math.clamp((tx.Elapsed - 4.0) / 2.5, 0, 1)
				z = tx.StopZ + 36 * (a * a)
			end
			local cf = CFrame.new(tx.CurbX, tx.HalfHeight, z) * CFrame.Angles(0, math.pi, 0)
			if tx.IsModel then
				(tx.Root :: Model):PivotTo(cf)
			else
				(tx.Root :: BasePart).CFrame = cf
			end
			if tx.Elapsed >= tx.TotalDur then
				tx.Root:Destroy()
				table.remove(activeTaxis, i)
			end
		end

		-- 3. Active diner walk & elevator shimmer trips
		for i = #activeTrips, 1, -1 do
			local trip = activeTrips[i]
			trip.Elapsed += dt
			local alpha = math.clamp(trip.Elapsed / trip.Duration, 0, 1)
			local pos = trip.FromPos:Lerp(trip.ToPos, alpha)
			trip.Part.CFrame = CFrame.new(pos)
			for _, fl in ipairs(trip.Followers) do
				fl.Part.CFrame = CFrame.new(pos + fl.Offset)
			end
			if alpha >= 1 then
				trip.Part:Destroy()
				for _, fl in ipairs(trip.Followers) do
					fl.Part:Destroy()
				end
				table.remove(activeTrips, i)
			end
		end
	end)
end

return NPCAnimatorController
