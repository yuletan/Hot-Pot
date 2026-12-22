--!strict
-- Client-Side Zero-Humanoid NPC Spline Animator (TRAP 2 Compliant!)
-- * Animates ambient night-market street pedestrians, peeling diners, Gold Lantern Express Elevator
--   0.5s shimmer teleports, and 1-Leader + synced follower offsets for 8-12 seat Lazy Susan Banquets.
-- * Zero Roblox Humanoids or PathfindingService calls on either server or client!

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

type StreetWalker = {
	Part: BasePart,
	LaneX: number,
	DirZ: number,
	PosZ: number,
	Speed: number,
	BobPhase: number,
}

type ShimmerAgent = {
	Part: BasePart,
	FromPos: Vector3,
	ToPos: Vector3,
	Elapsed: number,
	Duration: number,
	Followers: { { Part: BasePart, Offset: Vector3 } },
}

local NPCAnimatorController = {}

local npcFolder: Folder
local streetWalkers: { StreetWalker } = {}
local activeTrips: { ShimmerAgent } = {}
local lowFXMode = false

local PLOT_POS = {
	[1] = Vector3.new(-41, 0, -64),
	[2] = Vector3.new(-41, 0, 0),
	[3] = Vector3.new(-41, 0, 64),
	[4] = Vector3.new(41, 0, -64),
	[5] = Vector3.new(41, 0, 0),
	[6] = Vector3.new(41, 0, 64),
}

local function makeDinerCapsule(color: Color3): Part
	local p = Instance.new("Part")
	p.Size = Vector3.new(1.5, 4.2, 1.5)
	p.Anchored = true
	p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic
	p.Color = color
	p.Parent = npcFolder
	return p
end

function NPCAnimatorController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
end

function NPCAnimatorController.Init()
	npcFolder = Instance.new("Folder")
	npcFolder.Name = "ClientAnimatedNPCs"
	npcFolder.Parent = Workspace

	-- Spawn lightweight ambient night-market avenue pedestrians (14 total across central promenade)
	local palette = {
		Color3.fromHex("8B1E14"),
		Color3.fromHex("F5B841"),
		Color3.fromHex("FFF8EE"),
		Color3.fromHex("2E8B57"),
		Color3.fromHex("3FD8F5"),
	}
	for i = 1, 14 do
		local dir = if i % 2 == 0 then 1 else -1
		local laneX = dir * (2.5 + (i % 4) * 2.4)
		table.insert(streetWalkers, {
			Part = makeDinerCapsule(palette[(i % #palette) + 1]),
			LaneX = laneX,
			DirZ = dir,
			PosZ = -95 + (i * 13.5),
			Speed = 7.5 + (i % 3) * 1.4,
			BobPhase = i * 0.7,
		})
	end

	-- React to lightweight server DiningVisualEvents (Seating + Express Elevator Checkout)
	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(function(ev: any)
		if type(ev) ~= "table" or not PLOT_POS[ev.PlotIndex] then
			return
		end
		if lowFXMode and #activeTrips >= 8 then
			return
		end

		local plotBase = PLOT_POS[ev.PlotIndex]
		local floorY = if ev.Floor == 3 or ev.FromFloor == 3 then 29.5 elseif ev.Floor == 2 or ev.FromFloor == 2 then 16.0 else 2.2

		if ev.Action == "SeatParty" then
			local leader = makeDinerCapsule(if ev.CustomerLv >= 16 then Color3.fromHex("F5B841") else Color3.fromHex("8B1E14"))
			local followers = {}
			-- TRAP 2: 1 Leader + synced follower offsets for 8-12 seat Lazy Susan Banquet groups!
			if ev.IsBanquetGroup then
				local followerCount = if lowFXMode then 2 else 4
				for f = 1, followerCount do
					local offset = Vector3.new((f % 2 == 0 and 1.8 or -1.8), 0, -f * 1.4)
					table.insert(followers, {
						Part = makeDinerCapsule(Color3.fromHex("FFF8EE")),
						Offset = offset,
					})
				end
			end
			table.insert(activeTrips, {
				Part = leader,
				FromPos = Vector3.new(0, 2.2, plotBase.Z),
				ToPos = plotBase + Vector3.new(0, floorY, 0),
				Elapsed = 0,
				Duration = if ev.Floor > 1 then 1.4 else 1.8,
				Followers = followers,
			})
		elseif ev.Action == "CheckoutViaCashier" then
			-- Upper-floor guests perform 0.5s Gold Lantern Express Elevator shimmer straight to Level 1 Cashier!
			local leader = makeDinerCapsule(Color3.fromHex("4EE44E"))
			table.insert(activeTrips, {
				Part = leader,
				FromPos = plotBase + Vector3.new(-14, floorY, -17),
				ToPos = plotBase + Vector3.new(-9, 2.2, -11),
				Elapsed = 0,
				Duration = if ev.UsedExpressElevator then 0.5 else 1.2,
				Followers = {},
			})
		end
	end)

	-- Single unified RenderStepped loop interpolating all walkers & active dining trips
	RunService.RenderStepped:Connect(function(dt: number)
		for _, w in ipairs(streetWalkers) do
			w.PosZ += w.DirZ * w.Speed * dt
			if w.PosZ > 98 then
				w.PosZ = -98
			elseif w.PosZ < -98 then
				w.PosZ = 98
			end
			w.BobPhase += dt * 7.5
			local bobY = 2.2 + math.abs(math.sin(w.BobPhase)) * 0.25
			w.Part.CFrame = CFrame.new(w.LaneX, bobY, w.PosZ)
		end

		for i = #activeTrips, 1, -1 do
			local trip = activeTrips[i]
			trip.Elapsed += dt
			local alpha = math.clamp(trip.Elapsed / trip.Duration, 0, 1)
			local pos = trip.FromPos:Lerp(trip.ToPos, alpha)
			trip.Part.CFrame = CFrame.new(pos)
			for _, fl in ipairs(trip.Followers) do
				fl.Part.CFrame = CFrame.new(pos + fl.Offset)
			end
			if alpha >= 1 then
				trip.Part:Destroy()
				for _, fl in ipairs(trip.Followers) do
					fl.Part:Destroy()
				end
				table.remove(activeTrips, i)
			end
		end
	end)
end

return NPCAnimatorController
