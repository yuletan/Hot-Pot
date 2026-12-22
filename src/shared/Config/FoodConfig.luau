--!strict
-- Chef-Unlocked Food Index (31 Dishes: >= 3 Unique Dishes at Every Chef Level Lv 1-10)
-- Spec Delta: Added Lv 9 Royal Geoduck Sashimi & Lv 10 Golden Phoenix Truffle Platter per user request.

local FoodConfig = {}

export type DishSpec = {
	Id: string,
	Name: string,
	ChefLv: number,
	Rarity: "Common" | "Rare" | "Epic" | "Legendary" | "Mythic",
	BaseValue: number,
	IconFile: string,
	IconAssetId: string, -- Filled after Roblox Studio image upload (Gate A manifest)
}

FoodConfig.Dishes = {
	-- Chef Lv 1 (Common, $15 - $30) — 4 Dishes
	{ Id = "dish_01_napa_cabbage", Name = "Napa Cabbage", ChefLv = 1, Rarity = "Common", BaseValue = 15, IconFile = "dish_01_napa_cabbage.png", IconAssetId = "" },
	{ Id = "dish_02_frozen_tofu", Name = "Frozen Tofu", ChefLv = 1, Rarity = "Common", BaseValue = 20, IconFile = "dish_02_frozen_tofu.png", IconAssetId = "" },
	{ Id = "dish_03_sliced_pork", Name = "Sliced Pork", ChefLv = 1, Rarity = "Common", BaseValue = 25, IconFile = "dish_03_sliced_pork.png", IconAssetId = "" },
	{ Id = "dish_04_fish_balls", Name = "Fish Balls", ChefLv = 1, Rarity = "Common", BaseValue = 30, IconFile = "dish_04_fish_balls.png", IconAssetId = "" },

	-- Chef Lv 2 (Common, $45 - $70) — 3 Dishes
	{ Id = "dish_05_lotus_root", Name = "Lotus Root", ChefLv = 2, Rarity = "Common", BaseValue = 45, IconFile = "dish_05_lotus_root.png", IconAssetId = "" },
	{ Id = "dish_06_enoki_mushrooms", Name = "Enoki Mushrooms", ChefLv = 2, Rarity = "Common", BaseValue = 58, IconFile = "dish_06_enoki_mushrooms.png", IconAssetId = "" },
	{ Id = "dish_07_quail_eggs", Name = "Quail Eggs", ChefLv = 2, Rarity = "Common", BaseValue = 70, IconFile = "dish_07_quail_eggs.png", IconAssetId = "" },

	-- Chef Lv 3 (Rare, $110 - $160) — 3 Dishes
	{ Id = "dish_08_marbled_beef_rolls", Name = "Marbled Beef Rolls", ChefLv = 3, Rarity = "Rare", BaseValue = 110, IconFile = "dish_08_marbled_beef_rolls.png", IconAssetId = "" },
	{ Id = "dish_09_handmade_dumplings", Name = "Handmade Dumplings", ChefLv = 3, Rarity = "Rare", BaseValue = 135, IconFile = "dish_09_handmade_dumplings.png", IconAssetId = "" },
	{ Id = "dish_10_duck_blood", Name = "Duck Blood", ChefLv = 3, Rarity = "Rare", BaseValue = 160, IconFile = "dish_10_duck_blood.png", IconAssetId = "" },

	-- Chef Lv 4 (Rare, $240 - $350) — 3 Dishes
	{ Id = "dish_11_shrimp_paste", Name = "Shrimp Paste", ChefLv = 4, Rarity = "Rare", BaseValue = 240, IconFile = "dish_11_shrimp_paste.png", IconAssetId = "" },
	{ Id = "dish_12_beef_tripe", Name = "Crisp Beef Tripe", ChefLv = 4, Rarity = "Rare", BaseValue = 295, IconFile = "dish_12_beef_tripe.png", IconAssetId = "" },
	{ Id = "dish_13_pork_belly", Name = "Pork Belly Slices", ChefLv = 4, Rarity = "Rare", BaseValue = 350, IconFile = "dish_13_pork_belly.png", IconAssetId = "" },

	-- Chef Lv 5 (Epic, $550 - $800) — 3 Dishes
	{ Id = "dish_14_kung_fu_noodles", Name = "Hand-Pulled Kung Fu Noodles", ChefLv = 5, Rarity = "Epic", BaseValue = 550, IconFile = "dish_14_kung_fu_noodles.png", IconAssetId = "" },
	{ Id = "dish_15_shrimp_dumplings", Name = "Shrimp Dumplings", ChefLv = 5, Rarity = "Epic", BaseValue = 675, IconFile = "dish_15_shrimp_dumplings.png", IconAssetId = "" },
	{ Id = "dish_16_lamb_shoulder", Name = "Lamb Shoulder", ChefLv = 5, Rarity = "Epic", BaseValue = 800, IconFile = "dish_16_lamb_shoulder.png", IconAssetId = "" },

	-- Chef Lv 6 (Epic, $1,200 - $1,800) — 3 Dishes
	{ Id = "dish_17_angus_ribeye", Name = "Prime Angus Ribeye", ChefLv = 6, Rarity = "Epic", BaseValue = 1200, IconFile = "dish_17_angus_ribeye.png", IconAssetId = "" },
	{ Id = "dish_18_seafood_platter", Name = "Seafood Platter Mix", ChefLv = 6, Rarity = "Epic", BaseValue = 1500, IconFile = "dish_18_seafood_platter.png", IconAssetId = "" },
	{ Id = "dish_19_bamboo_fungus", Name = "Bamboo Fungus", ChefLv = 6, Rarity = "Epic", BaseValue = 1800, IconFile = "dish_19_bamboo_fungus.png", IconAssetId = "" },

	-- Chef Lv 7 (Legendary, $3,000 - $4,500) — 3 Dishes
	{ Id = "dish_20_wagyu_rose", Name = "A5 Wagyu Beef Rose", ChefLv = 7, Rarity = "Legendary", BaseValue = 3000, IconFile = "dish_20_wagyu_rose.png", IconAssetId = "" },
	{ Id = "dish_21_fresh_scallops", Name = "Fresh Scallops", ChefLv = 7, Rarity = "Legendary", BaseValue = 3750, IconFile = "dish_21_fresh_scallops.png", IconAssetId = "" },
	{ Id = "dish_22_tiger_prawns", Name = "Black Tiger Prawns", ChefLv = 7, Rarity = "Legendary", BaseValue = 4500, IconFile = "dish_22_tiger_prawns.png", IconAssetId = "" },

	-- Chef Lv 8 (Legendary, $7,500 - $11,000) — 3 Dishes
	{ Id = "dish_23_fresh_abalone", Name = "Fresh Abalone", ChefLv = 8, Rarity = "Legendary", BaseValue = 7500, IconFile = "dish_23_fresh_abalone.png", IconAssetId = "" },
	{ Id = "dish_24_matsutake", Name = "Matsutake Mushrooms", ChefLv = 8, Rarity = "Legendary", BaseValue = 9250, IconFile = "dish_24_matsutake.png", IconAssetId = "" },
	{ Id = "dish_25_king_crab_legs", Name = "King Crab Legs", ChefLv = 8, Rarity = "Legendary", BaseValue = 11000, IconFile = "dish_25_king_crab_legs.png", IconAssetId = "" },

	-- Chef Lv 9 (Mythic, $18,000 - $26,000) — 3 Dishes (Spec Delta: +Royal Geoduck Sashimi)
	{ Id = "dish_26_spiny_lobster", Name = "Whole Spiny Lobster", ChefLv = 9, Rarity = "Mythic", BaseValue = 18000, IconFile = "dish_26_spiny_lobster.png", IconAssetId = "" },
	{ Id = "dish_27_golden_fish_maw", Name = "Golden Fish Maw", ChefLv = 9, Rarity = "Mythic", BaseValue = 22000, IconFile = "dish_27_golden_fish_maw.png", IconAssetId = "" },
	{ Id = "dish_30_royal_geoduck", Name = "Royal Geoduck Sashimi", ChefLv = 9, Rarity = "Mythic", BaseValue = 26000, IconFile = "dish_30_royal_geoduck.png", IconAssetId = "" },

	-- Chef Lv 10 (Mythic, $50,000 - $85,000) — 3 Dishes (Spec Delta: +Golden Phoenix Truffle Platter)
	{ Id = "dish_28_dragon_tower", Name = "Imperial Tiered Dragon Tower", ChefLv = 10, Rarity = "Mythic", BaseValue = 50000, IconFile = "dish_28_dragon_tower.png", IconAssetId = "" },
	{ Id = "dish_29_cosmic_wagyu", Name = "Cosmic Wagyu Platter", ChefLv = 10, Rarity = "Mythic", BaseValue = 68000, IconFile = "dish_29_cosmic_wagyu.png", IconAssetId = "" },
	{ Id = "dish_31_phoenix_truffle", Name = "Golden Phoenix Truffle Platter", ChefLv = 10, Rarity = "Mythic", BaseValue = 85000, IconFile = "dish_31_phoenix_truffle.png", IconAssetId = "" },
}

FoodConfig.ById = {} :: { [string]: DishSpec }
for _, dish in ipairs(FoodConfig.Dishes) do
	FoodConfig.ById[dish.Id] = dish :: DishSpec
end

function FoodConfig.GetUnlockedDishes(highestChefLv: number): { DishSpec }
	local list = {}
	for _, dish in ipairs(FoodConfig.Dishes) do
		if dish.ChefLv <= highestChefLv then
			table.insert(list, dish :: DishSpec)
		end
	end
	return list
end

local RARITY_RANK = {
	Common = 1,
	Rare = 2,
	Epic = 3,
	Legendary = 4,
	Mythic = 5,
}

-- Customer-Weighted Dish Roll:
-- Low-level guests roll almost evenly; high-level VIP/Banquet/Tycoon guests strongly favor Epic/Legendary/Mythic.
function FoodConfig.RollDishForCustomer(highestChefLv: number, customerLv: number, rngVal: number?): DishSpec
	local pool = FoodConfig.GetUnlockedDishes(math.max(1, highestChefLv))
	local biasPower = if customerLv >= 31 then 2.6 elseif customerLv >= 16 then 1.8 elseif customerLv >= 6 then 0.8 else 0.0

	local totalWeight = 0
	local weights = table.create(#pool)
	for i, dish in ipairs(pool) do
		local rank = RARITY_RANK[dish.Rarity] or 1
		local w = if biasPower == 0 then 1.0 else (rank ^ biasPower)
		weights[i] = w
		totalWeight += w
	end

	local roll = (rngVal or math.random()) * totalWeight
	local acc = 0
	for i, dish in ipairs(pool) do
		acc += weights[i]
		if roll <= acc then
			return dish
		end
	end
	return pool[#pool]
end

return FoodConfig
