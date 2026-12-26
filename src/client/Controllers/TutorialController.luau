--!strict
-- Guided ~1-Minute Onboarding Tutorial Controller with 3D World Guide Arrows & Glowing Beam Trail
-- Preserves EXP-02 A/B test (Variant A: 6 crisp steps vs Variant B: 3 fast steps).
-- Strictly NEVER teaches mandatory hot pot chores (Zero-Stall AFK spec): Cook Special auto-advances after 12s if skipped.
-- Audit Fixes Applied: B1 (Variant B Hall before Walker), M1 (optional Cook timeout + Cashier hint when short on cash),
--   M5 (mobile clearance), plus Lows (no Skip flicker, no 0,0,0 beacon before PlotAssigned, GetHighestTier >= 2, AutoCollect check).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PadConfig = require(Shared.Config.PadConfig)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local localPlayer = Players.LocalPlayer
local C = UITheme.Colors

local TutorialController = {}

local banner: Frame
local bannerScale: UIScale
local headerLabel: TextLabel
local stepLabel: TextLabel
local progressFill: Frame
local restPosition = UDim2.new(0.5, 0, 1, -18)

local myPlotIndex: number? = nil
local lowFXMode = false
local latestProfile: any = nil
local lastSentStep: number = 0
local sentTerminalAction = false
local didCookSpecial = false
local cookStepSkippedByTimer = false
local cookTimerStarted = false
local didCollectCash = false
local prevPendingCash = 0

-- Active 3D guide target state
type GuideTarget = {
	StepIndex: number,
	TotalSteps: number,
	ShortLabel: string,
	PromptText: string,
	TargetKind: "Pad" | "Cashier" | "Kitchen",
	PadId: string?,
}

local activeGuide: GuideTarget? = nil
local guideFolder: Folder? = nil
local beaconAnchor: Part? = nil
local beaconTip: Part? = nil
local beaconShaft: Part? = nil
local beaconRing: Part? = nil
local beaconBillboard: BillboardGui? = nil
local beaconDistanceLabel: TextLabel? = nil
local guideBeam: Beam? = nil
local playerAttach: Attachment? = nil
local targetAttach: Attachment? = nil
local arrowConn: RBXScriptConnection? = nil

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

local function sendStep(action: any)
	Remotes.GetEvent(Remotes.Events.RequestTutorialStep):FireServer(action)
end

local function plotOrigin(plotIndex: number?): CFrame?
	if not plotIndex then
		return nil
	end
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return nil
	end
	local yaw = if info.Side == 1 then 0 else math.pi
	return CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)
end

local function resolveTargetWorldPos(target: GuideTarget): Vector3?
	local plotIdx = myPlotIndex
	if not plotIdx then
		return nil
	end
	local plotsFolder = Workspace:FindFirstChild("TycoonPlots")
	local plotFolder = if plotsFolder then plotsFolder:FindFirstChild("Plot_" .. tostring(plotIdx)) else nil

	if target.TargetKind == "Cashier" then
		if plotFolder then
			local cashPad = plotFolder:FindFirstChild("CollectCashPad")
			if cashPad and cashPad:IsA("BasePart") then
				return cashPad.Position
			end
		end
		local origin = plotOrigin(plotIdx)
		return if origin then (origin * CFrame.new(-21.5, 0.5, -18.5)).Position else nil
	elseif target.TargetKind == "Kitchen" then
		local origin = plotOrigin(plotIdx)
		return if origin then (origin * CFrame.new(27.5, 0.5, 8.5)).Position else nil
	elseif target.TargetKind == "Pad" and target.PadId then
		if plotFolder then
			local greenFolder = plotFolder:FindFirstChild("GreenPads")
			local padPart = if greenFolder then greenFolder:FindFirstChild(target.PadId) else nil
			if padPart and padPart:IsA("BasePart") then
				return padPart.Position
			end
		end
		local spec = PadConfig.ById[target.PadId]
		local origin = plotOrigin(plotIdx)
		if spec and origin then
			return (origin * CFrame.new(spec.LocalOffset[1], spec.LocalOffset[2], spec.LocalOffset[3])).Position
		end
	end
	return nil
end

local function getLivePadCost(padId: string): number
	local plotIdx = myPlotIndex
	if plotIdx then
		local plotsFolder = Workspace:FindFirstChild("TycoonPlots")
		local plotFolder = if plotsFolder then plotsFolder:FindFirstChild("Plot_" .. tostring(plotIdx)) else nil
		local greenFolder = if plotFolder then plotFolder:FindFirstChild("GreenPads") else nil
		local padPart = if greenFolder then greenFolder:FindFirstChild(padId) else nil
		if padPart then
			local attr = padPart:GetAttribute("PadCost")
			if type(attr) == "number" then
				return attr
			end
		end
	end
	local spec = PadConfig.ById[padId]
	return if spec then spec.Cost else 0
end

local function setBeaconVisible(visible: boolean)
	if beaconShaft then
		beaconShaft.Transparency = if visible then 0 else 1
	end
	if beaconTip then
		beaconTip.Transparency = if visible then 0 else 1
	end
	if beaconRing then
		beaconRing.Transparency = if visible then 0.35 else 1
	end
	if beaconBillboard then
		beaconBillboard.Enabled = visible
	end
	if guideBeam and not visible then
		guideBeam.Enabled = false
	end
end

local function clearGuideVisuals()
	activeGuide = nil
	if arrowConn then
		arrowConn:Disconnect()
		arrowConn = nil
	end
	if playerAttach then
		playerAttach:Destroy()
		playerAttach = nil
	end
	if guideFolder then
		guideFolder:Destroy()
		guideFolder = nil
	end
	beaconAnchor = nil
	beaconTip = nil
	beaconShaft = nil
	beaconRing = nil
	beaconBillboard = nil
	beaconDistanceLabel = nil
	guideBeam = nil
	targetAttach = nil
end

local function ensureGuideVisuals()
	if guideFolder and guideFolder.Parent then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "TutorialGuideArrow3D"
	folder.Parent = Workspace
	guideFolder = folder

	local anchor = Instance.new("Part")
	anchor.Name = "TargetAnchor"
	anchor.Size = Vector3.new(0.4, 0.4, 0.4)
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.Parent = folder
	beaconAnchor = anchor

	local tAttach = Instance.new("Attachment")
	tAttach.Name = "GuideTargetAttach"
	tAttach.Position = Vector3.new(0, 1.2, 0)
	tAttach.Parent = anchor
	targetAttach = tAttach

	-- Start hidden (Transparency = 1) until PlotAssigned resolves a real target position (no 0,0,0 ghost!)
	local shaft = Instance.new("Part")
	shaft.Name = "ArrowShaft"
	shaft.Size = Vector3.new(0.9, 2.4, 0.9)
	shaft.Color = C.ImperialGold
	shaft.Material = Enum.Material.Neon
	shaft.Transparency = 1
	shaft.Anchored = true
	shaft.CanCollide = false
	shaft.CanQuery = false
	shaft.CanTouch = false
	shaft.CastShadow = false
	shaft.Parent = folder
	beaconShaft = shaft

	local tip = Instance.new("Part")
	tip.Name = "ArrowTip"
	tip.Shape = Enum.PartType.Block
	tip.Size = Vector3.new(1.85, 1.85, 0.9)
	tip.Color = C.Green
	tip.Material = Enum.Material.Neon
	tip.Transparency = 1
	tip.Anchored = true
	tip.CanCollide = false
	tip.CanQuery = false
	tip.CanTouch = false
	tip.CastShadow = false
	tip.Parent = folder
	beaconTip = tip

	local ring = Instance.new("Part")
	ring.Name = "GroundBeaconRing"
	ring.Shape = Enum.PartType.Cylinder
	ring.Size = Vector3.new(0.18, 5.2, 5.2)
	ring.Color = C.Green
	ring.Material = Enum.Material.Neon
	ring.Transparency = 1
	ring.Anchored = true
	ring.CanCollide = false
	ring.CanQuery = false
	ring.CanTouch = false
	ring.CastShadow = false
	ring.Parent = folder
	beaconRing = ring

	-- Crisp overhead BillboardGui with Montserrat ExtraBold distance indicator
	local bb = Instance.new("BillboardGui")
	bb.Name = "TutorialBeaconTag"
	bb.Size = UDim2.fromOffset(220, 44)
	bb.StudsOffset = Vector3.new(0, 9.5, 0)
	bb.AlwaysOnTop = true
	bb.Enabled = false
	bb.MaxDistance = 180
	bb.Adornee = anchor
	bb.Parent = anchor
	beaconBillboard = bb

	local pill = Instance.new("Frame")
	pill.Size = UDim2.fromScale(1, 1)
	pill.BackgroundColor3 = C.Charcoal
	pill.BackgroundTransparency = 0.12
	pill.BorderSizePixel = 0
	pill.Parent = bb
	UITheme.Corner(pill, 12)
	UITheme.Stroke(pill, 2.5, C.ImperialGold)

	local distLabel = UITheme.Text(pill, {
		Name = "DistLabel",
		Text = "▼ FOLLOW ARROW",
		Size = UDim2.new(1, -12, 1, -6),
		Position = UDim2.fromOffset(6, 3),
		Display = true,
		Color = C.ImperialGold,
		TextSize = 15,
		Scaled = true,
		Outline = 2,
	})
	beaconDistanceLabel = distLabel

	-- Glowing floor-level Beam trail from player to active step target
	local beam = Instance.new("Beam")
	beam.Name = "GuideTrailBeam"
	beam.Attachment1 = tAttach
	beam.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, C.ImperialGold),
		ColorSequenceKeypoint.new(0.5, C.Green),
		ColorSequenceKeypoint.new(1, C.ImperialGold),
	})
	beam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.25),
		NumberSequenceKeypoint.new(0.85, 0.15),
		NumberSequenceKeypoint.new(1, 0.45),
	})
	beam.Width0 = 0.75
	beam.Width1 = 1.25
	beam.Segments = 8
	beam.LightEmission = 1
	beam.FaceCamera = true
	beam.Enabled = false
	beam.Parent = folder
	guideBeam = beam

	arrowConn = RunService.RenderStepped:Connect(function()
		local target = activeGuide
		if not target or not beaconAnchor or not beaconShaft or not beaconTip or not beaconRing then
			return
		end
		local targetPos = resolveTargetWorldPos(target)
		if not targetPos then
			setBeaconVisible(false)
			return
		end
		setBeaconVisible(true)

		local t = os.clock()
		local bob = if lowFXMode then 0 else math.sin(t * 4.2) * 0.65
		local spin = if lowFXMode then 0 else t * 2.2
		local baseY = targetPos.Y

		beaconAnchor.CFrame = CFrame.new(targetPos.X, baseY + 0.5, targetPos.Z)
		beaconShaft.CFrame = CFrame.new(targetPos.X, baseY + 6.4 + bob, targetPos.Z) * CFrame.Angles(0, spin, 0)
		beaconTip.CFrame = CFrame.new(targetPos.X, baseY + 4.7 + bob, targetPos.Z) * CFrame.Angles(0, spin, math.rad(45))
		local ringPulse = if lowFXMode then 5.2 else 5.0 + math.sin(t * 3.5) * 0.65
		beaconRing.Size = Vector3.new(0.18, ringPulse, ringPulse)
		beaconRing.CFrame = CFrame.new(targetPos.X, baseY + 0.2, targetPos.Z) * CFrame.Angles(0, 0, math.rad(90))

		-- Attach beam origin to local player's HumanoidRootPart
		local char = localPlayer.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if root then
			if not playerAttach or playerAttach.Parent ~= root then
				if playerAttach then
					playerAttach:Destroy()
				end
				local pAttach = Instance.new("Attachment")
				pAttach.Name = "TutorialGuideOrigin"
				pAttach.Position = Vector3.new(0, -1.6, 0)
				pAttach.Parent = root
				playerAttach = pAttach
			end
			local dist = (root.Position - targetPos).Magnitude
			if guideBeam then
				guideBeam.Attachment0 = playerAttach
				guideBeam.Enabled = dist > 5.5
			end
			if beaconDistanceLabel then
				beaconDistanceLabel.Text = string.format("▼ %s • %dm", target.ShortLabel, math.max(1, math.floor(dist + 0.5)))
			end
		else
			if guideBeam then
				guideBeam.Enabled = false
			end
		end
	end)
end

local function showBanner(target: GuideTarget)
	local changed = stepLabel.Text ~= target.PromptText
	headerLabel.Text = string.format("QUICK GUIDE  •  STEP %d / %d  (%s)", target.StepIndex, target.TotalSteps, target.ShortLabel)
	stepLabel.Text = target.PromptText

	local frac = math.clamp(target.StepIndex / math.max(1, target.TotalSteps), 0.08, 1)
	if UITheme.IsLowFX() then
		progressFill.Size = UDim2.fromScale(frac, 1)
	else
		UITheme.Tween(progressFill, 0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, {
			Size = UDim2.fromScale(frac, 1),
		})
	end

	if not banner.Visible then
		banner.Visible = true
		banner.Position = restPosition + UDim2.fromOffset(0, 140)
		UITheme.Tween(banner, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = restPosition })
	elseif changed and not UITheme.IsLowFX() then
		bannerScale.Scale = 1.05
		UITheme.Tween(bannerScale, 0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
	end
end

-- Forward declaration for optional step timeout
local evaluateGuide: (profile: any) -> ()

evaluateGuide = function(profile: any)
	if not banner then
		return
	end
	-- Low fix: never re-open or flicker banner if player already clicked Skip/Complete while awaiting server sync
	if profile.TutorialCompleted or sentTerminalAction then
		banner.Visible = false
		clearGuideVisuals()
		return
	end

	local pending = profile.PendingCashAtCashier or 0
	if prevPendingCash > 0 and pending == 0 then
		didCollectCash = true
	end
	prevPendingCash = pending

	local unlocked = profile.UnlockedPads or {}
	local hasAutoCollect = profile.GamepassesOwned and profile.GamepassesOwned["AutoCollect"] == true
	-- Low fix: check GetHighestTier >= 2 (handles skipping tier 2 via double-cascade!)
	local hasMergedSupplier = SupplierConfig.GetHighestTier(profile.Suppliers or {}) >= 2
	local isSuperSimple = profile.Experiments and profile.Experiments["EXP-02_TutorialMode"] == "EXP02_B"

	local target: GuideTarget? = nil

	if isSuperSimple then
		-- B1 Fix (Patch P1): Hall MUST come first because z1a_hire_supplier_lv1 requires z1a_starter_hall!
		-- Order: Hall ($0) -> FREE Walker ($0, instant 5->1 Bicycle!) -> 1st Table ($25) -> Collect Cash (or instant Complete w/ AutoCollect)
		if hasMergedSupplier and unlocked["z1a_starter_hall"] and unlocked["z1a_table_ts2"] and (didCollectCash or hasAutoCollect or (profile.Cash or 0) >= 75) then
			sentTerminalAction = true
			sendStep("Complete")
			banner.Visible = false
			clearGuideVisuals()
			return
		elseif not unlocked["z1a_starter_hall"] then
			target = {
				StepIndex = 1,
				TotalSteps = 3,
				ShortLabel = "OPEN HALL",
				PromptText = "Step on the FREE Entrance Pad to open your Imperial Hot Pot Hall!",
				TargetKind = "Pad",
				PadId = "z1a_starter_hall",
			}
		elseif not hasMergedSupplier then
			target = {
				StepIndex = 2,
				TotalSteps = 3,
				ShortLabel = "FREE 5→1 MERGE",
				PromptText = "Follow the Gold Arrow to the FREE ($0) Lv 1 Walker Pad for an instant 5→1 Bicycle Merge!",
				TargetKind = "Pad",
				PadId = "z1a_hire_supplier_lv1",
			}
		elseif not unlocked["z1a_table_ts2"] then
			target = {
				StepIndex = 2,
				TotalSteps = 3,
				ShortLabel = "1ST TABLE",
				PromptText = "Step on the Green Pad ($25) to place your first Hot Pot Table!",
				TargetKind = "Pad",
				PadId = "z1a_table_ts2",
			}
		else
			target = {
				StepIndex = 3,
				TotalSteps = 3,
				ShortLabel = "COLLECT CASH",
				PromptText = "Walk over the glowing Collect Cash Pad at the Level 1 Cashier to finish (+$150 Bonus)!",
				TargetKind = "Cashier",
				PadId = nil,
			}
		end
	else
		-- EXP-02 Variant A (~55s, 6 guided steps): Hall -> Table -> Cash -> Kitchen -> Optional Cook (12s auto-advance) -> 5->1 Merge!
		if hasMergedSupplier and unlocked["z1a_starter_hall"] and unlocked["z1a_table_ts2"] then
			sentTerminalAction = true
			sendStep("Complete")
			banner.Visible = false
			clearGuideVisuals()
			return
		elseif not unlocked["z1a_starter_hall"] then
			target = {
				StepIndex = 1,
				TotalSteps = 6,
				ShortLabel = "OPEN HALL",
				PromptText = "Follow the Arrow! Step on the FREE Entrance Pad to open your Hot Pot Hall!",
				TargetKind = "Pad",
				PadId = "z1a_starter_hall",
			}
		elseif not unlocked["z1a_table_ts2"] then
			target = {
				StepIndex = 2,
				TotalSteps = 6,
				ShortLabel = "1ST TABLE",
				PromptText = "Place your first Hot Pot Table ($25) so Night-Market diners walk in!",
				TargetKind = "Pad",
				PadId = "z1a_table_ts2",
			}
		elseif not hasAutoCollect and not didCollectCash and not unlocked["z1a_kitchen_pass"] and (pending > 0 or (profile.Cash or 0) < 75) then
			target = {
				StepIndex = 3,
				TotalSteps = 6,
				ShortLabel = "COLLECT CASH",
				PromptText = "Walk over the glowing Collect Cash Pad behind the Level 1 Cashier!",
				TargetKind = "Cashier",
				PadId = nil,
			}
		elseif not unlocked["z1a_kitchen_pass"] then
			target = {
				StepIndex = 4,
				TotalSteps = 6,
				ShortLabel = "KITCHEN PASS",
				PromptText = "Unlock the Starter Kitchen Pass ($75) to unlock Chef's Special cooking!",
				TargetKind = "Pad",
				PadId = "z1a_kitchen_pass",
			}
		elseif not didCookSpecial and not cookStepSkippedByTimer then
			-- M1 Fix: Cook is 100% optional -> auto-advance to Step 6 after 12s so player NEVER stalls!
			if not cookTimerStarted then
				cookTimerStarted = true
				task.delay(12, function()
					if not didCookSpecial and not sentTerminalAction then
						cookStepSkippedByTimer = true
						if latestProfile then
							evaluateGuide(latestProfile)
						end
					end
				end)
			end
			target = {
				StepIndex = 5,
				TotalSteps = 6,
				ShortLabel = "COOK BONUS",
				PromptText = "Optional Bonus: Walk to the Kitchen Pass & tap COOK SPECIAL! (auto-continues in a few sec)",
				TargetKind = "Kitchen",
				PadId = nil,
			}
		else
			local walkers = (profile.Suppliers and profile.Suppliers[1]) or 1
			local remaining = math.max(1, 5 - walkers)
			target = {
				StepIndex = 6,
				TotalSteps = 6,
				ShortLabel = "5→1 MERGE",
				PromptText = string.format("Hire %d more Lv 1 Walker%s at the Rear Dock for your first automatic 5→1 Bicycle Merge (+$150)!", remaining, if remaining == 1 then "" else "s"),
				TargetKind = "Pad",
				PadId = "z1a_hire_supplier_lv1",
			}
		end
	end

	-- M1 Fix: If pointing at a paid pad the player can't afford yet while cash is waiting at the Cashier, steer to Cashier first!
	if target and target.TargetKind == "Pad" and target.PadId and not hasAutoCollect and pending > 0 then
		local padCost = getLivePadCost(target.PadId)
		if padCost > 0 and (profile.Cash or 0) < padCost then
			target = {
				StepIndex = target.StepIndex,
				TotalSteps = target.TotalSteps,
				ShortLabel = "COLLECT CASH",
				PromptText = string.format("Collect cash at the Level 1 Cashier to afford %s!", target.ShortLabel),
				TargetKind = "Cashier",
				PadId = nil,
			}
		end
	end

	if target then
		activeGuide = target
		ensureGuideVisuals()
		showBanner(target)
		if target.StepIndex > lastSentStep then
			lastSentStep = target.StepIndex
			sendStep(target.StepIndex)
		end
	end
end

function TutorialController.Init(rootGui: ScreenGui)
	local holder, face = UITheme.Panel(rootGui, {
		Name = "OnboardingBanner",
		Size = UDim2.fromOffset(470, 96),
		Position = restPosition,
		Anchor = Vector2.new(0.5, 1),
		GoldTrim = true,
		ZIndex = 8,
	})
	holder.Visible = false
	banner = holder
	bannerScale = Instance.new("UIScale")
	bannerScale.Parent = holder

	headerLabel = UITheme.Text(face, {
		Name = "Header",
		Text = "QUICK GUIDE",
		Size = UDim2.new(1, -112, 0, 20),
		Position = UDim2.fromOffset(14, 6),
		Display = true,
		Color = C.ImperialGold,
		XAlign = Enum.TextXAlignment.Left,
		TextSize = 13,
		Outline = 2,
	})

	-- Smooth gold progress bar
	local track = UITheme.Frame(face, "ProgressTrack", UDim2.new(1, -116, 0, 7), UDim2.fromOffset(14, 28), C.SlateShade, 2)
	UITheme.Corner(track, 4)
	progressFill = UITheme.Frame(track, "ProgressFill", UDim2.fromScale(0.16, 1), UDim2.new(), C.Green, 3)
	UITheme.Corner(progressFill, 4)

	stepLabel = UITheme.Text(face, {
		Name = "StepText",
		Size = UDim2.new(1, -114, 1, -42),
		Position = UDim2.fromOffset(14, 38),
		Display = false,
		Color = C.WarmCream,
		XAlign = Enum.TextXAlignment.Left,
		Wrapped = true,
		Scaled = true,
		TextSize = 15,
	})

	local skip = UITheme.Button(face, {
		Name = "Skip",
		Size = UDim2.fromOffset(86, 68),
		Position = UDim2.new(1, -8, 0.5, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		Text = "Skip",
		TextColor = C.Charcoal,
		TextSize = 18,
		ZIndex = 3,
	})
	skip.Button.Activated:Connect(function()
		if not sentTerminalAction then
			sentTerminalAction = true
			sendStep("Skip")
		end
		banner.Visible = false
		clearGuideVisuals()
	end)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		-- Portrait phones: lift above the bottom-right controls.
		restPosition = UDim2.new(0.5, 0, 1, if layout.Narrow then -128 else -18)
		banner.Size = UDim2.fromOffset(math.min(470, layout.Width - 24), 96)
		banner.Position = restPosition
	end)

	-- Advance Step 5 immediately when player completes a Kitchen Cook Special
	Remotes.GetEvent(Remotes.Events.TableActivityVFX).OnClientEvent:Connect(function(payload: any)
		if type(payload) == "table" and payload.Kind == "KitchenCook" and payload.ByPlayer == true and payload.PlotIndex == myPlotIndex then
			didCookSpecial = true
			if latestProfile then
				evaluateGuide(latestProfile)
			end
		end
	end)
end

function TutorialController.SetMyPlotIndex(plotIndex: number?)
	myPlotIndex = plotIndex
	if latestProfile and not latestProfile.TutorialCompleted then
		evaluateGuide(latestProfile)
	end
end

function TutorialController.SetLowFX(enabled: boolean)
	lowFXMode = enabled == true
end

function TutorialController.UpdateProfile(profile: any)
	latestProfile = profile
	evaluateGuide(profile)
end

return TutorialController
