--!strict
-- Imperial Hot Pot Tycoon (v1.0) — Server Entry Point & Deterministic Heartbeat Loop

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local Remotes = require(Shared.Net.Remotes)

-- 1. Ensure RemoteEvents & RemoteFunctions exist before any client connects
Remotes.EnsureServerFolder()

local Services = script:WaitForChild("Services")
local DataService = require(Services.DataService)
local ExperimentService = require(Services.ExperimentService)
local TelemetryAggregator = require(Services.TelemetryAggregator)
local PlotService = require(Services.PlotService)
local TycoonPadService = require(Services.TycoonPadService)
local SupplyChainService = require(Services.SupplyChainService)
local DiningService = require(Services.DiningService)
local PerkActivityService = require(Services.PerkActivityService)
local MonetizationService = require(Services.MonetizationService)
local CustomerModeService = require(Services.CustomerModeService)
local PlaytimeRewardService = require(Services.PlaytimeRewardService)
local AdminAnalyticsService = require(Services.AdminAnalyticsService)

-- 2. Initialize all Server-Authoritative Services
DataService.Init()
PlotService.Init()
TycoonPadService.Init()
SupplyChainService.Init()
DiningService.Init()
PerkActivityService.Init()
MonetizationService.Init()
CustomerModeService.Init()
PlaytimeRewardService.Init()
AdminAnalyticsService.Init()

-- High #5 Fix: Periodic AI-ready telemetry webhook flush every 300s (no-ops cleanly if webhook URL unset)
task.spawn(function()
	while true do
		task.wait(300)
		for _, exp in ipairs(ExperimentConfig.Definitions) do
			TelemetryAggregator.FlushWebhookAsync(exp.Id)
		end
	end
end)

-- Initial Snapshot RPC for late-joining / initializing clients
Remotes.GetFunction(Remotes.Functions.GetInitialSnapshot).OnServerInvoke = function(player: Player)
	local profile = DataService.GetProfile(player.UserId)
	local plot = PlotService.GetPlotForUser(player.UserId)
	local seated, cap = DiningService.GetGuestCounts(player.UserId)
	return {
		Profile = profile,
		PlotIndex = if plot then plot.PlotIndex else nil,
		PendingOffline = DataService.GetPendingOffline(player.UserId),
		GuestsSeated = seated,
		GuestsCap = cap,
		IsAdmin = AdminAnalyticsService.IsAdmin(player),
	}
end

local function onPlayerAdded(player: Player)
	local profile = DataService.LoadPlayer(player)
	if not player.Parent then
		-- Player was kicked (e.g. active session lock on another server)
		return
	end
	ExperimentService.InitPlayer(player, profile)
	TelemetryAggregator.StartSession(player.UserId, profile)

	local plot = PlotService.AssignPlot(player)
	if plot then
		ExperimentService.LogOnboardingStep(player, profile, 2, "PlotAssigned")
		if type(TelemetryAggregator.RecordTutorialStep) == "function" then
			TelemetryAggregator.RecordTutorialStep(player.UserId, 2)
		end
		TycoonPadService.RestorePlotVisuals(player)
		local function placeAtPlot(char: Model)
			task.defer(function()
				if char.PrimaryPart then
					char:PivotTo(plot.Origin * CFrame.new(-38, 3.5, 0))
				end
			end)
		end
		if player.Character then
			placeAtPlot(player.Character)
		end
		player.CharacterAdded:Connect(placeAtPlot)
	end

	MonetizationService.SyncOwnershipOnJoin(player)
	DataService.SyncProfile(player)
end

local function onPlayerRemoving(player: Player)
	local userId = player.UserId
	local prof = DataService.GetProfile(userId)
	if prof and type(ExperimentService.FlushPlayer) == "function" then
		ExperimentService.FlushPlayer(player, prof, true)
	end
	TelemetryAggregator.EndSession(userId)
	if type(ExperimentService.CleanupPlayer) == "function" then
		ExperimentService.CleanupPlayer(userId)
	end
	AdminAnalyticsService.CleanupPlayer(userId)
	PlaytimeRewardService.CleanupPlayer(userId)
	CustomerModeService.CleanupPlayer(userId)
	PerkActivityService.CleanupPlayer(userId)
	DiningService.CleanupPlayer(userId)
	SupplyChainService.CleanupPlayer(userId)
	TycoonPadService.CleanupPlayer(userId)
	PlotService.ReleasePlot(userId)
	DataService.ReleasePlayer(player)
end

-- M8 Fix: Flush active sessions & webhooks cleanly on server shutdown
game:BindToClose(function()
	for _, p in ipairs(Players:GetPlayers()) do
		local prof = DataService.GetProfile(p.UserId)
		if prof and type(ExperimentService.FlushPlayer) == "function" then
			ExperimentService.FlushPlayer(p, prof, true)
		end
		TelemetryAggregator.EndSession(p.UserId)
	end
	for _, exp in ipairs(ExperimentConfig.Definitions) do
		TelemetryAggregator.FlushWebhookAsync(exp.Id)
	end
end)

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)
for _, p in ipairs(Players:GetPlayers()) do
	task.spawn(onPlayerAdded, p)
end

-- 3. Lightweight Fixed-Tick Server Simulation Loop (4 Hz — zero server Humanoid lag!)
local SIM_STEP = 0.25
local accum = 0
RunService.Heartbeat:Connect(function(dt: number)
	accum += dt
	if accum < SIM_STEP then
		return
	end
	local stepDt = accum
	accum = 0
	for _, player in ipairs(Players:GetPlayers()) do
		SupplyChainService.TickPlayer(player, stepDt)
		DiningService.TickPlayer(player, stepDt)
		PerkActivityService.TickPlayer(player, stepDt)
		PlaytimeRewardService.TickPlayer(player, stepDt)
		if type(ExperimentService.FlushPlayer) == "function" then
			ExperimentService.FlushPlayer(player, DataService.GetProfile(player.UserId), false)
		end
	end
end)

print("[ImperialHotPotTycoon] Server v2.2 booted successfully (72x60 6-plot lightweight sim, 7 A/B experiments, Playtime Rewards & Admin Analytics active).")
