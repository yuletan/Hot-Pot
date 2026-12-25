--!strict
-- Server-Authoritative Lightweight Dining Simulation (TRAP 2 & Zero-Stall AFK Compliant!)
-- * ZERO server Humanoids or PathfindingService! Runs deterministic table state timers on server
--   and broadcasts compact DiningVisualEvents so clients smoothly animate CFrame spline walking,
--   Gold Lantern Express Elevator 0.5s shimmer teleports, and 1-Leader + follower banquet groups.
-- * 100% Zero-Stall AFK Contract: Tables ALWAYS cook, dine, pay at Level 1 Cashier, and clear automatically.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local FoodConfig = require(Shared.Config.FoodConfig)
local PotConfig = require(Shared.Config.PotConfig)
local PadConfig = require(Shared.Config.PadConfig)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local GamepassConfig = require(Shared.Config.GamepassConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)
local PlotService = require(script.Parent.PlotService)

export type TableSession = {
	TableId: string,
	RoomType: string,
	Floor: number,
	Seats: number,
	State: "Open" | "Dining",
	TimerSec: number,
	MealDurationSec: number,
	CustomerLv: number,
	DishId: string,
	PotTier: number,
	PendingBill: number,
}

local DiningService = {}

local tablesByUser: { [number]: { [string]: TableSession } } = {}
local lastCashCollect: { [number]: number } = {}
local activeBuffMultByUser: { [number]: number } = {} -- Set by PerkActivityService (Bian Lian / Birthday)
local revenueLedgerByUser: { [number]: { { Time: number, Amount: number } } } = {}
local revenueStartTimeByUser: { [number]: number } = {}
local CASHIER_COLLECT_DISTANCE = 20
local ROLLING_WINDOW_SEC = 60

local function recordRestaurantRevenue(userId: number, profile: any, amount: number)
	local now = os.clock()
	local ledger = revenueLedgerByUser[userId]
	if not ledger then
		ledger = {}
		revenueLedgerByUser[userId] = ledger
		revenueStartTimeByUser[userId] = now
	end
	table.insert(ledger, { Time = now, Amount = amount })

	-- Prune entries older than ROLLING_WINDOW_SEC and compute true restaurant-wide $/min
	local cutoff = now - ROLLING_WINDOW_SEC
	local writeIdx = 1
	local windowSum = 0
	for i = 1, #ledger do
		local entry = ledger[i]
		if entry.Time >= cutoff then
			ledger[writeIdx] = entry
			writeIdx += 1
			windowSum += entry.Amount
		end
	end
	for i = writeIdx, #ledger do
		ledger[i] = nil
	end

	local elapsed = math.clamp(now - (revenueStartTimeByUser[userId] or now), 10, ROLLING_WINDOW_SEC)
	local ratePerMin = windowSum * (60 / elapsed)
	profile.RollingCashPerMin = math.floor(ratePerMin + 0.5)
end

local function getFloorForRoom(roomType: string): number
	if roomType == "Rooftop" or roomType == "Presidential" then
		return 3
	elseif roomType == "VIP" or roomType == "Banquet" then
		return 2
	end
	return 1
end

local function ensureUnlockedTables(profile: any, userId: number): { [string]: TableSession }
	local tmap = tablesByUser[userId]
	if not tmap then
		tmap = {}
		tablesByUser[userId] = tmap
	end

	for _, pad in ipairs(PadConfig.Pads) do
		if pad.Kind == "Table" and profile.UnlockedPads[pad.Id] and not tmap[pad.Id] then
			local roomType = pad.RoomType or "Normal"
			tmap[pad.Id] = {
				TableId = pad.Id,
				RoomType = roomType,
				Floor = getFloorForRoom(roomType),
				Seats = pad.SeatsAdded or 4,
				State = "Open",
				TimerSec = 1.5,
				MealDurationSec = 10.0,
				CustomerLv = 1,
				DishId = "dish_01_napa_cabbage",
				PotTier = 1,
				PendingBill = 0,
			}
		end
	end
	return tmap
end

function DiningService.SetActiveBuffMultiplier(userId: number, mult: number)
	activeBuffMultByUser[userId] = math.max(1.0, mult)
end

function DiningService.GetActiveTables(userId: number): { [string]: TableSession }
	return tablesByUser[userId] or {}
end

function DiningService.GetGuestCounts(userId: number): (number, number)
	local seated = 0
	local cap = 0
	for _, t in pairs(tablesByUser[userId] or {}) do
		cap += t.Seats
		if t.State == "Dining" then
			seated += t.Seats
		end
	end
	return seated, cap
end

function DiningService.TickPlayer(player: Player, dt: number)
	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	if not profile or not plot then
		return
	end

	local tmap = ensureUnlockedTables(profile, player.UserId)
	local highestChefLv = StaffConfig.GetHighestRoleTier(profile.Staff.Cook)
	local highestServerLv = StaffConfig.GetHighestRoleTier(profile.Staff.Server)
	local highestPerformerLv = StaffConfig.GetHighestRoleTier(profile.Staff.Performer)
	-- Playtime Rewards temporary buffs: 2x Customers (2x turnover) & Speed Boost (+35%/+50% service speed)
	local nowUnix = os.time()
	local tempBuffs = profile.ActiveTempBuffs
	local doubleCustMult = if type(tempBuffs) == "table" and type(tempBuffs.DoubleCustomersUntil) == "number" and tempBuffs.DoubleCustomersUntil > nowUnix
		then 2.0
		else 1.0
	local tempSpeedMult = if type(tempBuffs) == "table" and type(tempBuffs.SpeedBoostUntil) == "number" and tempBuffs.SpeedBoostUntil > nowUnix
		then (tempBuffs.SpeedBoostMult or 1.35)
		else 1.0

	local robotSpeedMult = if profile.UnlockedPads["z1b_delivery_robot"] then 1.20 else 1.0
	local nailSalonTipMult = if profile.UnlockedPads["z1b_nail_salon"] then 1.15 else 1.0
	local openWaitSec = (if profile.UnlockedPads["z1b_nail_salon"] then 0.8 else 2.0) / doubleCustMult

	local serverSpeed = StaffConfig.GetServerSpeedMultiplier(highestServerLv) * robotSpeedMult * tempSpeedMult * doubleCustMult
	local supplierMult = SupplierConfig.GetFleetValueMultiplier(profile.Suppliers)

	local gpMult = 1.0
	if profile.GamepassesOwned["Cash2x"] then
		gpMult *= GamepassConfig.CASH_2X_MULT
	end
	if profile.GamepassesOwned["VIP"] then
		gpMult *= GamepassConfig.VIP_CASH_MULT
	end
	local roomBuffMult = (activeBuffMultByUser[player.UserId] or 1.0)
		* StaffConfig.GetPerformerTipBonus(highestPerformerLv)
		* nailSalonTipMult
		* gpMult

	local minLv, maxLv = PadConfig.GetCustomerLevelRange(profile.UnlockedPads)
	local anyTableStalled = false

	local visualEv = Remotes.GetEvent(Remotes.Events.DiningVisualEvent)
	local popupEv = Remotes.GetEvent(Remotes.Events.FloatingCashPopup)
	local anyChanged = false

	for _, tbl in pairs(tmap) do
		tbl.TimerSec -= dt * serverSpeed

		if tbl.State == "Open" and tbl.TimerSec <= 0 then
			-- Kitchen requires supplies to cook and serve (EXP-07 A = flat 1; EXP-07 B = room-scaled 1..500K)
			local supplyCost = ExperimentConfig.GetSupplyCostPerServing(profile.Experiments, tbl.RoomType)
			if profile.SuppliesInKitchen >= supplyCost then
				profile.SuppliesInKitchen -= supplyCost

				-- Seat a new party weighted to unlocked zone & room prestige
				local roomFloorMin = if tbl.Floor == 3 then math.max(minLv, 31) elseif tbl.Floor == 2 then math.max(minLv, 16) elseif tbl.RoomType == "Booth" then math.max(minLv, 6) else minLv
				local custLv = math.random(math.min(roomFloorMin, maxLv), maxLv)
				local dish = FoodConfig.RollDishForCustomer(highestChefLv, custLv)
				local pot = PotConfig.RollPotForCustomer(custLv)

				-- Update Food Mastery & Discovered Pots (both active and AFK advance 5-Star Mastery!)
				local servings = (profile.FoodMastery[dish.Id] or 0) + 1
				profile.FoodMastery[dish.Id] = servings
				profile.DiscoveredPots[pot.Tier] = true
				local _, masteryMult = EconomyConfig.GetMasteryState(servings)

				local bill = EconomyConfig.ComputeTablePayout({
					BaseDishValue = dish.BaseValue,
					MasteryMult = masteryMult,
					PotRarityMult = pot.Multiplier,
					SupplierTierMult = supplierMult,
					RoomType = tbl.RoomType,
					CustomerLv = custLv,
					ActiveBuffs = roomBuffMult,
				})

				tbl.State = "Dining"
				tbl.CustomerLv = custLv
				tbl.DishId = dish.Id
				tbl.PotTier = pot.Tier
				tbl.PendingBill = bill
				tbl.MealDurationSec = 9.0
				tbl.TimerSec = tbl.MealDurationSec
				anyChanged = true

				-- Notify clients to animate party entry (and Leader + Followers for Banquet tables!)
				-- v2.2: include recessed flange_y0 PotScale & TableTopY so pots sit flush in hollowed table wells
				visualEv:FireAllClients({
					Action = "SeatParty",
					PlotIndex = plot.PlotIndex,
					TableId = tbl.TableId,
					Floor = tbl.Floor,
					Seats = tbl.Seats,
					RoomType = tbl.RoomType,
					IsBanquetGroup = tbl.Seats >= 8,
					PotModel = pot.ModelName,
					PotScale = PotConfig.GetScaleForRoomType(tbl.RoomType),
					TableTopY = PotConfig.GetTableTopYForRoomType(tbl.RoomType),
					DishId = dish.Id,
					DishRarity = dish.Rarity,
					CustomerLv = custLv,
				})
			else
				-- Retry quickly once supplies arrive (never soft-locks; Normal tables always cost 1!)
				anyTableStalled = true
				tbl.TimerSec = 1.0
			end
		elseif tbl.State == "Dining" and tbl.TimerSec <= 0 then
			-- Meal complete! Upper-floor guests ride Gold Lantern Express Elevator -> pay at Unified Level 1 Cashier!
			local bill = tbl.PendingBill
			tbl.State = "Open"
			tbl.PendingBill = 0
			tbl.TimerSec = openWaitSec

			-- High #7 Fix: True restaurant-wide 60s rolling Cash/min across ALL tables
			recordRestaurantRevenue(player.UserId, profile, bill)

			-- Auto-Collect Gamepass deposits straight to Cash; otherwise stacks onto Level 1 Cashier Collect Pad
			if profile.GamepassesOwned["AutoCollect"] then
				profile.Cash += bill
			else
				profile.PendingCashAtCashier += bill
			end
			anyChanged = true

			visualEv:FireAllClients({
				Action = "CheckoutViaCashier",
				PlotIndex = plot.PlotIndex,
				TableId = tbl.TableId,
				FromFloor = tbl.Floor,
				UsedExpressElevator = tbl.Floor > 1,
				Bill = bill,
			})
			popupEv:FireClient(player, {
				Amount = bill,
				WorldPos = plot.CashierPos + Vector3.new(0, 3.5, 0),
				Label = "+" .. EconomyConfig.FormatCash(bill),
			})
		end
	end

	TelemetryAggregator.TickSession(player.UserId, dt, anyTableStalled)

	if anyChanged then
		local seated, cap = DiningService.GetGuestCounts(player.UserId)
		Remotes.GetEvent(Remotes.Events.GuestCountsSync):FireClient(player, seated, cap)
		DataService.SyncProfile(player)
	end
end

function DiningService.Init()
	-- Unified Level 1 Cashier Collect Cash Pad Remote (100% server-authoritative distance + debounce)
	Remotes.GetEvent(Remotes.Events.RequestCollectCash).OnServerEvent:Connect(function(player: Player)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot or profile.PendingCashAtCashier <= 0 then
			return
		end
		local now = os.clock()
		if (now - (lastCashCollect[player.UserId] or 0)) < 0.25 then
			return
		end

		local char = player.Character
		if char then
			local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root or (root.Position - plot.CashierPos).Magnitude > CASHIER_COLLECT_DISTANCE then
				return
			end
		end

		lastCashCollect[player.UserId] = now
		local collected = profile.PendingCashAtCashier
		profile.PendingCashAtCashier = 0
		profile.Cash += collected
		ExperimentService.LogCashEconomy(player, profile, Enum.AnalyticsEconomyFlowType.Source, collected, profile.Cash, "CashierCollect", "Level1Cashier")
		DataService.SyncProfile(player)
	end)
end

function DiningService.CleanupPlayer(userId: number)
	tablesByUser[userId] = nil
	lastCashCollect[userId] = nil
	activeBuffMultByUser[userId] = nil
	revenueLedgerByUser[userId] = nil
	revenueStartTimeByUser[userId] = nil
end

return DiningService
