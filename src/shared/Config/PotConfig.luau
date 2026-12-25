--!strict
-- 5 Hot Pot Vessels & Customer-Weighted Pot Roll Tables (Zero Manual Pot Upgrades)

local PotConfig = {}

export type PotSpec = {
	Tier: number,
	Id: string,
	Name: string,
	Rarity: "Common" | "Rare" | "Epic" | "Legendary" | "Mythic",
	BrothDesc: string,
	Multiplier: number,
	ModelName: string,
	IconFile: string,
}

PotConfig.Vessels = {
	[1] = { Tier = 1, Id = "pot_01_single", Name = "Single Pot", Rarity = "Common", BrothDesc = "Clear Bone Broth", Multiplier = 1.0, ModelName = "Pot_01_Single_v2", IconFile = "pot_01_single.png" },
	[2] = { Tier = 2, Id = "pot_02_yinyang", Name = "Yin-Yang Dual Pot", Rarity = "Rare", BrothDesc = "Mala & Tomato/Bone", Multiplier = 2.5, ModelName = "Pot_02_YinYang_v2", IconFile = "pot_02_yinyang.png" },
	[3] = { Tier = 3, Id = "pot_03_quad", Name = "Quad-Grid 4-Flavor Pot", Rarity = "Epic", BrothDesc = "Mala, Tomato, Mushroom, Chicken", Multiplier = 6.0, ModelName = "Pot_03_QuadGrid_v2", IconFile = "pot_03_quad.png" },
	[4] = { Tier = 4, Id = "pot_04_ninegrid", Name = "9-Grid Chongqing Spicy Pot", Rarity = "Legendary", BrothDesc = "Melting Butter Bear / Fish Maw", Multiplier = 18.0, ModelName = "Pot_04_NineGridButterBear_v2", IconFile = "pot_04_ninegrid.png" },
	[5] = { Tier = 5, Id = "pot_05_royal_dragon", Name = "Royal Dragon Banquet Pot", Rarity = "Mythic", BrothDesc = "Imperial Dragon Centerpiece", Multiplier = 50.0, ModelName = "Pot_05_RoyalDragonBanquet_v2", IconFile = "pot_05_royal_dragon.png" },
}

-- v2.2 Recessed flange_y0 scaling factors matching hollowed table wells:
--   4-Seat / Booth (2.4 stud rim): 1.00x
--   VIP Baojian / Veranda Stone (3.05 stud rim): 1.27x
--   Lazy Susan Banquet / Presidential Water Pavilion (4.15 stud rim): 1.73x
PotConfig.RECESS_SCALE_BY_ROOM = {
	Normal = 1.00,
	Booth = 1.00,
	VIP = 1.27,
	Rooftop = 1.27,
	Banquet = 1.73,
	Presidential = 1.73,
}

-- Tabletop flange Y relative to floor top (flange_y0 sits flush on tabletop lip!)
PotConfig.TABLE_TOP_Y_BY_ROOM = {
	Normal = 3.01,
	Booth = 3.01,
	Rooftop = 3.016,
	VIP = 3.11,
	Banquet = 3.41,
	Presidential = 4.61, -- 3.41 table + 1.20 Pav_Plinth raised dais
}

function PotConfig.GetScaleForRoomType(roomType: string?): number
	if not roomType then
		return 1.00
	end
	return PotConfig.RECESS_SCALE_BY_ROOM[roomType] or 1.00
end

function PotConfig.GetTableTopYForRoomType(roomType: string?): number
	if not roomType then
		return 3.01
	end
	return PotConfig.TABLE_TOP_Y_BY_ROOM[roomType] or 3.01
end

-- Customer-Level Weighted Pot Roll Brackets (GDD §4 Page 12)
PotConfig.WeightBrackets = {
	Casual = { 75, 20, 5, 0, 0 },       -- Lv 1-5 (Zone 1A)
	Foodie = { 30, 40, 22, 7, 1 },      -- Lv 6-15 (Zone 1B)
	VIPBanquet = { 0, 15, 35, 35, 15 }, -- Lv 16-30 (Zone 2 — Exact GDD §4 table)
	Tycoon = { 0, 5, 20, 45, 30 },      -- Lv 31-50+ (Zone 3 Rooftop / Presidential)
}

function PotConfig.RollPotForCustomer(customerLv: number, rngVal: number?): PotSpec
	local weights = if customerLv >= 31
		then PotConfig.WeightBrackets.Tycoon
		elseif customerLv >= 16 then PotConfig.WeightBrackets.VIPBanquet
		elseif customerLv >= 6 then PotConfig.WeightBrackets.Foodie
		else PotConfig.WeightBrackets.Casual

	local total = 0
	for _, w in ipairs(weights) do
		total += w
	end
	local roll = (rngVal or math.random()) * total
	local acc = 0
	for tier = 1, 5 do
		acc += weights[tier]
		if roll <= acc then
			return PotConfig.Vessels[tier]
		end
	end
	return PotConfig.Vessels[1]
end

return PotConfig
