--!strict
-- 10-Tier Staff Ladder across 4 Roles (5-to-1 Automatic Merge + 4 Visual Anchor Rigs + Accessories)

local StaffConfig = {}

StaffConfig.MERGE_RATIO = 5
StaffConfig.MAX_TIER = 10
StaffConfig.ROLES = { "Server", "Cook", "Manager", "Performer" }

-- 4 Visual Anchor Rigs at Lv 1, 4, 7, 10 (GDD §3B)
StaffConfig.AnchorRigByTier = {
	[1] = "StaffAnchor_Lv01_Rookie",
	[2] = "StaffAnchor_Lv01_Rookie",
	[3] = "StaffAnchor_Lv01_Rookie",
	[4] = "StaffAnchor_Lv04_ChefExpert",
	[5] = "StaffAnchor_Lv04_ChefExpert",
	[6] = "StaffAnchor_Lv04_ChefExpert",
	[7] = "StaffAnchor_Lv07_MasterBianLian",
	[8] = "StaffAnchor_Lv07_MasterBianLian",
	[9] = "StaffAnchor_Lv07_MasterBianLian",
	[10] = "StaffAnchor_Lv10_ImperialEmperor",
}

-- Lightweight intermediate-rank accessory swaps (Lv 2-3, 5-6, 8-9)
StaffConfig.AccessoryByRoleAndTier = {
	Server = { [2] = "Acc_SilverServingTray", [3] = "Acc_SilverServingTray", [5] = "Acc_SilverServingTray", [6] = "Acc_DragonCrownRankBadge", [8] = "Acc_DragonCrownRankBadge", [9] = "Acc_DragonCrownRankBadge" },
	Cook = { [2] = "Acc_GoldenWokLadle", [3] = "Acc_GoldenWokLadle", [5] = "Acc_GoldenWokLadle", [6] = "Acc_GoldenWokLadle", [8] = "Acc_DragonCrownRankBadge", [9] = "Acc_DragonCrownRankBadge" },
	Manager = { [2] = "Acc_VIPClipboard", [3] = "Acc_VIPClipboard", [5] = "Acc_VIPClipboard", [6] = "Acc_DragonCrownRankBadge", [8] = "Acc_DragonCrownRankBadge", [9] = "Acc_DragonCrownRankBadge" },
	Performer = { [2] = "Acc_FireFan", [3] = "Acc_FireFan", [5] = "Acc_BianLianMask", [6] = "Acc_BianLianMask", [8] = "Acc_FireFan", [9] = "Acc_DragonCrownRankBadge" },
}

-- Exact GDD §3B Staff Names (Page 10)
StaffConfig.Names = {
	Server = {
		[1] = "Rookie Runner", [2] = "Table Busser", [3] = "Tray Carrier", [4] = "Expert Server",
		[5] = "Booth Captain", [6] = "VIP Attendant", [7] = "Master Server", [8] = "Banquet Steward",
		[9] = "Royal Sommelier", [10] = "Imperial Elite Server",
	},
	Cook = {
		[1] = "Prep Apprentice", [2] = "Veggie Slicer", [3] = "Spice Mixer", [4] = "Broth Chef",
		[5] = "Meat Slicer", [6] = "Wok Tender", [7] = "Head Chef", [8] = "Dim Sum Artisan",
		[9] = "Imperial Saucier", [10] = "Grandmaster Chef",
	},
	Manager = {
		[1] = "Shift Host", [2] = "Queue Greeter", [3] = "Seating Captain", [4] = "Floor Manager",
		[5] = "Lounge Coordinator", [6] = "VIP Concierge", [7] = "General Manager", [8] = "Operations Director",
		[9] = "Franchise Executive", [10] = "Hot Pot Emperor",
	},
	Performer = {
		[1] = "Noodle Boy", [2] = "Dough Spinner", [3] = "Ribbon Twirler", [4] = "Acrobatic Noodle Dancer",
		[5] = "Gong Drummer", [6] = "Mask Apprentice", [7] = "Bian Lian Face-Changer", [8] = "Fire Fan Dancer",
		[9] = "Lion Dance Lead", [10] = "Imperial Dragon Troupe",
	},
}

-- Checkpoint Spawner Pad base costs: Zone 1A hires Lv 1, Zone 2 hires Lv 4, Zone 3 hires Lv 7
StaffConfig.CheckpointBaseCost = {
	[1] = 65,
	[4] = 42000,
	[7] = 55000000,
}

-- Manager (Lv 2+) passive AFK perk harvest rate (15% at Lv 2 scaling cleanly up to 60% at Lv 10)
function StaffConfig.GetManagerPassiveHarvestRate(highestManagerTier: number): number
	if highestManagerTier < 2 then
		return 0.0
	end
	local t = math.clamp((highestManagerTier - 2) / 8, 0, 1)
	return 0.15 + t * 0.45 -- 0.15..0.60
end

-- Server service speed multiplier (faster meal cycle without stalling baseline 100% AFK speed)
function StaffConfig.GetServerSpeedMultiplier(highestServerTier: number): number
	return 1.0 + math.max(0, highestServerTier - 1) * 0.08
end

-- Performer hype tip bonus (+5% per tier)
function StaffConfig.GetPerformerTipBonus(highestPerformerTier: number): number
	return 1.0 + math.max(0, highestPerformerTier - 1) * 0.05
end

function StaffConfig.GetHighestRoleTier(roleMap: { [number]: number }?): number
	if not roleMap then
		return 1
	end
	local highest = 1
	for tier = StaffConfig.MAX_TIER, 1, -1 do
		if (roleMap[tier] or 0) > 0 then
			highest = tier
			break
		end
	end
	return highest
end

function StaffConfig.GetRoleName(role: string, tier: number): string
	local tbl = StaffConfig.Names[role]
	if tbl and tbl[tier] then
		return tbl[tier]
	end
	return string.format("%s Lv %d", role, tier)
end

function StaffConfig.GetCheckpointHireCost(tier: number, purchaseCount: number, exp03Discount: boolean): number
	local base = StaffConfig.CheckpointBaseCost[tier] or 65
	-- v2.2 Costly 5->1 merge curve capped at 30 steps so earning more $$ from food/rooms drives progression (TRAP 1)
	local rate = if tier >= 7 then 1.22 else 1.20
	local steps = math.clamp(purchaseCount, 0, 30)
	local cost = base * (rate ^ steps)
	if tier == 1 and exp03Discount then
		cost *= 0.80
	end
	return math.max(15, math.floor(cost + 0.5))
end

return StaffConfig
