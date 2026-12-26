--!strict
-- Server-Authoritative Budget Monetization Service (4 Budget Gamepasses ONLY)
-- Fast Walk (39 R$), Auto-Collect (49 R$), 2x Cash (89 R$), VIP (129 R$).
-- NO Instant Auto-Merge pass — 5-to-1 automatic merging is free for every player!

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local GamepassConfig = require(Shared.Config.GamepassConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)

local MonetizationService = {}

function MonetizationService.ApplyCharacterPerks(player: Player)
	local profile = DataService.GetProfile(player.UserId)
	if not profile then
		return
	end
	local char = player.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if hum then
		local baseWalk = if profile.GamepassesOwned["FastWalk"]
			then GamepassConfig.FAST_WALK_SPEED
			else GamepassConfig.BASE_WALK_SPEED
		local buffs = profile.ActiveTempBuffs
		local boostMult = if type(buffs) == "table" and type(buffs.SpeedBoostUntil) == "number" and buffs.SpeedBoostUntil > os.time()
			then (buffs.SpeedBoostMult or 1.35)
			else 1.0
		hum.WalkSpeed = math.floor(baseWalk * boostMult + 0.5)
	end
	player:SetAttribute("IsVIP", profile.GamepassesOwned["VIP"] == true)
end

function MonetizationService.SyncOwnershipOnJoin(player: Player)
	local profile = DataService.GetProfile(player.UserId)
	if not profile then
		return
	end

	for _, pass in ipairs(GamepassConfig.Passes) do
		if pass.RobloxPassId > 0 then
			local ok, owns = pcall(function()
				return MarketplaceService:UserOwnsGamePassAsync(player.UserId, pass.RobloxPassId)
			end)
			if ok and owns then
				profile.GamepassesOwned[pass.Key] = true
			end
		end
	end

	MonetizationService.ApplyCharacterPerks(player)
	DataService.SyncProfile(player)
end

function MonetizationService.Init()
	-- Client requests Gamepass purchase prompt (validated strictly against the 4 GamepassConfig keys)
	Remotes.GetEvent(Remotes.Events.RequestPurchaseGamepass).OnServerEvent:Connect(function(player: Player, passKey: any)
		if type(passKey) ~= "string" then
			return
		end
		local spec = GamepassConfig.ByKey[passKey]
		if not spec then
			return
		end
		local profile = DataService.GetProfile(player.UserId)
		if profile and type(ExperimentService.LogMonetizationStep) == "function" then
			ExperimentService.LogMonetizationStep(player, profile, 2, "Pass_Prompted")
		end
		if spec.RobloxPassId > 0 then
			pcall(function()
				MarketplaceService:PromptGamePassPurchase(player, spec.RobloxPassId)
			end)
		end
	end)

	-- Grant perks immediately upon server-verified Roblox ownership (do not blindly trust wasPurchased!)
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player: Player, gamePassId: number, wasPurchased: boolean)
		if not wasPurchased or gamePassId <= 0 then
			return
		end
		local profile = DataService.GetProfile(player.UserId)
		if not profile then
			return
		end
		for _, pass in ipairs(GamepassConfig.Passes) do
			if pass.RobloxPassId == gamePassId then
				local ok, owns = pcall(function()
					return MarketplaceService:UserOwnsGamePassAsync(player.UserId, gamePassId)
				end)
				if not (ok and owns) then
					return
				end
				profile.GamepassesOwned[pass.Key] = true
				local ownedCount = 0
				for _, owned in pairs(profile.GamepassesOwned) do
					if owned then
						ownedCount += 1
					end
				end
				TelemetryAggregator.RecordGamepassPurchase(player.UserId, pass.PriceRobux)
				ExperimentService.LogCustomMetric(player, profile, "GamepassPurchased_" .. pass.Key, pass.PriceRobux)
				if type(ExperimentService.LogMonetizationStep) == "function" then
					ExperimentService.LogMonetizationStep(player, profile, 3, "FirstPass_Purchased")
					if ownedCount >= 2 then
						ExperimentService.LogMonetizationStep(player, profile, 4, "RepeatPass_Purchased")
					end
				end
				MonetizationService.ApplyCharacterPerks(player)
				DataService.SyncProfile(player)
				break
			end
		end
	end)

	Players.PlayerAdded:Connect(function(player: Player)
		player.CharacterAdded:Connect(function()
			task.defer(function()
				MonetizationService.ApplyCharacterPerks(player)
			end)
		end)
	end)
end

return MonetizationService
