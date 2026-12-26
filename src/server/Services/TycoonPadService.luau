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

	local function countUnlockedPads(unlockedPads: { [string]: boolean }): number
		local count = 0
		for _, unlocked in pairs(unlockedPads) do
			if unlocked then
				count += 1
			end
		end
		return count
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

	-- Per-button / per-upgrade analytics + PadPurchaseMilestones funnel (Steps 1..10)
	local uniqueUnlocked = countUnlockedPads(profile.UnlockedPads)
	if type(ExperimentService.LogPadPurchase) == "function" then
		ExperimentService.LogPadPurchase(player, profile, padId, pad.Zone, uniqueUnlocked, pad.Repeatable == true)
	end
	if type(TelemetryAggregator.RecordPadPurchase) == "function" then
		TelemetryAggregator.RecordPadPurchase(player.UserId, padId, pad.Zone, uniqueUnlocked)
	end

	-- Broadcast automatic 5-to-1 cascading merges (ZERO Merge UI!) + MergeProgression funnel
	if #merges > 0 then
		local toastEv = Remotes.GetEvent(Remotes.Events.AutoMergeToast)
		for cascadeIdx, m in ipairs(merges) do
			profile.Zone1BFirstMergesCount += 1
			profile.TotalMerges = (profile.TotalMerges or 0) + 1
			if type(TelemetryAggregator.RecordMergeDetail) == "function" then
				TelemetryAggregator.RecordMergeDetail(player.UserId, m.Category, m.Role, m.ToTier, cascadeIdx)
			else
				TelemetryAggregator.RecordMerge(player.UserId)
			end
			if type(ExperimentService.LogMergeProgression) == "function" then
				ExperimentService.LogMergeProgression(player, profile, m.Category, m.Role, m.ToTier, cascadeIdx)
			else
				ExperimentService.LogCustomMetric(player, profile, "AutoMerge_5to1", m.ToTier)
			end
			toastEv:FireClient(player, m)
		end
	end

	-- C1 Fix: Onboarding funnel ONLY logs mandatory ordered steps (3 Hall, 4 Table); optional pads fire custom events!
	if padId == "z1a_starter_hall" then
		ExperimentService.LogOnboardingStep(player, profile, 3, "Tut_StarterHall")
		if type(TelemetryAggregator.RecordTutorialStep) == "function" then
			TelemetryAggregator.RecordTutorialStep(player.UserId, 3)
		end
	elseif padId == "z1a_table_ts2" then
		ExperimentService.LogOnboardingStep(player, profile, 4, "Tut_FirstTable")
		if type(TelemetryAggregator.RecordTutorialStep) == "function" then
			TelemetryAggregator.RecordTutorialStep(player.UserId, 4)
		end
	elseif padId == "z1a_kitchen_pass" then
		ExperimentService.LogCustomMetric(player, profile, "Tut_Milestone_KitchenPass", 1)
	end

	-- Zone & Floor Progression Funnel (Steps 2..7) + EXP-06 Soft Shop Nudge (H3 Fix: timed by cumulative TotalPlaytimeSec!)
	local sessionKey = tostring(player.UserId)
	local totalPlaySec = profile.TotalPlaytimeSec or 0
	if padId == "z1b_intake_conveyor" then
		TelemetryAggregator.RecordConveyorUnlock(player.UserId, totalPlaySec)
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 2, "Zone1B_ConveyorAFK")
	elseif padId == "z1b_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 3, "Zone1B_Unlocked")
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "zone1b", totalPlaySec)
		end
		if ExperimentService.IsVariantB(profile, "EXP-06_ShopPromptTiming") and not profile.GamepassesOwned["AutoCollect"] then
			Remotes.GetEvent(Remotes.Events.SoftShopNudge):FireClient(player, "AutoCollect")
			if type(ExperimentService.LogMonetizationStep) == "function" then
				ExperimentService.LogMonetizationStep(player, profile, 2, "Pass_Prompted")
			end
		end
	elseif padId == "z1b_bian_lian_stage" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 4, "Floor1_Complete")
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "floor1_complete", totalPlaySec)
		end
	elseif padId == "z2_mezzanine_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 5, "Floor2_MezzanineUnlocked")
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "floor2_unlock", totalPlaySec)
		end
	elseif padId == "z2_gallery_tea" then
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "floor2_complete", totalPlaySec)
		end
	elseif padId == "z3_rooftop_unlock" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 6, "Floor3_RooftopUnlocked")
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "floor3_unlock", totalPlaySec)
		end
	elseif padId == "z3_presidential_suite" then
		ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 7, "Floor3_PresidentialMaxed")
		if type(TelemetryAggregator.RecordFloorMilestone) == "function" then
			TelemetryAggregator.RecordFloorMilestone(player.UserId, "floor3_presidential", totalPlaySec)
		end
	end

	refreshPlotPads(plot, profile)
	DataService.SyncProfile(player)
	return true
end

local function meetsTutorialGoal(profile: any): boolean
	local unlocked = profile.UnlockedPads or {}
	return unlocked["z1a_starter_hall"] == true
		and unlocked["z1a_table_ts2"] == true
		and SupplierConfig.GetHighestTier(profile.Suppliers or {}) >= 2
end

function TycoonPadService.Init()
	Remotes.GetEvent(Remotes.Events.RequestStepPad).OnServerEvent:Connect(function(player: Player, padId: any)
		TycoonPadService.HandleStepPad(player, padId)
	end)

	-- Tutorial step completion remote (H1 server-validated goal, M2 refreshPlotPads after Skip/Complete, H2 no fake step logging)
	Remotes.GetEvent(Remotes.Events.RequestTutorialStep).OnServerEvent:Connect(function(player: Player, action: any)
		local profile = DataService.GetProfile(player.UserId)
		if not profile then
			return
		end
		if action == "Complete" then
			if not profile.TutorialCompleted and meetsTutorialGoal(profile) then
				profile.TutorialCompleted = true
				if type(DataService.GrantCash) == "function" then
					DataService.GrantCash(profile, 150)
				else
					profile.Cash += 150
					profile.LifetimeCashEarned = (profile.LifetimeCashEarned or 0) + 150
				end
				TelemetryAggregator.RecordTutorialComplete(player.UserId, false)
				ExperimentService.LogOnboardingStep(player, profile, 5, "Tut_Completed")
				ExperimentService.LogCustomMetric(player, profile, "Tutorial_Completed", 1)
				local plot = PlotService.GetPlotForUser(player.UserId)
				if plot then
					refreshPlotPads(plot, profile)
				end
				DataService.SyncProfile(player)
			end
		elseif action == "Skip" then
			if not profile.TutorialCompleted then
				profile.TutorialCompleted = true
				TelemetryAggregator.RecordTutorialComplete(player.UserId, true)
				ExperimentService.LogCustomMetric(player, profile, "Tutorial_Skipped", 1)
				-- M2 Fix: Immediately re-price Variant B's Walker pad from FREE ($0) back to $45!
				local plot = PlotService.GetPlotForUser(player.UserId)
				if plot then
					refreshPlotPads(plot, profile)
				end
				DataService.SyncProfile(player)
			end
		elseif isFiniteNumber(action) then
			local stepNum = math.clamp(math.floor(action), 1, 6)
			if stepNum > (profile.TutorialStep or 0) then
				profile.TutorialStep = stepNum
				DataService.SyncProfile(player)
			end
		end
	end)
end

function TycoonPadService.CleanupPlayer(userId: number)
	lastPadStep[userId] = nil
end

return TycoonPadService
