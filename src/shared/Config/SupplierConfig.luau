--!strict
-- 13-Tier Supplier Delivery Vehicle Ladder (10x Visible Supply Quantity per Tier + 4 Checkpoint Spawners)

local SupplierConfig = {}

SupplierConfig.MERGE_RATIO = 5 -- Automatic 5-to-1 merge
SupplierConfig.MAX_TIER = 13
SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT = 10 -- TRAP 3: Never spawn 100 overlapping trucks

export type SupplierTierSpec = {
	Tier: number,
	Name: string,
	ModelName: string,
	Lane: "Road" | "Canal" | "Air" | "Orbital",
	SuppliesPerDrop: number,
	SuppliesLabel: string,
	ValueMult: number,
	TripDurationSec: number,
	CheckpointZone: string?, -- Non-nil when directly hireable via Checkpoint Green Pad
	BaseHireCost: number?,
}

SupplierConfig.Tiers = {
	[1] = { Tier = 1, Name = "Walker NPC", ModelName = "Veh_01_WalkerCart", Lane = "Road", SuppliesPerDrop = 10, SuppliesLabel = "+10", ValueMult = 1.0, TripDurationSec = 6.0, CheckpointZone = "Zone1A", BaseHireCost = 45 },
	[2] = { Tier = 2, Name = "Bicycle", ModelName = "Veh_02_Bicycle", Lane = "Road", SuppliesPerDrop = 100, SuppliesLabel = "+100", ValueMult = 1.6, TripDurationSec = 5.5 },
	[3] = { Tier = 3, Name = "Car", ModelName = "Veh_03_Car", Lane = "Road", SuppliesPerDrop = 1000, SuppliesLabel = "+1K", ValueMult = 2.5, TripDurationSec = 5.0 },
	[4] = { Tier = 4, Name = "Small Truck", ModelName = "Veh_04_SmallTruck", Lane = "Road", SuppliesPerDrop = 10000, SuppliesLabel = "+10K", ValueMult = 4.0, TripDurationSec = 5.0, CheckpointZone = "Zone1B", BaseHireCost = 12000 },
	[5] = { Tier = 5, Name = "Refrigerated Truck", ModelName = "Veh_05_RefrigeratedTruck", Lane = "Road", SuppliesPerDrop = 100000, SuppliesLabel = "+100K", ValueMult = 6.0, TripDurationSec = 5.0 },
	[6] = { Tier = 6, Name = "Container Truck", ModelName = "Veh_06_ContainerTruck", Lane = "Road", SuppliesPerDrop = 1000000, SuppliesLabel = "+1M", ValueMult = 9.0, TripDurationSec = 5.5 },
	[7] = { Tier = 7, Name = "18-Wheeler Rig", ModelName = "Veh_07_18WheelerRig", Lane = "Road", SuppliesPerDrop = 10000000, SuppliesLabel = "+10M", ValueMult = 14.0, TripDurationSec = 6.0 },
	[8] = { Tier = 8, Name = "River Boat", ModelName = "Veh_08_RiverBoat", Lane = "Canal", SuppliesPerDrop = 100000000, SuppliesLabel = "+100M", ValueMult = 22.0, TripDurationSec = 6.5, CheckpointZone = "Zone2", BaseHireCost = 12000000 },
	[9] = { Tier = 9, Name = "Big Cargo Trawler", ModelName = "Veh_09_CargoTrawler", Lane = "Canal", SuppliesPerDrop = 1000000000, SuppliesLabel = "+1B", ValueMult = 32.0, TripDurationSec = 7.0 },
	[10] = { Tier = 10, Name = "Ocean Container Ship", ModelName = "Veh_10_OceanContainerShip", Lane = "Canal", SuppliesPerDrop = 10000000000, SuppliesLabel = "+10B", ValueMult = 46.0, TripDurationSec = 7.5 },
	[11] = { Tier = 11, Name = "Cargo Prop Plane", ModelName = "Veh_11_CargoPropPlane", Lane = "Air", SuppliesPerDrop = 100000000000, SuppliesLabel = "+100B", ValueMult = 66.0, TripDurationSec = 6.0, CheckpointZone = "Zone3", BaseHireCost = 16000000000 },
	[12] = { Tier = 12, Name = "Heavy Air-Freighter", ModelName = "Veh_12_HeavyAirFreighter", Lane = "Air", SuppliesPerDrop = 1000000000000, SuppliesLabel = "+1T", ValueMult = 90.0, TripDurationSec = 6.5 },
	[13] = { Tier = 13, Name = "Cosmic Spaceship", ModelName = "Veh_13_CosmicSpaceship", Lane = "Orbital", SuppliesPerDrop = 10000000000000, SuppliesLabel = "+10T", ValueMult = 120.0, TripDurationSec = 5.5 },
}

-- Returns the highest owned Supplier tier (minimum 1 — starter Lv 1 Walker always active for free)
function SupplierConfig.GetHighestTier(ownedSuppliers: { [number]: number }): number
	local highest = 1
	for tier = SupplierConfig.MAX_TIER, 1, -1 do
		if (ownedSuppliers[tier] or 0) > 0 then
			highest = tier
			break
		end
	end
	return highest
end

function SupplierConfig.GetFleetValueMultiplier(ownedSuppliers: { [number]: number }): number
	local highest = SupplierConfig.GetHighestTier(ownedSuppliers)
	return SupplierConfig.Tiers[highest].ValueMult
end

-- Computes total supplies generated per second across all owned tiers (starter Lv 1 Walker floor guarantees zero soft-lock!)
function SupplierConfig.GetSuppliesPerSecond(ownedSuppliers: { [number]: number }): number
	local total = 0
	local hasAny = false
	for tier = 1, SupplierConfig.MAX_TIER do
		local count = ownedSuppliers[tier] or 0
		if count > 0 then
			hasAny = true
			local spec = SupplierConfig.Tiers[tier]
			total += (spec.SuppliesPerDrop / spec.TripDurationSec) * count
		end
	end
	if not hasAny then
		local starter = SupplierConfig.Tiers[1]
		return starter.SuppliesPerDrop / starter.TripDurationSec
	end
	return total
end

-- Checkpoint Spawner Pad dynamic price scaling (prevents exponential wall via Zone Checkpoints)
function SupplierConfig.GetCheckpointHireCost(tier: number, totalPurchasesForTier: number, exp03DiscountActive: boolean): number
	local spec = SupplierConfig.Tiers[tier]
	assert(spec and spec.BaseHireCost, "Tier is not a checkpoint spawner: " .. tostring(tier))
	-- v2.2 Costly 5->1 merge curve capped at 30 steps so food/room income drives progression (TRAP 1)
	local rate = if tier >= 11 then 1.20 elseif tier >= 8 then 1.19 else 1.18
	local steps = math.clamp(totalPurchasesForTier, 0, 30)
	local scaled = spec.BaseHireCost * (rate ^ steps)
	-- Spec Delta EXP-03 Variant B: -20% faster first 3 merges on Zone 1A hires
	if tier == 1 and exp03DiscountActive then
		scaled *= 0.80
	end
	return math.max(10, math.floor(scaled + 0.5))
end

return SupplierConfig
