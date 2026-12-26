--!strict
-- Centralized RemoteEvent & RemoteFunction Contracts for Imperial Hot Pot Tycoon (v1.0)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = {}

Remotes.FOLDER_NAME = "HotPotRemotes"

-- Client -> Server (100% server-authoritative validation & debounce on every handler)
Remotes.Events = {
	-- Tycoon Core
	RequestCollectCash = "RequestCollectCash",
	RequestStepPad = "RequestStepPad",
	RequestManualSupplyPickup = "RequestManualSupplyPickup",
	RequestGoldenParcelPickup = "RequestGoldenParcelPickup",
	RequestClaimOfflineBank = "RequestClaimOfflineBank",

	-- Optional Perks, Activities & Playtime Rewards
	RequestTriggerTablePerk = "RequestTriggerTablePerk",
	RequestStartBianLian = "RequestStartBianLian",
	RequestCompleteNoodleQTE = "RequestCompleteNoodleQTE",
	RequestMixSauceBar = "RequestMixSauceBar",
	RequestClaimPlaytimeReward = "RequestClaimPlaytimeReward",

	-- Optional Player Cooking & Table Assists (Pack 1)
	RequestCookDish = "RequestCookDish", -- (accuracy: number 0..1)
	RequestPourSoupBase = "RequestPourSoupBase", -- (tableId: string)
	RequestClearTable = "RequestClearTable", -- (tableId: string)

	-- Tutorial & Settings
	RequestTutorialStep = "RequestTutorialStep",
	RequestUpdateSettings = "RequestUpdateSettings",
	RequestTeleportHome = "RequestTeleportHome",
	RequestUseElevator = "RequestUseElevator",

	-- Monetization
	RequestPurchaseGamepass = "RequestPurchaseGamepass",

	-- Decoupled Playable Customer Mode (Read-Only against host plot tables)
	RequestEnterCustomerMode = "RequestEnterCustomerMode",
	RequestExitCustomerMode = "RequestExitCustomerMode",
	RequestCustomerDipResult = "RequestCustomerDipResult",
	RequestCustomerCoolDown = "RequestCustomerCoolDown",
	RequestSubmitPeerReview = "RequestSubmitPeerReview",

	-- Server -> Client State Sync & Visual Effects
	ProfileSync = "ProfileSync",
	PlotAssigned = "PlotAssigned",
	GuestCountsSync = "GuestCountsSync",
	AutoMergeToast = "AutoMergeToast",
	OfflineBankReady = "OfflineBankReady",
	SoftShopNudge = "SoftShopNudge",
	FleetSnapshot = "FleetSnapshot",
	DiningVisualEvent = "DiningVisualEvent",
	TablePerkSpawned = "TablePerkSpawned",
	FloatingCashPopup = "FloatingCashPopup",
	BianLianState = "BianLianState",
	CustomerModeState = "CustomerModeState",
	SpiceLeaderboardSync = "SpiceLeaderboardSync",
	TableActivityVFX = "TableActivityVFX", -- FireAllClients spectacle payload (Pack 1 -> Pack 2)
}

Remotes.Functions = {
	GetInitialSnapshot = "GetInitialSnapshot",
	AdminGetOverview = "AdminGetOverview",
	AdminGetFunnelStats = "AdminGetFunnelStats",
	AdminInspectUser = "AdminInspectUser",
}

function Remotes.EnsureServerFolder(): Folder
	local existing = ReplicatedStorage:FindFirstChild(Remotes.FOLDER_NAME)
	local folder: Folder
	if existing and existing:IsA("Folder") then
		folder = existing
	else
		folder = Instance.new("Folder")
		folder.Name = Remotes.FOLDER_NAME
		folder.Parent = ReplicatedStorage
	end

	for _, eventName in pairs(Remotes.Events) do
		if not folder:FindFirstChild(eventName) then
			local ev = Instance.new("RemoteEvent")
			ev.Name = eventName
			ev.Parent = folder
		end
	end

	for _, fnName in pairs(Remotes.Functions) do
		if not folder:FindFirstChild(fnName) then
			local fn = Instance.new("RemoteFunction")
			fn.Name = fnName
			fn.Parent = folder
		end
	end

	return folder
end

function Remotes.GetEvent(name: string): RemoteEvent
	local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15) :: Folder
	return folder:WaitForChild(name, 15) :: RemoteEvent
end

function Remotes.GetFunction(name: string): RemoteFunction
	local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15) :: Folder
	return folder:WaitForChild(name, 15) :: RemoteFunction
end

return Remotes
