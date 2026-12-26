--!strict
-- 100% Optional Active Hot Pot Perks, Manager Passive AFK Harvest & Bian Lian Stage Show
-- Zero-Stall AFK Contract: Ignoring any perk prompt NEVER slows down table cooking or payouts!
-- Also hosts the optional player activities (Cook Special, Pour Soup, Clear Table), the blended
-- Star Rating and the TableActivityVFX broadcasts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)
local PlotService = require(script.Parent.PlotService)
local DiningService = require(script.Parent.DiningService)

type ActivePerk = {
	PerkId: string,
	PerkType: string,
	TableId: string,
	TipBonusMult: number, -- +50% to +200% instant tip burst
	ExpiresAt: number,
}

type PlayerPerkState = {
	NextSpawnTime: number,
	ActivePerks: { [string]: ActivePerk },
	BianLianCooldownUntil: number,
	BianLianActiveUntil: number,
	BirthdayActiveUntil: number,
	ActiveNoodleQTEUntil: number,
	LastNoodleQTE: number,
	LastSauceMix: number,
	CookReadyAt: number,
	LastClear: number,
	SeqCounter: number,
}

local PerkActivityService = {}

local stateByUser: { [number]: PlayerPerkState } = {}
local PLOT_INTERACT_MAX_DIST = 42

local function isFiniteNumber(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function isWithinPlotRange(player: Player, targetWorldPos: Vector3, maxDist: number): boolean
	local char = player.Character
	if not char then
		return true
	end
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return false
	end
	return (root.Position - targetWorldPos).Magnitude <= maxDist
end

local KITCHEN_PASS_OFFSET = Vector3.new(27.5, 0, 8.5)
local SAUCE_BAR_OFFSET = Vector3.new(1.5, 0.5, -5.5)
local STAGE_OFFSET = Vector3.new(0, 1.2, 24.25)
local KITCHEN_MAX_DIST = 22
local TABLE_MAX_DIST = 18
local CLEAR_MIN_INTERVAL = 2.0 -- keeps tidy tips bounded as table count grows to 20+

local function plotPoint(plot: PlotService.PlotRecord, offset: Vector3): Vector3
	return (plot.Origin * CFrame.new(offset.X, offset.Y, offset.Z)).Position
end

-- Stricter than isWithinPlotRange: paid activities require a real character in range.
local function isCharacterNear(player: Player, worldPos: Vector3, maxDist: number): boolean
	local char = player.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
	return root ~= nil and (root.Position - worldPos).Magnitude <= maxDist
end

-- 60% peer reviews + 40% service StarXP once reviews exist. Returns true if the rating changed.
local function recomputeStarRating(profile: any): boolean
	local serviceStars = 3.0 + math.min(2.0, (profile.StarXP or 0) / 1000)
	local rating = serviceStars
	local reviews = profile.ReviewCount or 0
	if reviews > 0 then
		rating = 0.6 * ((profile.ReviewScoreSum or 0) / reviews) + 0.4 * serviceStars
	end
	rating = math.clamp(math.floor(rating * 10 + 0.5) / 10, 1.0, 5.0)
	if rating == profile.StarRating then
		return false
	end
	profile.StarRating = rating
	return true
end

local function recordProfileActivity(profile: any, kind: string, earnedCash: number?)
	profile.ActivityCounts = profile.ActivityCounts or {}
	profile.ActivityCounts[kind] = (profile.ActivityCounts[kind] or 0) + 1
	if earnedCash and earnedCash > 0 then
		profile.LifetimeCashEarned = (profile.LifetimeCashEarned or 0) + earnedCash
	end
end

local function broadcastActivity(payload: { [string]: any })
	Remotes.GetEvent(Remotes.Events.TableActivityVFX):FireAllClients(payload)
end

local function popup(player: Player, amount: number, worldPos: Vector3, title: string)
	Remotes.GetEvent(Remotes.Events.FloatingCashPopup):FireClient(player, {
		Amount = amount,
		WorldPos = worldPos + Vector3.new(0, 5, 0),
		Label = string.format("%s +%s", title, EconomyConfig.FormatCash(amount)),
	})
end

local PERK_POOL = {
	{ Type = "FoamSkim", Mult = 0.60 },
	{ Type = "BrothRefill", Mult = 0.85 },
	{ Type = "BoilOverSave", Mult = 1.25 },
	{ Type = "CompanionBear", Mult = 1.50 },
	{ Type = "BirthdaySwarm", Mult = 2.00 }, -- Also activates 1.5x Viral Hype room buff!
}

local function getState(userId: number): PlayerPerkState
	local s = stateByUser[userId]
	if not s then
		s = {
			NextSpawnTime = os.clock() + 18,
			ActivePerks = {},
			BianLianCooldownUntil = 0,
			BianLianActiveUntil = 0,
			BirthdayActiveUntil = 0,
			ActiveNoodleQTEUntil = 0,
			LastNoodleQTE = 0,
			LastSauceMix = 0,
			CookReadyAt = 0,
			LastClear = 0,
			SeqCounter = 0,
		}
		stateByUser[userId] = s
	end
	return s
end

local function refreshRoomBuff(userId: number, s: PlayerPerkState)
	local now = os.clock()
	local mult = 1.0
	if now < s.BianLianActiveUntil then
		mult *= EconomyConfig.BIAN_LIAN_TIP_MULT
	end
	if now < s.BirthdayActiveUntil then
		mult *= EconomyConfig.BIRTHDAY_SWARM_MULT
	end
	DiningService.SetActiveBuffMultiplier(userId, mult)
end

function PerkActivityService.TickPlayer(player: Player, _dt: number)
	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	if not profile or not plot then
		return
	end

	local s = getState(player.UserId)
	local now = os.clock()
	refreshRoomBuff(player.UserId, s)

	-- CustomerModeService writes the raw peer average on each review; re-apply the blend.
	if recomputeStarRating(profile) then
		DataService.SyncProfile(player)
	end

	-- Expire old optional prompts & let Managers (Lv 2+) passively harvest 15%-60% while AFK!
	local highestManager = StaffConfig.GetHighestRoleTier(profile.Staff.Manager)
	local passiveRate = StaffConfig.GetManagerPassiveHarvestRate(highestManager)

	for perkId, perk in pairs(s.ActivePerks) do
		if now >= perk.ExpiresAt then
			s.ActivePerks[perkId] = nil
			if passiveRate > 0 then
				local passiveTip = math.max(5, math.floor(math.max(20, profile.RollingCashPerMin * 0.15) * perk.TipBonusMult * passiveRate))
				profile.Cash += passiveTip
				DataService.SyncProfile(player)
			end
		end
	end

	-- Spawn new optional table perk prompt on EXP-04 cadence (45s vs 30s)
	if now >= s.NextSpawnTime then
		local interval = ExperimentConfig.GetPerkIntervalSec(profile.Experiments)
		s.NextSpawnTime = now + interval

		local tables = DiningService.GetActiveTables(player.UserId)
		local diningTables = {}
		for _, t in pairs(tables) do
			if t.State == "Dining" then
				table.insert(diningTables, t)
			end
		end
		if #diningTables > 0 then
			local pickedTable = diningTables[math.random(1, #diningTables)]
			local pickedPerk = PERK_POOL[math.random(1, #PERK_POOL)]
			s.SeqCounter += 1
			local perkId = string.format("perk_%d_%d", player.UserId, s.SeqCounter)
			local entry: ActivePerk = {
				PerkId = perkId,
				PerkType = pickedPerk.Type,
				TableId = pickedTable.TableId,
				TipBonusMult = pickedPerk.Mult,
				ExpiresAt = now + 18,
			}
			s.ActivePerks[perkId] = entry
			-- Open Noodle QTE window if Bian Lian Stage is unlocked
			if profile.UnlockedPads["z1b_bian_lian_stage"] then
				s.ActiveNoodleQTEUntil = now + 18
			end
			Remotes.GetEvent(Remotes.Events.TablePerkSpawned):FireClient(player, entry)
		end
	end
end

function PerkActivityService.Init()
	-- 1. Optional Table Perk Trigger (Foam Skim, Broth Refill, Boil-Over Save, Bear Plushie, Birthday Swarm)
	Remotes.GetEvent(Remotes.Events.RequestTriggerTablePerk).OnServerEvent:Connect(function(player: Player, perkId: any)
		if type(perkId) ~= "string" then
			return
		end
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		if not isWithinPlotRange(player, plot.Origin.Position, PLOT_INTERACT_MAX_DIST) then
			return
		end
		local s = getState(player.UserId)
		local perk = s.ActivePerks[perkId]
		if not perk or os.clock() >= perk.ExpiresAt then
			return
		end
		s.ActivePerks[perkId] = nil

		local tipAmount = math.max(15, math.floor(math.max(30, profile.RollingCashPerMin * 0.25) * perk.TipBonusMult))
		profile.Cash += tipAmount
		profile.StarXP += 10
		recordProfileActivity(profile, "table_perk", tipAmount)
		recomputeStarRating(profile)

		if perk.PerkType == "BirthdaySwarm" then
			s.BirthdayActiveUntil = os.clock() + 20
			refreshRoomBuff(player.UserId, s)
		end

		ExperimentService.LogCustomMetric(player, profile, "TablePerk_" .. perk.PerkType, 1)
		if type(ExperimentService.LogActiveGameplayStep) == "function" then
			ExperimentService.LogActiveGameplayStep(player, profile, 5, "FirstTablePerk")
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "table_perk")
		end
		Remotes.GetEvent(Remotes.Events.FloatingCashPopup):FireClient(player, {
			Amount = tipAmount,
			WorldPos = plot.CashierPos + Vector3.new(0, 5, 0),
			Label = string.format("%s +%s!", perk.PerkType, EconomyConfig.FormatCash(tipAmount)),
		})
		broadcastActivity({
			Kind = "PerkSuccess",
			PlotIndex = plot.PlotIndex,
			TableId = perk.TableId,
			WorldPos = DiningService.GetTableWorldPos(plot, perk.TableId),
			PerkType = perk.PerkType,
			ByPlayer = true,
		})
		DataService.SyncProfile(player)
	end)

	-- 2. Bian Lian Stage Show (90s server-authoritative cooldown -> +200% Hype, +50% room tips for 25s)
	Remotes.GetEvent(Remotes.Events.RequestStartBianLian).OnServerEvent:Connect(function(player: Player)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		if not profile.UnlockedPads["z1b_bian_lian_stage"] then
			return
		end
		if not isWithinPlotRange(player, plot.Origin.Position, PLOT_INTERACT_MAX_DIST + 12) then
			return
		end
		local s = getState(player.UserId)
		local now = os.clock()
		if now < s.BianLianCooldownUntil then
			return
		end

		s.BianLianActiveUntil = now + EconomyConfig.BIAN_LIAN_DURATION_SEC
		s.BianLianCooldownUntil = now + EconomyConfig.BIAN_LIAN_COOLDOWN_SEC
		s.ActiveNoodleQTEUntil = now + EconomyConfig.BIAN_LIAN_DURATION_SEC
		refreshRoomBuff(player.UserId, s)
		recordProfileActivity(profile, "bian_lian", 0)

		ExperimentService.LogCustomMetric(player, profile, "BianLianShowStarted", 1)
		if type(ExperimentService.LogActiveGameplayStep) == "function" then
			ExperimentService.LogActiveGameplayStep(player, profile, 6, "FirstBianLianOrCustomerMode")
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "bian_lian")
		end
		Remotes.GetEvent(Remotes.Events.BianLianState):FireAllClients({
			PlotIndex = plot.PlotIndex,
			OwnerUserId = player.UserId,
			ActiveDurationSec = EconomyConfig.BIAN_LIAN_DURATION_SEC,
			CooldownSec = EconomyConfig.BIAN_LIAN_COOLDOWN_SEC,
		})
	end)

	-- 3. Noodle Dance QTE (High #1 Fix: requires unlocked Bian Lian Stage, active server QTE window, plot range & finite accuracy!)
	Remotes.GetEvent(Remotes.Events.RequestCompleteNoodleQTE).OnServerEvent:Connect(function(player: Player, accuracy: any)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot or not isFiniteNumber(accuracy) then
			return
		end
		if not profile.UnlockedPads["z1b_bian_lian_stage"] then
			return
		end
		if not isWithinPlotRange(player, plot.Origin.Position, PLOT_INTERACT_MAX_DIST) then
			return
		end
		local s = getState(player.UserId)
		local now = os.clock()
		if now >= s.ActiveNoodleQTEUntil or (now - s.LastNoodleQTE) < 12 then
			return
		end
		s.LastNoodleQTE = now
		s.ActiveNoodleQTEUntil = 0 -- Consume active QTE prompt!
		local clamped = math.clamp(accuracy, 0, 1)
		local bonus = math.max(20, math.floor(profile.RollingCashPerMin * 0.20 * (0.5 + clamped)))
		profile.Cash += bonus
		profile.StarXP += EconomyConfig.NOODLE_STAR_XP
		recordProfileActivity(profile, "noodle_qte", bonus)
		recomputeStarRating(profile)
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "noodle_qte")
		end
		local stagePos = plotPoint(plot, STAGE_OFFSET)
		popup(player, bonus, stagePos, "NOODLE DANCE")
		broadcastActivity({
			Kind = "NoodleQTE",
			PlotIndex = plot.PlotIndex,
			WorldPos = stagePos,
			Quality = clamped,
			ByPlayer = true,
		})
		DataService.SyncProfile(player)
	end)

	-- 4. DIY Sauce Mixing Optional Tip Burst (requires unlocked Sauce Bar & proximity!)
	Remotes.GetEvent(Remotes.Events.RequestMixSauceBar).OnServerEvent:Connect(function(player: Player)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot or not profile.UnlockedPads["z1b_diy_sauce_bar"] then
			return
		end
		local saucePos = plotPoint(plot, SAUCE_BAR_OFFSET)
		if not isWithinPlotRange(player, saucePos, 24) then
			return
		end
		local s = getState(player.UserId)
		local now = os.clock()
		if (now - s.LastSauceMix) < 15 then
			return
		end
		s.LastSauceMix = now
		local bonus = math.max(25, math.floor(profile.RollingCashPerMin * 0.18))
		profile.Cash += bonus
		recordProfileActivity(profile, "sauce_mix", bonus)
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "sauce_mix")
		end
		broadcastActivity({ Kind = "SauceMix", PlotIndex = plot.PlotIndex, WorldPos = saucePos, ByPlayer = true })
		DataService.SyncProfile(player)
	end)

	-- 5. Cook Special at the Kitchen Pass (25s cooldown; next seated table gets the Chef's Special bill)
	Remotes.GetEvent(Remotes.Events.RequestCookDish).OnServerEvent:Connect(function(player: Player, accuracy: any)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot or not isFiniteNumber(accuracy) then
			return
		end
		if not EconomyConfig.CanCookSpecial(profile.UnlockedPads) then
			return
		end
		local kitchenPos = plotPoint(plot, KITCHEN_PASS_OFFSET)
		if not isCharacterNear(player, kitchenPos, KITCHEN_MAX_DIST) then
			return
		end
		local s = getState(player.UserId)
		local now = os.clock()
		if now < s.CookReadyAt then
			return
		end
		s.CookReadyAt = now + EconomyConfig.COOK_COOLDOWN_SEC

		local clamped = math.clamp(accuracy, 0, 1)
		local tip = EconomyConfig.ComputeCookTip(profile.RollingCashPerMin, clamped)
		profile.Cash += tip
		profile.StarXP += if clamped >= EconomyConfig.COOK_PERFECT_ACCURACY
			then EconomyConfig.COOK_STAR_XP_PERFECT
			else EconomyConfig.COOK_STAR_XP
		recordProfileActivity(profile, "cook_special", tip)
		recomputeStarRating(profile)
		DiningService.GrantNextTableBonus(player.UserId, EconomyConfig.CHEF_SPECIAL_BONUS)

		ExperimentService.LogCustomMetric(player, profile, "CookSpecial", 1)
		ExperimentService.LogOnboardingStep(player, profile, 7, "Tut_FirstActiveCook")
		if type(ExperimentService.LogActiveGameplayStep) == "function" then
			ExperimentService.LogActiveGameplayStep(player, profile, 2, "FirstCookSpecial")
		end
		if type(TelemetryAggregator.RecordTutorialStep) == "function" then
			TelemetryAggregator.RecordTutorialStep(player.UserId, 7)
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "cook_special")
		end
		popup(player, tip, kitchenPos, "CHEF'S SPECIAL")
		broadcastActivity({
			Kind = "KitchenCook",
			PlotIndex = plot.PlotIndex,
			WorldPos = kitchenPos,
			Quality = clamped,
			ByPlayer = true,
		})
		DataService.SyncProfile(player)
	end)

	-- 6. Optional Pour Soup Base assist (+25% on that table's pending bill)
	Remotes.GetEvent(Remotes.Events.RequestPourSoupBase).OnServerEvent:Connect(function(player: Player, tableId: any)
		if type(tableId) ~= "string" then
			return
		end
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		local tablePos = DiningService.GetTableWorldPos(plot, tableId)
		if not tablePos or not isCharacterNear(player, tablePos, TABLE_MAX_DIST) then
			return
		end
		local tbl, bonus = DiningService.TryPourSoup(player.UserId, tableId)
		if not tbl then
			return
		end
		profile.StarXP += EconomyConfig.SOUP_STAR_XP
		recordProfileActivity(profile, "soup_pour", 0)
		recomputeStarRating(profile)
		if type(ExperimentService.LogActiveGameplayStep) == "function" then
			ExperimentService.LogActiveGameplayStep(player, profile, 3, "FirstSoupPour")
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "soup_pour")
		end
		popup(player, bonus, tablePos, "SOUP POUR") -- paid out with the bill at checkout
		broadcastActivity({
			Kind = "PourSoup",
			PlotIndex = plot.PlotIndex,
			TableId = tableId,
			WorldPos = tablePos,
			IsVIP = tbl.IsVIP,
			ByPlayer = true,
		})
		DataService.SyncProfile(player)
	end)

	-- 7. Optional early Clear Table assist (tidy tip + next party seats almost instantly)
	Remotes.GetEvent(Remotes.Events.RequestClearTable).OnServerEvent:Connect(function(player: Player, tableId: any)
		if type(tableId) ~= "string" then
			return
		end
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		local tablePos = DiningService.GetTableWorldPos(plot, tableId)
		if not tablePos or not isCharacterNear(player, tablePos, TABLE_MAX_DIST) then
			return
		end
		local s = getState(player.UserId)
		local now = os.clock()
		if now - s.LastClear < CLEAR_MIN_INTERVAL then
			return
		end
		local tbl = DiningService.TryClearTable(player.UserId, tableId)
		if not tbl then
			return
		end
		s.LastClear = now
		local tip = EconomyConfig.ComputeTidyTip(profile.RollingCashPerMin)
		profile.Cash += tip
		profile.StarXP += EconomyConfig.CLEAR_STAR_XP
		recordProfileActivity(profile, "clear_table", tip)
		recomputeStarRating(profile)
		if type(ExperimentService.LogActiveGameplayStep) == "function" then
			ExperimentService.LogActiveGameplayStep(player, profile, 4, "FirstClearTable")
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "clear_table")
		end
		popup(player, tip, tablePos, "TIDY TIP")
		broadcastActivity({
			Kind = "ClearTable",
			PlotIndex = plot.PlotIndex,
			TableId = tableId,
			WorldPos = tablePos,
			IsVIP = tbl.IsVIP,
			ByPlayer = true,
		})
		DataService.SyncProfile(player)
	end)
end

function PerkActivityService.CleanupPlayer(userId: number)
	stateByUser[userId] = nil
end

return PerkActivityService
