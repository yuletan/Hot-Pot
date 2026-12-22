--!strict
-- Server-Authoritative 13-Tier Supply Chain Service (TRAPS 3, 5, 9 Compliant)
-- * Visible 10x Supply Quantities (+10 -> +10T) on Rear Dock pallets
-- * Starter Lv 1 Walker always active for free (zero supply-starvation soft-lock!)
-- * EXP-01 A/B: Manual Stand-to-Collect vs Slow NPC Hauler (20% speed) before Zone 1B Intake Conveyor
-- * Periodic Golden Parcels awarding optional 2x manual supply burst
-- * Emits capped visual vehicle snapshots (<= 10 simultaneous vehicles per plot) to clients

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local PlotService = require(script.Parent.PlotService)

type DockState = {
	SuppliesWaitingAtDock: number,
	HasGoldenParcel: boolean,
	GoldenParcelAmount: number,
	LastGoldenSpawnTime: number,
	LastPickupTime: number,
	AccumulatorSec: number,
}

local SupplyChainService = {}

local dockByUser: { [number]: DockState } = {}
local GOLDEN_PARCEL_COOLDOWN_SEC = 40
local DOCK_PICKUP_DISTANCE = 20

function SupplyChainService.GetOrCreateDock(userId: number): DockState
	local d = dockByUser[userId]
	if not d then
		d = {
			SuppliesWaitingAtDock = 0,
			HasGoldenParcel = false,
			GoldenParcelAmount = 0,
			LastGoldenSpawnTime = os.clock(),
			LastPickupTime = 0,
			AccumulatorSec = 0,
		}
		dockByUser[userId] = d
	end
	return d
end

-- Builds a capped visual vehicle list (<= 10 models per plot representing aggregate fleet throughput)
local function buildCappedFleetVisual(ownedSuppliers: { [number]: number }): { { Tier: number, ModelName: string, Lane: string, SuppliesLabel: string } }
	local visual = {}
	for tier = SupplierConfig.MAX_TIER, 1, -1 do
		local count = ownedSuppliers[tier] or 0
		if count > 0 then
			local spec = SupplierConfig.Tiers[tier]
			local toShow = math.min(count, SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT - #visual)
			for _ = 1, toShow do
				table.insert(visual, {
					Tier = tier,
					ModelName = spec.ModelName,
					Lane = spec.Lane,
					SuppliesLabel = spec.SuppliesLabel,
				})
			end
			if #visual >= SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT then
				break
			end
		end
	end
	if #visual == 0 then
		local starter = SupplierConfig.Tiers[1]
		table.insert(visual, {
			Tier = 1,
			ModelName = starter.ModelName,
			Lane = starter.Lane,
			SuppliesLabel = starter.SuppliesLabel,
		})
	end
	return visual
end

function SupplyChainService.TickPlayer(player: Player, dt: number)
	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	if not profile or not plot then
		return
	end

	local dock = SupplyChainService.GetOrCreateDock(player.UserId)
	local suppliesPerSec = SupplierConfig.GetSuppliesPerSecond(profile.Suppliers)
	local generated = suppliesPerSec * dt

	local hasConveyor = profile.UnlockedPads["z1b_intake_conveyor"] == true
	local hasAutoCollect = profile.GamepassesOwned["AutoCollect"] == true

	if hasConveyor or hasAutoCollect then
		-- 100% AFK Supply Automation via Zone 1B Intake Conveyor Belt or Auto-Collect Gamepass
		profile.SuppliesInKitchen += generated + dock.SuppliesWaitingAtDock
		dock.SuppliesWaitingAtDock = 0
	else
		dock.SuppliesWaitingAtDock += generated
		-- EXP-01 Variant B: Slow NPC Dock Hauler automatically carries supplies bit-by-bit (20% speed)
		if ExperimentService.IsVariantB(profile, "EXP-01_SupplyPickup") then
			local haulerTransfer = math.min(dock.SuppliesWaitingAtDock, math.max(1.5 * dt, suppliesPerSec * 0.20 * dt))
			dock.SuppliesWaitingAtDock -= haulerTransfer
			profile.SuppliesInKitchen += haulerTransfer
		end
	end

	-- Periodic Golden Parcel (optional 2x burst for active play, never blocks AFK!)
	local now = os.clock()
	if not dock.HasGoldenParcel and (now - dock.LastGoldenSpawnTime) >= GOLDEN_PARCEL_COOLDOWN_SEC then
		local highestTier = SupplierConfig.GetHighestTier(profile.Suppliers)
		dock.HasGoldenParcel = true
		dock.GoldenParcelAmount = SupplierConfig.Tiers[highestTier].SuppliesPerDrop * 2
		dock.LastGoldenSpawnTime = now
	end

	-- Broadcast lightweight fleet + dock visual snapshot every 1.0s
	dock.AccumulatorSec += dt
	if dock.AccumulatorSec >= 1.0 then
		dock.AccumulatorSec = 0
		Remotes.GetEvent(Remotes.Events.FleetSnapshot):FireAllClients({
			PlotIndex = plot.PlotIndex,
			OwnerUserId = player.UserId,
			WaitingAtDock = math.floor(dock.SuppliesWaitingAtDock),
			HasConveyor = hasConveyor,
			HasGoldenParcel = dock.HasGoldenParcel,
			GoldenParcelAmount = dock.GoldenParcelAmount,
			Vehicles = buildCappedFleetVisual(profile.Suppliers),
		})
	end
end

function SupplyChainService.Init()
	-- Manual Rear Dock Stand-to-Collect Remote (server-authoritative distance + debounce)
	Remotes.GetEvent(Remotes.Events.RequestManualSupplyPickup).OnServerEvent:Connect(function(player: Player)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		local dock = SupplyChainService.GetOrCreateDock(player.UserId)
		local now = os.clock()
		if (now - dock.LastPickupTime) < 0.35 or dock.SuppliesWaitingAtDock < 1 then
			return
		end

		local char = player.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if root and (root.Position - plot.RearDockPos).Magnitude > DOCK_PICKUP_DISTANCE then
			return
		end

		dock.LastPickupTime = now
		local amt = math.floor(dock.SuppliesWaitingAtDock)
		dock.SuppliesWaitingAtDock -= amt
		profile.SuppliesInKitchen += amt
		DataService.SyncProfile(player)
	end)

	-- Optional 2x Golden Parcel Manual Burst Remote
	Remotes.GetEvent(Remotes.Events.RequestGoldenParcelPickup).OnServerEvent:Connect(function(player: Player)
		local profile = DataService.GetProfile(player.UserId)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not profile or not plot then
			return
		end
		local dock = SupplyChainService.GetOrCreateDock(player.UserId)
		if not dock.HasGoldenParcel then
			return
		end

		local char = player.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if root and (root.Position - plot.RearDockPos).Magnitude > (DOCK_PICKUP_DISTANCE + 6) then
			return
		end

		local bonus = dock.GoldenParcelAmount
		dock.HasGoldenParcel = false
		dock.GoldenParcelAmount = 0
		dock.LastGoldenSpawnTime = os.clock()
		profile.SuppliesInKitchen += bonus
		ExperimentService.LogCustomMetric(player, profile, "GoldenParcelCollected", 1)
		DataService.SyncProfile(player)
	end)
end

function SupplyChainService.CleanupPlayer(userId: number)
	dockByUser[userId] = nil
end

return SupplyChainService
