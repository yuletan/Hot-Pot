--!strict
-- Server-Authoritative Green Tycoon Pad Service (TRAP 1, 5, 9 Compliant)
-- Validates pad ownership, prerequisite unlock, proximity distance, debounce, EXP-02/03 discounts,
-- triggers automatic 5-to-1 merges via MergeService, and emits EXP-06 soft Zone 1B Shop nudge.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local PadConfig = require(Shared.Config.PadConfig)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)
local MergeService = require(script.Parent.MergeService)
local PlotService = require(script.Parent.PlotService)

local TycoonPadService = {}

local PAD_MAX_DISTANCE = 22
local PAD_DEBOUNCE_SEC = 0.25
local lastPadStep: { [number]: number } = {}

local function isFiniteNumber(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function getPadCostForPlayer(profile: any, pad: PadConfig.PadSpec): number
	-- EXP-02 Variant B (SuperSimple): First Walker hire is $0 to trigger instant 5->1 Bicycle merge!
	if pad.Id == "z1a_hire_supplier_lv1"
		and ExperimentService.IsVariantB(profile, "EXP-02_TutorialMode")
		and not profile.TutorialCompleted
		and (profile.Suppliers[1] or 0) == 4
	then
		return 0
	end

	-- EXP-03 Variant B (Spec Delta): -20% faster first 3 merges on Zone 1A checkpoint spawners
	local exp03Active = ExperimentService.IsVariantB(profile, "EXP-03_EarlyMergeCost")
		and (profile.Zone1BFirstMergesCount or 0) < 3

	-- High #2 Fix: Read persisted purchase count from PlayerProfile so rejoining never resets prices
	local counts = profile.SpawnerPurchaseCounts or {}
	local bought = counts[pad.Id] or 0

	if pad.Kind == "SupplierSpawner" and pad.SpawnerTier then
		return SupplierConfig.GetCheckpointHireCost(pad.SpawnerTier, bought, exp03Active)
	elseif pad.Kind == "StaffSpawner" and pad.SpawnerTier then
		return StaffConfig.GetCheckpointHireCost(pad.SpawnerTier, bought, exp03Active)
	end
	return pad.Cost
end

local function refreshPlotPads(plot: PlotService.PlotRecord, profile: any)
	PlotService.RefreshGreenPads(plot, profile.UnlockedPads, function(spec: PadConfig.PadSpec): number
		return getPadCostForPlayer(profile, spec)
	end, EconomyConfig.FormatCash)
end

function TycoonPadService.RestorePlotVisuals(player: Player)
	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	if not profile or not plot then
		return
	end
	for padId, unlocked in pairs(profile.UnlockedPads) do
		if unlocked then
			local spec = PadConfig.ById[padId]
			if spec then
				PlotService.SpawnUnlockedPadVisual(plot, spec)
			end
		end
	end
	refreshPlotPads(plot, profile)
end

function TycoonPadService.HandleStepPad(player: Player, padId: string): boolean
	if type(padId) ~= "string" then
		return false
	end
	local now = os.clock()
	if (now - (lastPadStep[player.UserId] or 0)) < PAD_DEBOUNCE_SEC then
		return false
	end
	lastPadStep[player.UserId] = now

	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	local pad = PadConfig.ById[padId]
	if not profile or not plot or not pad then
		return false
	end

	-- One-time pads cannot be repurchased
	if not pad.Repeatable and profile.UnlockedPads[padId] then
		return false
	end

	-- Prerequisite check
	if pad.PrerequisitePad and not profile.UnlockedPads[pad.PrerequisitePad] then
		return false
	end

	-- Server-side distance check (TRAP 5)
	local char = player.Character
	if char then
		local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local padWorld = (plot.Origin * CFrame.new(pad.LocalOffset[1], pad.LocalOffset[2], pad.LocalOffset[3])).Position
		if not root or (root.Position - padWorld).Magnitude > PAD_MAX_DISTANCE then
			return false
		end
	end

	local cost = getPadCostForPlayer(profile, pad)
	if profile.Cash < cost then
		return false
	end

	-- Mutate Cash strictly on server
	profile.Cash -= cost
	if cost > 0 then
		ExperimentService.LogCashEconomy(player, profile, Enum.AnalyticsEconomyFlowType.Sink, cost, profile.Cash, "PadPurchase", padId)
	end

	local merges = {}
	if pad.Kind == "SupplierSpawner" and pad.SpawnerTier then
		profile.SpawnerPurchaseCounts = profile.SpawnerPurchaseCounts or {}
		profile.SpawnerPurchaseCounts[pad.Id] = (profile.SpawnerPurchaseCounts[pad.Id] or 0) + 1
		merges = MergeService.AddSupplierAndAutoMerge(profile.Suppliers, pad.SpawnerTier, 1, SupplierConfig)
		TelemetryAggregator.RecordSupplierHire(player.UserId, SupplierConfig.GetHighestTier(profile.Suppliers))
	elseif pad.Kind == "StaffSpawner" and pad.SpawnerTier and pad.StaffRole then
		profile.SpawnerPurchaseCounts = profile.SpawnerPurchaseCounts or {}
		profile.SpawnerPurchaseCounts[pad.Id] = (profile.SpawnerPurchaseCounts[pad.Id] or 0) + 1
		merges = MergeService.AddStaffAndAutoMerge(profile.Staff, pad.StaffRole, pad.SpawnerTier, 1, StaffConfig)
	else
		profile.UnlockedPads[padId] = true
		PlotService.SpawnUnlockedPadVisual(plot, pad)
	end

	-- Broadcast automatic 5-to-1 cascading merges (ZERO Merge UI!)
	if #merges > 0 then
		local toastEv = Remotes.GetEvent(Remotes.Events.AutoMergeToast)
		for _, m in ipairs(merges) do
			profile.Zone1BFirstMergesCount += 1
			TelemetryAggregator.RecordMerge(player.UserId)
			ExperimentService.LogCustomMetric(player, profile, "AutoMerge_5to1", m.ToTier)
			toastEv:FireClient(player, m)
		end
	end

	-- Milestone hooks & EXP-06 Soft Shop Nudge after Zone 1B Unlock
	if padId == "z1b_intake_conveyor" then
		TelemetryAggregator.RecordConveyorUnlock(player.UserId)
		ExperimentService.LogOnboardingStep(player, profile, 4, "UnlockedIntakeConveyor")
	elseif padId == "z1b_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", tostring(player.UserId), 2, "Zone1B_Unlocked")
		if ExperimentService.IsVariantB(profile, "EXP-06_ShopPromptTiming") and not profile.GamepassesOwned["AutoCollect"] then
			Remotes.GetEvent(Remotes.Events.SoftShopNudge):FireClient(player, "AutoCollect")
		end
	elseif padId == "z2_mezzanine_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", tostring(player.UserId), 3, "Zone2_MezzanineUnlocked")
	elseif padId == "z3_rooftop_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", tostring(player.UserId), 4, "Zone3_RooftopUnlocked")
	end

	refreshPlotPads(plot, profile)
	DataService.SyncProfile(player)
	return true
end

function TycoonPadService.Init()
	Remotes.GetEvent(Remotes.Events.RequestStepPad).OnServerEvent:Connect(function(player: Player, padId: any)
		TycoonPadService.HandleStepPad(player, padId)
	end)

	-- Tutorial step completion remote (EXP-02 Simple / SuperSimple + Skip button; C4 finite-number guard)
	Remotes.GetEvent(Remotes.Events.RequestTutorialStep).OnServerEvent:Connect(function(player: Player, action: any)
		local profile = DataService.GetProfile(player.UserId)
		if not profile then
			return
		end
		if action == "Complete" or action == "Skip" then
			profile.TutorialCompleted = true
			TelemetryAggregator.RecordTutorialComplete(player.UserId)
			ExperimentService.LogOnboardingStep(player, profile, 3, "Tutorial_" .. tostring(action))
			DataService.SyncProfile(player)
		elseif isFiniteNumber(action) then
			profile.TutorialStep = math.clamp(math.floor(action), 1, 4)
			DataService.SyncProfile(player)
		end
	end)
end

function TycoonPadService.CleanupPlayer(userId: number)
	lastPadStep[userId] = nil
end

return TycoonPadService
