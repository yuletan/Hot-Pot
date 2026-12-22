--!strict
-- 4 Budget Gamepasses ONLY (NO Instant Auto-Merge pass; 5-to-1 auto-merge is free for everyone!)

local GamepassConfig = {}

export type GamepassSpec = {
	Key: string,
	Name: string,
	PriceRobux: number,
	Description: string,
	IconFile: string,
	RobloxPassId: number, -- Replace with published Gamepass IDs in Roblox Creator Hub
}

GamepassConfig.Passes = {
	{
		Key = "FastWalk",
		Name = "Fast Walk",
		PriceRobux = 39,
		Description = "+40% permanent walking speed across all 3 floors & night-market street.",
		IconFile = "pass_fast_walk.png",
		RobloxPassId = 0,
	},
	{
		Key = "AutoCollect",
		Name = "Auto-Collect",
		PriceRobux = 49,
		Description = "Automatically collects Cashier cash & rear dock supply parcels.",
		IconFile = "pass_auto_collect.png",
		RobloxPassId = 0,
	},
	{
		Key = "Cash2x",
		Name = "2x Cash",
		PriceRobux = 89,
		Description = "Permanent 2x cash multiplier on all table payouts & tips.",
		IconFile = "pass_2x_cash.png",
		RobloxPassId = 0,
	},
	{
		Key = "VIP",
		Name = "VIP",
		PriceRobux = 129,
		Description = "VIP chat tag, +25% Cash, Golden Panda plushie & +4h Offline Bank cap.",
		IconFile = "pass_vip.png",
		RobloxPassId = 0,
	},
}

GamepassConfig.ByKey = {} :: { [string]: GamepassSpec }
for _, pass in ipairs(GamepassConfig.Passes) do
	GamepassConfig.ByKey[pass.Key] = pass :: GamepassSpec
end

GamepassConfig.FAST_WALK_SPEED = 22.4 -- 16 * 1.40
GamepassConfig.BASE_WALK_SPEED = 16.0
GamepassConfig.VIP_CASH_MULT = 1.25
GamepassConfig.CASH_2X_MULT = 2.0

return GamepassConfig
