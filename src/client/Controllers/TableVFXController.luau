--!strict
-- Client Table Perks Prompt, 3D Perk Indicators, Stage / Merge / Activity Spectacles & Pooled Floating Cash Popups

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local PotConfig = require(Shared.Config.PotConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)
local FX = require(script.Parent.WorldVFXHelpers)

local C = UITheme.Colors

local TableVFXController = {}

local MAX_POOLED_POPUPS = 15 -- GDD §9: Pooled floating cash popups capped at 15 simultaneous per plot
local popupPool: { Part } = {}
local popupCursor = 1
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local perkBtnContainer: Frame
local perkCount = 0
local maxPerks = 3
local perkOrder = 0
local perkPropsFolder: Folder
local activePlotIndex: number? = nil
local scheduler = FX.NewScheduler()
local worldFolder: Folder

type PerkFx = {
	TableId: string,
	PerkType: string,
	Folder: Folder,
	Finish: () -> (),
}
local perkFx: { [string]: PerkFx } = {}
local recentSuccess: { [string]: number } = {}
local stageShows: { [number]: Folder } = {}
local activeVortex: { [string]: Folder } = {}

local PERK_DISPLAY: { [string]: { Name: string, Icon: string, Glyph: string } } = {
	FoamSkim = { Name = "Foam Skim!", Icon = "perk_foam_skim", Glyph = "🥄" },
	BrothRefill = { Name = "Broth Refill!", Icon = "perk_broth_refill", Glyph = "🫖" },
	BoilOverSave = { Name = "Boil-Over Save!", Icon = "perk_boil_over", Glyph = "♨️" },
	CompanionBear = { Name = "Companion Bear!", Icon = "perk_bear_plushie", Glyph = "🧸" },
	BirthdaySwarm = { Name = "Birthday Swarm!", Icon = "perk_birthday_swarm", Glyph = "🎂" },
}

-- Maps active optional table perk types to canonical Batch C 3D prop models
local PERK_PROP_ASSET: { [string]: string } = {
	CompanionBear = "Prop_CompanionBearPlushie",
	BirthdaySwarm = "Prop_BirthdayCake",
}

function TableVFXController.SetLowFX(enabled: boolean)
	local changed = lowFXMode ~= enabled
	lowFXMode = enabled
	FX.SetLowFX(enabled)
	UITheme.SetLowFX(enabled)
	if not (changed and enabled) then
		return
	end
	-- Drop spotlights, confetti and every continuous emitter; keep rings and props.
	for plot, folder in pairs(stageShows) do
		folder:Destroy()
		stageShows[plot] = nil
	end
	for _, fx in pairs(perkFx) do
		for _, d in ipairs(fx.Folder:GetDescendants()) do
			if d:IsA("ParticleEmitter") then
				d:Destroy()
			end
		end
	end
end

function TableVFXController.SetMyPlotIndex(plotIdx: number?)
	activePlotIndex = plotIdx
end

local function spawnTablePerkProp(perkId: string, perkType: string, tableId: string?): Instance?
	local assetId = PERK_PROP_ASSET[perkType]
	if not assetId or not activePlotIndex or not tableId then
		return nil
	end
	local origin = FX.PlotOrigin(activePlotIndex :: number)
	local pad = PadConfig.ById[tableId]
	if not origin or not pad then
		return nil
	end

	local anchor = PadConfig.GetTableAnchor(pad)
	local tableTopY = PotConfig.GetTableTopYForRoomType(pad.RoomType)
	-- Floor slab + tabletop height; adding anchor[2] would count the Presidential plinth twice.
	local propCF = origin * CFrame.new(anchor[1] - 1.8, FX.FloorBaseY(pad) + tableTopY, anchor[3] - 1.6)

	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local lod = AssetCatalog.GetPreferredLOD(lowFXMode, isTouchOnly)
	local template = AssetCatalog.FindTemplate(assetFolder, assetId, lod :: any)
	if template and template:IsA("Model") then
		local clone = (template :: Instance):Clone()
		clone.Name = "PerkProp_" .. perkId
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
			end
		end
		(clone :: Model):PivotTo(propCF)
		clone.Parent = perkPropsFolder
		return clone
	end

	local entry = AssetCatalog.Get(assetId)
	local sz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(2.5, 3.2, 2.5)
	local p = Instance.new("Part")
	p.Name = "PerkProp_" .. perkId
	p.Size = sz
	p.CFrame = propCF * CFrame.new(0, sz.Y * 0.5, 0)
	p.Anchored = true
	p.CanCollide = false
	p.Color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("F5B841")
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = perkPropsFolder
	return p
end

local function spawnCashPopup(worldPos: Vector3, label: string)
	local anchor = popupPool[popupCursor]
	popupCursor = (popupCursor % MAX_POOLED_POPUPS) + 1

	local bb = anchor:FindFirstChildOfClass("BillboardGui")
	local txt = if bb then bb:FindFirstChildOfClass("TextLabel") else nil
	if not bb or not txt then
		return
	end

	anchor.CFrame = CFrame.new(worldPos)
	txt.Text = label
	txt.TextTransparency = 0
	bb.Enabled = true

	local rise = TweenService:Create(anchor, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		CFrame = CFrame.new(worldPos + Vector3.new(0, 4.2, 0)),
	})
	local fade = TweenService:Create(txt, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		TextTransparency = 1,
	})
	rise:Play()
	fade:Play()
	fade.Completed:Once(function(state: Enum.PlaybackState)
		-- A reused pooled popup cancels the old tween; only a finished one hides it.
		if state == Enum.PlaybackState.Completed then
			bb.Enabled = false
		end
	end)
end


---------------------------------------------------------------------------
-- 3D perk indicators
---------------------------------------------------------------------------
local function tableTop(plotIndex: number, tableId: string?): (Vector3?, number)
	local origin = FX.PlotOrigin(plotIndex)
	local pad = if tableId then PadConfig.ById[tableId] else nil
	if not origin or not pad then
		return nil, 1
	end
	local anchor = PadConfig.GetTableAnchor(pad)
	local y = FX.FloorBaseY(pad) + PotConfig.GetTableTopYForRoomType(pad.RoomType)
	return origin:PointToWorldSpace(Vector3.new(anchor[1], y, anchor[3])), PotConfig.GetScaleForRoomType(pad.RoomType)
end

local function successBurst(tableId: string, pos: Vector3)
	local now = os.clock()
	-- The local tap and the server's PerkSuccess describe the same claim.
	if now - (recentSuccess[tableId] or 0) < 1.5 then
		return
	end
	recentSuccess[tableId] = now
	local center = pos + Vector3.new(0, 1.4, 0)
	FX.Flash(worldFolder, center, 2.2, FX.Green)
	FX.Burst(worldFolder, center, 24, { Color = FX.Gold, Size = 0.4, Speed = 8, Lifetime = 0.8, Spread = 180 })
	FX.Burst(worldFolder, center, 16, { Color = FX.Green, Size = 0.35, Speed = 6, Lifetime = 0.9, Spread = 180 })
end

local function popIn(prop: Instance, folder: Folder)
	if prop:IsA("Model") then
		local base = prop:GetScale()
		prop:ScaleTo(base * 0.2)
		scheduler.Run(folder, 0.45, function(a: number)
			if prop.Parent then
				prop:ScaleTo(base * (0.2 + 0.8 * FX.OutBack(a)))
			end
		end)
	elseif prop:IsA("BasePart") then
		local size = prop.Size
		local bottom = prop.CFrame * CFrame.new(0, -size.Y * 0.5, 0)
		scheduler.Run(folder, 0.45, function(a: number)
			if prop.Parent then
				local f = 0.2 + 0.8 * FX.OutBack(a)
				prop.Size = size * f
				prop.CFrame = bottom * CFrame.new(0, size.Y * f * 0.5, 0)
			end
		end)
	end
end

-- Builds the in-world cue for one perk. Lives exactly as long as its folder.
local function buildPerkCue(folder: Folder, perkType: string, top: Vector3, potScale: number, prop: Instance?)
	local above = top + Vector3.new(0, 1.3 * potScale, 0)
	if perkType == "BoilOverSave" then
		local holder, ring = FX.Ring(folder, above, 1.5 * potScale, FX.Ember, 0.15)
		scheduler.Run(folder, 18, function(a: number)
			local wave = (math.sin(a * 18 * 9) + 1) * 0.5
			ring.Radius = (1.4 + 0.35 * wave) * potScale
			ring.InnerRadius = ring.Radius * 0.82
			ring.Color3 = FX.Crimson:Lerp(FX.Ember, wave)
		end)
		FX.Emitter(holder, { Color = FX.Ember, Texture = FX.SmokeTexture, Rate = 9, Size = 0.55 * potScale, Speed = 3, Lifetime = 0.7, Spread = 50 })
	elseif perkType == "FoamSkim" then
		local puffs: { Part } = {}
		for i = 1, if lowFXMode then 3 else 6 do
			local puff = FX.Part(folder, Vector3.one * (0.35 + (i % 3) * 0.12) * potScale, CFrame.new(above), FX.Cream, 0.15)
			puff.Shape = Enum.PartType.Ball
			puffs[i] = puff
		end
		scheduler.Run(folder, 18, function(a: number)
			local t = a * 18
			for i, puff in ipairs(puffs) do
				local ang = t * 0.5 + i * 2.1
				local r = (0.35 + (i % 3) * 0.28) * potScale
				puff.CFrame = CFrame.new(above + Vector3.new(math.cos(ang) * r, math.sin(t * 2 + i) * 0.12 - 0.4, math.sin(ang) * r))
			end
		end)
	elseif perkType == "BrothRefill" then
		local _, ring = FX.Ring(folder, above, 1.3 * potScale, FX.Gold, 0.3)
		local kettle = FX.Part(folder, Vector3.new(0.9, 0.7, 0.7), CFrame.new(above), FX.Gold, 0, Enum.Material.Metal)
		local spout = FX.Part(folder, Vector3.new(0.7, 0.18, 0.18), CFrame.new(above), FX.Gold, 0, Enum.Material.Metal)
		scheduler.Run(folder, 18, function(a: number)
			local t = a * 18
			ring.Transparency = 0.45 + 0.3 * math.sin(t * 4)
			local cf = CFrame.new(above + Vector3.new(0.6, 1.4 + math.sin(t * 2.5) * 0.2, 0)) * CFrame.Angles(0, 0, math.rad(20))
			kettle.CFrame = cf
			spout.CFrame = cf * CFrame.new(-0.7, 0.1, 0) * CFrame.Angles(0, 0, math.rad(-25))
		end)
	elseif prop then
		popIn(prop, folder)
		local holder = FX.Part(folder, Vector3.new(2.4, 0.2, 2.4), CFrame.new((prop :: PVInstance):GetPivot().Position), FX.Gold, 1)
		FX.Emitter(holder, { Color = FX.Gold, Rate = 6, Size = 0.25, Speed = 2, Lifetime = 1.2 })
		if perkType == "BirthdaySwarm" then
			for _, color in ipairs({ FX.Crimson, FX.Turquoise, FX.Green }) do
				FX.Emitter(holder, { Color = color, Rate = 4, Size = 0.2, Speed = 5, Lifetime = 1.4, Spread = 45, Lift = -3 })
			end
		end
	end
end

---------------------------------------------------------------------------
-- Stage show, merge vortex and activity bursts
---------------------------------------------------------------------------
local STAGE_LOCAL = Vector3.new(0, 1.2, 24.25)

local function startStageShow(plotIndex: number, duration: number)
	local origin = FX.PlotOrigin(plotIndex)
	if not origin then
		return
	end
	local old = stageShows[plotIndex]
	if old then
		old:Destroy()
		stageShows[plotIndex] = nil
	end
	if lowFXMode then
		FX.Flash(worldFolder, origin:PointToWorldSpace(STAGE_LOCAL + Vector3.new(0, 4, 0)), 3, FX.Gold)
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "StageShow_" .. tostring(plotIndex)
	folder.Parent = worldFolder
	stageShows[plotIndex] = folder

	local center = origin:PointToWorldSpace(STAGE_LOCAL + Vector3.new(0, 1.5, 0))
	local aimA = FX.Spotlight(folder, origin:PointToWorldSpace(STAGE_LOCAL + Vector3.new(-7, 10, -4)), center, FX.Crimson)
	local aimB = FX.Spotlight(folder, origin:PointToWorldSpace(STAGE_LOCAL + Vector3.new(7, 10, -4)), center, FX.Gold)
	local nextConfetti = 0
	scheduler.Run(folder, duration, function(a: number)
		local t = a * duration
		aimA(center + origin:VectorToWorldSpace(Vector3.new(math.sin(t * 1.3) * 4, 0, math.cos(t * 0.9) * 1.5)))
		aimB(center + origin:VectorToWorldSpace(Vector3.new(-math.sin(t * 1.1) * 4, 0, math.sin(t * 0.8) * 1.5)))
		if t >= nextConfetti then
			nextConfetti = t + 3
			local above = center + Vector3.new(0, 6, 0)
			for _, color in ipairs({ FX.Gold, Color3.fromHex("E89AB0"), FX.Crimson }) do
				FX.Burst(folder, above, 10, { Color = color, Size = 0.3, Speed = 4, Lifetime = 2, Spread = 180, Lift = -5, Glow = 0.2 })
			end
		end
	end, function()
		folder:Destroy()
		if stageShows[plotIndex] == folder then
			stageShows[plotIndex] = nil
		end
	end)
end

local function spawnVortex(plotIndex: number, category: string, role: string?)
	local origin = FX.PlotOrigin(plotIndex)
	if not origin then
		return
	end
	local spot: Vector3
	if category == "Supplier" then
		local dock = PadConfig.REAR_DOCK_POS
		spot = Vector3.new(dock[1], 0.5, dock[3])
	elseif role == "Cook" then
		spot = Vector3.new(27.5, 0.2, 8.5)
	else
		spot = Vector3.new(0, 0.2, 0)
	end
	local key = tostring(plotIndex) .. "_" .. tostring(spot)
	-- A cascade sends several toasts at once; one pillar per spot is enough.
	if activeVortex[key] and activeVortex[key].Parent then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "MergeVortex"
	folder.Parent = worldFolder
	activeVortex[key] = folder

	local base = origin:PointToWorldSpace(spot)
	local pillar = FX.Disc(folder, base + Vector3.new(0, 4.5, 0), 2.2, 9, FX.Gold, 0.75)
	local rings: { Part } = {}
	for i = 1, 3 do
		local holder = FX.Ring(folder, base, 2.8 - i * 0.2, FX.Gold, 0.15)
		rings[i] = holder
	end
	local orbit: { Part } = {}
	for i = 1, if lowFXMode then 0 else 10 do
		orbit[i] = FX.Part(folder, Vector3.new(0.3, 0.3, 0.8), CFrame.new(base), FX.Gold, 0, Enum.Material.Neon)
	end
	local sparkle = FX.Part(folder, Vector3.new(3.5, 0.2, 3.5), CFrame.new(base), FX.Gold, 1)
	FX.Emitter(sparkle, { Color = FX.Gold, Rate = 30, Size = 0.35, Speed = 7, Lifetime = 1.1, Spread = 8 })
	local pillarRot = pillar.CFrame.Rotation

	scheduler.Run(folder, 2.2, function(a: number)
		pillar.CFrame = CFrame.new(pillar.Position) * pillarRot
		pillar.Transparency = 0.75 + 0.25 * math.max(0, a - 0.7) / 0.3
		for i, holder in ipairs(rings) do
			holder.CFrame = CFrame.new(base + Vector3.new(0, ((a * 1.6 + i / 3) % 1) * 9, 0))
		end
		for i, bead in ipairs(orbit) do
			local ang = a * 14 + i / #orbit * math.pi * 2
			local h = (i / #orbit) * 5 + a * 4
			bead.CFrame = CFrame.new(base + Vector3.new(math.cos(ang) * 2.5, h, math.sin(ang) * 2.5)) * CFrame.Angles(0, -ang, 0)
		end
	end, function()
		FX.Flash(worldFolder, base + Vector3.new(0, 9, 0), 3, FX.Gold)
		folder:Destroy()
		if activeVortex[key] == folder then
			activeVortex[key] = nil
		end
	end)
end

-- A short row of beads lit one after another along an arc.
local function noodleRibbon(plotIndex: number)
	local origin = FX.PlotOrigin(plotIndex)
	if not origin then
		return
	end
	local center = origin:PointToWorldSpace(Vector3.new(0, 4, 24.25))
	FX.Burst(worldFolder, center + Vector3.new(0, 1.5, 0), 24, { Color = FX.Gold, Size = 0.4, Speed = 6, Lifetime = 1, Spread = 180 })
	local folder = FX.Transient(worldFolder, 1.4)
	if not folder then
		return
	end
	local beads: { Part } = {}
	for i = 1, 16 do
		local u = (i - 1) / 15
		local pos = center + origin:VectorToWorldSpace(Vector3.new(-4 + 8 * u, math.sin(u * math.pi) * 2.2 + math.sin(u * math.pi * 5) * 0.35, 0))
		beads[i] = FX.Part(folder, Vector3.new(0.55, 0.22, 0.22), CFrame.new(pos), Color3.fromHex("FFE9B0"), 1, Enum.Material.Neon)
	end
	scheduler.Run(folder, 1.3, function(a: number)
		for i, bead in ipairs(beads) do
			local since = a * 2.2 - i / 16
			bead.Transparency = if since < 0 or since > 1 then 1 else since
		end
	end)
end

local function sauceSwirl(plotIndex: number)
	local origin = FX.PlotOrigin(plotIndex)
	if not origin then
		return
	end
	local center = origin:PointToWorldSpace(Vector3.new(1.5, 2.5, -5.5))
	local colors = { FX.Crimson, Color3.fromHex("E8C98A"), FX.Green } -- chili, sesame, scallion
	FX.Flash(worldFolder, center, 1.6, FX.Gold)
	local folder = FX.Transient(worldFolder, 1.1)
	for _, color in ipairs(colors) do
		FX.Burst(worldFolder, center, 14, { Color = color, Size = 0.35, Speed = 4, Lifetime = 0.9, Spread = 100, Lift = -4 })
	end
	if not folder then
		return
	end
	local dots: { Part } = {}
	for i = 1, 9 do
		local dot = FX.Part(folder, Vector3.one * 0.3, CFrame.new(center), colors[i % 3 + 1], 0, Enum.Material.Neon)
		dot.Shape = Enum.PartType.Ball
		dots[i] = dot
	end
	scheduler.Run(folder, 1, function(a: number)
		for i, dot in ipairs(dots) do
			local ang = a * 9 + i / 9 * math.pi * 2
			local r = 0.4 + 1.6 * a
			dot.CFrame = CFrame.new(center + Vector3.new(math.cos(ang) * r, a * 1.6 - 0.4, math.sin(ang) * r))
			dot.Transparency = a * a
		end
	end)
end

local function onTableActivity(payload: any)
	local plot: number = payload.PlotIndex
	local origin = FX.PlotOrigin(plot)
	if not origin then
		return
	end
	if payload.Kind == "SauceMix" then
		sauceSwirl(plot)
	elseif payload.Kind == "NoodleQTE" then
		noodleRibbon(plot)
	elseif payload.Kind == "KitchenCook" then
		local q = tonumber(payload.Quality) or 0.7
		if q > 1 then
			q /= 100
		end
		FX.WokFlame(worldFolder, origin:PointToWorldSpace(Vector3.new(27.5, 3.2, 8.5)), 0.7 + 0.8 * math.clamp(q, 0, 1))
	elseif payload.Kind == "PerkSuccess" and type(payload.TableId) == "string" then
		local top = tableTop(plot, payload.TableId)
		if top then
			successBurst(payload.TableId, top)
		end
		if plot == activePlotIndex then
			local matches: { PerkFx } = {}
			for _, fx in pairs(perkFx) do
				if fx.TableId == payload.TableId and (payload.PerkType == nil or payload.PerkType == fx.PerkType) then
					table.insert(matches, fx)
				end
			end
			for _, fx in ipairs(matches) do
				fx.Finish()
			end
		end
	end
end

function TableVFXController.Init(rootGui: ScreenGui)
	worldFolder = FX.WorldFolder("ClientWorldVFX")
	RunService.Heartbeat:Connect(function(dt: number)
		scheduler.Step(dt)
	end)

	-- Pre-allocate 15 pooled floating cash popup anchors (zero runtime GC churn!)
	local poolFolder = Instance.new("Folder")
	poolFolder.Name = "ClientPopupPool"
	poolFolder.Parent = Workspace

	perkPropsFolder = Instance.new("Folder")
	perkPropsFolder.Name = "ClientPerkProps"
	perkPropsFolder.Parent = Workspace

	for i = 1, MAX_POOLED_POPUPS do
		local p = Instance.new("Part")
		p.Name = "CashPopup_" .. tostring(i)
		p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.Parent = poolFolder

		local bb = Instance.new("BillboardGui")
		bb.Size = UDim2.fromOffset(140, 38)
		bb.AlwaysOnTop = true
		bb.Enabled = false
		bb.Parent = p

		local txt = Instance.new("TextLabel")
		txt.Size = UDim2.fromScale(1, 1)
		txt.BackgroundTransparency = 1
		txt.FontFace = UITheme.FontDisplay
		txt.TextColor3 = C.Green
		txt.TextStrokeColor3 = C.Charcoal
		txt.TextStrokeTransparency = 0
		txt.TextScaled = true
		txt.Parent = bb

		popupPool[i] = p
	end

	-- Right-thumb arc contextual stack for 100% Optional Active Hot Pot Perks (never blocks AFK!)
	perkBtnContainer = UITheme.Frame(rootGui, "OptionalPerkArc", UDim2.fromOffset(214, 222), nil, nil, 6)
	perkBtnContainer.AnchorPoint = Vector2.new(1, 1)

	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = perkBtnContainer

	UITheme.OnLayoutChanged(rootGui, function(screen: UITheme.Layout)
		maxPerks = screen.MaxPerks
		perkBtnContainer.Size = UDim2.fromOffset(214, maxPerks * 66 + (maxPerks - 1) * 6)
		perkBtnContainer.Position = UDim2.new(1, -screen.PerkOffset.X, 1, -screen.PerkOffset.Y)
	end)

	Remotes.GetEvent(Remotes.Events.FloatingCashPopup).OnClientEvent:Connect(function(payload: any)
		if type(payload) == "table" and typeof(payload.WorldPos) == "Vector3" then
			spawnCashPopup(payload.WorldPos, tostring(payload.Label or "+$"))
		end
	end)

	Remotes.GetEvent(Remotes.Events.TablePerkSpawned).OnClientEvent:Connect(function(perk: any)
		if type(perk) ~= "table" or type(perk.PerkId) ~= "string" then
			return
		end
		-- Cap simultaneous optional perk cards so the screen stays open
		if perkCount >= maxPerks then
			return
		end
		perkCount += 1
		perkOrder += 1

		local perkType = tostring(perk.PerkType or "")
		local propInst = spawnTablePerkProp(perk.PerkId, perkType, perk.TableId)
		local display = PERK_DISPLAY[perkType] or { Name = perkType, Icon = "", Glyph = "✨" }

		local slot = UITheme.Frame(perkBtnContainer, perk.PerkId, UDim2.fromOffset(214, 66))
		slot.LayoutOrder = perkOrder

		local card = UITheme.Button(slot, {
			Name = "PerkCard",
			Size = UDim2.fromScale(1, 1),
			Position = UDim2.fromOffset(60, 0),
			Color = C.ImperialGold,
			LipColor = C.GoldShadow,
		})
		UITheme.IconSlot(card.Face, UITheme.ResolveIcon(display.Icon), display.Glyph, 40, UDim2.new(0, 10, 0.5, 0), Vector2.new(0, 0.5))
		card.Label.Text = display.Name
		card.Label.TextColor3 = C.Charcoal
		card.Label.TextXAlignment = Enum.TextXAlignment.Left
		card.Label.Size = UDim2.new(1, -66, 0, 30)
		card.Label.Position = UDim2.fromOffset(58, 3)
		UITheme.Text(card.Face, {
			Size = UDim2.new(1, -66, 0, 22),
			Position = UDim2.fromOffset(58, 33),
			XAlign = Enum.TextXAlignment.Left,
			Display = true,
			Color = C.DeepGreen,
			TextSize = 16,
			Text = string.format("+%d%% Tip", math.floor((perk.TipBonusMult or 0.5) * 100 + 0.5)),
		})
		UITheme.Tween(card.Holder, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = UDim2.new() })

		local cue: Folder? = nil
		local done = false
		local function cleanup()
			if done then
				return
			end
			done = true
			perkCount -= 1
			slot:Destroy()
			perkFx[perk.PerkId] = nil
			if cue then
				cue:Destroy()
			end
			if propInst and propInst.Parent then
				propInst:Destroy()
			end
		end

		local top, potScale = tableTop(activePlotIndex or 0, perk.TableId)
		if top and type(perk.TableId) == "string" then
			local folder = Instance.new("Folder")
			folder.Name = "PerkCue_" .. perk.PerkId
			folder.Parent = perkPropsFolder
			cue = folder
			buildPerkCue(folder, perkType, top, potScale, propInst)
			perkFx[perk.PerkId] = {
				TableId = perk.TableId,
				PerkType = perkType,
				Folder = folder,
				Finish = cleanup,
			}
		end

		card.Button.Activated:Connect(function()
			if done then
				return
			end
			Remotes.GetEvent(Remotes.Events.RequestTriggerTablePerk):FireServer(perk.PerkId)
			if top then
				successBurst(perk.TableId, top)
			end
			cleanup()
		end)

		task.delay(17.5, cleanup)
	end)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(state: any)
		if type(state) == "table" and FX.PlotOrigin(state.PlotIndex) then
			startStageShow(state.PlotIndex, math.clamp(tonumber(state.ActiveDurationSec) or 25, 1, 60))
		end
	end)

	Remotes.GetEvent(Remotes.Events.AutoMergeToast).OnClientEvent:Connect(function(toast: any)
		if type(toast) == "table" and activePlotIndex then
			spawnVortex(activePlotIndex, tostring(toast.Category), toast.Role)
		end
	end)

	FX.OnTableActivity(onTableActivity)
end

return TableVFXController
