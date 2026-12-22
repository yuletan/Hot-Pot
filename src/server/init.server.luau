--!strict
-- Imperial Hot Pot Tycoon (v1.0) — Server Entry Point & Deterministic Heartbeat Loop

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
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

-- 2. Initialize all Server-Authoritative Services
DataService.Init()
PlotService.Init()
TycoonPadService.Init()
SupplyChainService.Init()
DiningService.Init()
PerkActivityService.Init()
MonetizationService.Init()
CustomerModeService.Init()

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
	}
end

local function onPlayerAdded(player: Player)
	local profile = DataService.LoadPlayer(player)
	ExperimentService.InitPlayer(player, profile)
	TelemetryAggregator.StartSession(player.UserId, profile)

	local plot = PlotService.AssignPlot(player)
	if plot then
		TycoonPadService.RestorePlotVisuals(player)
		player.CharacterAdded:Connect(function(char: Model)
			task.defer(function()
				if char.PrimaryPart then
					char:PivotTo(plot.Origin * CFrame.new(-24, 3.5, 0))
				end
			end)
		end)
	end

	MonetizationService.SyncOwnershipOnJoin(player)
	DataService.SyncProfile(player)
end

local function onPlayerRemoving(player: Player)
	local userId = player.UserId
	TelemetryAggregator.EndSession(userId)
	CustomerModeService.CleanupPlayer(userId)
	PerkActivityService.CleanupPlayer(userId)
	DiningService.CleanupPlayer(userId)
	SupplyChainService.CleanupPlayer(userId)
	TycoonPadService.CleanupPlayer(userId)
	PlotService.ReleasePlot(userId)
	DataService.ReleasePlayer(player)
end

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
	end
end)

print("[ImperialHotPotTycoon] Server v1.0 booted successfully (6-plot lightweight sim, 6 A/B experiments active).")
