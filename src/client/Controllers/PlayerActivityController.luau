--!strict
-- Optional player activities: Cook Special timing bar, Noodle Dance QTE, Pour Soup / Clear Table
-- proximity prompts and local procedural character animation. The server validates every reward;
-- ignoring all of this never slows the restaurant down.

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)
local CameraDirectorController = require(script.Parent.CameraDirectorController)

-- Optional uploaded animations. Empty string = built-in procedural animation.
local CUSTOM_ANIM_IDS: { [string]: string } = {
	CookWok = "",
	PourSoup = "",
	ClearTable = "",
	NoodleDance = "",
}

local PROMPT_RANGE = 12
local PROMPT_MAX_HEIGHT = 8 -- stops prompts from the floor above or below
local LEASH_RANGE = 16
local NOODLE_PLOT_RANGE = 40 -- server accepts 42
local COOK_DURATION = 2.5
local NOODLE_DURATION = 2.4
local NOODLE_BEATS = { 0.25, 0.55, 0.85 }
local CLEAR_WINDOW = 2.5 -- client expiry only; a new SeatParty removes the prompt sooner
local SPACE_ACTION = "HotPotActivityPress"

local localPlayer = Players.LocalPlayer
local C = UITheme.Colors

type TableWindow = { PlotIndex: number, TableId: string, Expires: number }
type Prompt = { Kind: "Cook" | "Cooling" | "Soup" | "Clear", Key: string?, TableId: string? }
type QTE = {
	Kind: "Cook" | "Noodle",
	StartedAt: number,
	Duration: number,
	Anchor: Vector3,
	Beat: number,
	Score: number,
}
type Pose = "Stir" | "Toss" | "Pour" | "Sweep" | "Noodle"

local PlayerActivityController = {}

local gui: ScreenGui
local myPlotIndex: number? = nil
local unlockedPads: { [string]: boolean } = {}
local soupWindows: { [string]: TableWindow } = {}
local clearWindows: { [string]: TableWindow } = {}
local cookReadyAt = 0
local noodleUntil = 0
local noodleReadyAt = 0
local actionBusyUntil = 0
local currentPrompt: Prompt? = nil
local qte: QTE? = nil
local qteConnection: RBXScriptConnection? = nil
local animationCleanup: (() -> ())? = nil

local promptButton: UITheme.Button3D
local noodleButton: UITheme.Button3D
local timingHolder: Frame
local timingTitle: TextLabel
local timingBar: Frame
local timingMarker: TextLabel
local timingButton: UITheme.Button3D
local zoneFolder: Frame

---------------------------------------------------------------------------
-- World helpers
---------------------------------------------------------------------------
local function plotOrigin(plotIndex: number): CFrame
	local side = if plotIndex <= 3 then -1 else 1
	local z = ((plotIndex - 1) % 3 - 1) * 72
	return CFrame.new(side * 53, 0, z) * CFrame.Angles(0, if side == 1 then 0 else math.pi, 0)
end

local function tableWorldPos(plotIndex: number, tableId: string): Vector3?
	local pad = PadConfig.ById[tableId]
	if not pad then
		return nil
	end
	local anchor = PadConfig.GetTableAnchor(pad)
	return (plotOrigin(plotIndex) * CFrame.new(anchor[1], anchor[2], anchor[3])).Position
end

local function getRoot(): BasePart?
	local char = localPlayer.Character
	local humanoid = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if not char or not humanoid or humanoid.Health <= 0 then
		return nil
	end
	return char:FindFirstChild("HumanoidRootPart") :: BasePart?
end

local function isNear(root: BasePart, pos: Vector3): boolean
	return (root.Position - pos).Magnitude <= PROMPT_RANGE and math.abs(root.Position.Y - pos.Y) <= PROMPT_MAX_HEIGHT
end

---------------------------------------------------------------------------
-- Character animation + temporary props (client only)
---------------------------------------------------------------------------
local ANIM_KEY: { [Pose]: string } = {
	Stir = "CookWok",
	Toss = "CookWok",
	Pour = "PourSoup",
	Sweep = "ClearTable",
	Noodle = "NoodleDance",
}

local function stopAnimation()
	local cleanup = animationCleanup
	animationCleanup = nil
	if cleanup then
		cleanup()
	end
end

local function weldProp(hand: BasePart, trash: { Instance }, size: Vector3, color: Color3, offset: CFrame, shape: Enum.PartType?): (Part, Weld)
	local part = Instance.new("Part")
	part.Name = "ActivityProp"
	part.Shape = shape or Enum.PartType.Block
	part.Size = size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Massless = true

	local weld = Instance.new("Weld")
	weld.Part0 = hand
	weld.Part1 = part
	weld.C0 = CFrame.new(0, -hand.Size.Y / 2, 0) * offset
	weld.Parent = part
	part.CFrame = hand.CFrame * weld.C0
	part.Parent = hand.Parent
	table.insert(trash, part)
	return part, weld
end

-- Returns degrees: right pitch/yaw/roll/elbow, left pitch/yaw/roll/elbow, waist lean/yaw.
local function poseAngles(pose: Pose, t: number): (number, number, number, number, number, number, number, number, number, number)
	if pose == "Stir" then
		local a = t * 9
		return 65 + 10 * math.sin(a), 15 * math.cos(a), 0, 25 + 10 * math.cos(a), 40, 0, 0, 45, 8, 6 * math.sin(a)
	elseif pose == "Toss" then
		local flick = math.max(0, math.sin(t * math.pi * 2 / 0.6))
		return 55 + 55 * flick, 0, 0, 55 - 30 * flick, 40 + 20 * flick, 0, 0, 50, 10 - 16 * flick, 0
	elseif pose == "Pour" then
		local raise = math.clamp(t / 0.25, 0, 1)
		local tilt = math.clamp((t - 0.2) / 0.3, 0, 1)
		return 80 * raise, 0, -35 * tilt, 15, 35 * raise, 0, 0, 40, 10 * raise, 0
	elseif pose == "Sweep" then
		local s = math.sin(t / 0.7 * math.pi * 3)
		return 55, 45 * s, 0, 15, 25, 0, 0, 30, 18, 20 * s
	end
	local w = math.sin(t * 10)
	return 110 + 35 * w, 0, 25, 20, 110 - 35 * w, 0, -25, 20, 0, 12 * math.sin(t * 5)
end

local function playAnimation(pose: Pose, duration: number)
	stopAnimation()
	local char = localPlayer.Character
	local humanoid = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if not char or not humanoid or humanoid.Health <= 0 then
		return
	end
	local isR15 = humanoid.RigType == Enum.HumanoidRigType.R15

	local function findJoint(partName: string, jointName: string): any
		local part = char:FindFirstChild(partName)
		local joint = if part then part:FindFirstChild(jointName) else nil
		if joint and (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint")) then
			return joint
		end
		return nil
	end

	local rightShoulder = if isR15 then findJoint("RightUpperArm", "RightShoulder") else findJoint("Torso", "Right Shoulder")
	local leftShoulder = if isR15 then findJoint("LeftUpperArm", "LeftShoulder") else findJoint("Torso", "Left Shoulder")
	local rightElbow = if isR15 then findJoint("RightLowerArm", "RightElbow") else nil
	local leftElbow = if isR15 then findJoint("LeftLowerArm", "LeftElbow") else nil
	local waist = if isR15 then findJoint("UpperTorso", "Waist") else nil
	local joints = { rightShoulder, leftShoulder, rightElbow, leftElbow, waist } -- R6 leaves holes

	local trash: { Instance } = {}
	local ribbons: { { Weld: Weld, Base: CFrame, Index: number } } = {}
	local stream: Part? = nil
	local rightHand = char:FindFirstChild(if isR15 then "RightHand" else "Right Arm") :: BasePart?
	local leftHand = char:FindFirstChild(if isR15 then "LeftHand" else "Left Arm") :: BasePart?

	pcall(function()
		if not rightHand then
			return
		end
		if pose == "Stir" or pose == "Toss" then
			weldProp(rightHand, trash, Vector3.new(0.22, 1.2, 0.22), C.DeepRed, CFrame.new(0, -0.5, 0))
			weldProp(rightHand, trash, Vector3.new(0.45, 2, 2), C.Charcoal, CFrame.new(0, -1.9, 0) * CFrame.Angles(0, math.pi / 2, 0), Enum.PartType.Cylinder)
			weldProp(rightHand, trash, Vector3.new(0.45, 0.45, 0.45), C.ImperialGold, CFrame.new(0.35, -1.8, -0.3), Enum.PartType.Ball)
			weldProp(rightHand, trash, Vector3.new(0.4, 0.4, 0.4), C.Green, CFrame.new(-0.35, -2.1, -0.3), Enum.PartType.Ball)
		elseif pose == "Pour" then
			weldProp(rightHand, trash, Vector3.new(1.1, 1.1, 1.1), C.ImperialGold, CFrame.new(0, -0.7, 0), Enum.PartType.Ball)
			weldProp(rightHand, trash, Vector3.new(0.18, 0.9, 0.18), C.GoldShadow, CFrame.new(0, -1.55, 0))
			weldProp(rightHand, trash, Vector3.new(0.2, 0.9, 0.2), C.DeepRed, CFrame.new(0, -0.7, -0.75))
			local broth = weldProp(rightHand, trash, Vector3.new(1.6, 0.16, 0.16), C.ImperialGold, CFrame.new(0, -2, 0.85) * CFrame.Angles(0, math.pi / 2, 0), Enum.PartType.Cylinder)
			broth.Transparency = 1
			stream = broth
		elseif pose == "Sweep" then
			weldProp(rightHand, trash, Vector3.new(1.2, 1, 0.18), C.WarmCream, CFrame.new(0, -0.35, 0))
		else
			for _, hand in { rightHand, leftHand } do
				for i = 1, 4 do
					local base = CFrame.new(0, -0.45 * i, 0)
					local _, weld = weldProp(hand :: BasePart, trash, Vector3.new(0.16, 0.45, 0.16), C.WarmCream, base)
					table.insert(ribbons, { Weld = weld, Base = weld.C0, Index = i })
				end
			end
		end
	end)

	local track: AnimationTrack? = nil
	local customId = CUSTOM_ANIM_IDS[ANIM_KEY[pose]]
	if customId ~= "" then
		pcall(function()
			local animator = humanoid:FindFirstChildOfClass("Animator") :: Animator
			local animation = Instance.new("Animation")
			animation.AnimationId = customId
			local loaded = animator:LoadAnimation(animation)
			loaded.Priority = Enum.AnimationPriority.Action
			loaded:Play(0.1)
			track = loaded
		end)
	end

	local function arm(joint: any, side: number, pitch: number, yaw: number, roll: number)
		if not joint then
			return
		end
		if isR15 then
			joint.Transform = CFrame.Angles(0, math.rad(yaw), math.rad(roll)) * CFrame.Angles(math.rad(pitch), 0, 0)
		else
			-- R6 shoulder joints are turned 90 degrees, so forward pitch is the joint's Z axis.
			joint.Transform = CFrame.Angles(0, math.rad(yaw), 0) * CFrame.Angles(0, 0, side * math.rad(pitch))
		end
	end

	local started = os.clock()
	-- PreSimulation runs after the Animator, so these transforms win over walk/idle.
	local connection = RunService.PreSimulation:Connect(function()
		local t = os.clock() - started
		if t >= duration or humanoid.Health <= 0 then
			stopAnimation()
			return
		end
		if stream and t > 0.35 then
			stream.Transparency = 0.15
		end
		for _, ribbon in ribbons do
			ribbon.Weld.C0 = ribbon.Base * CFrame.new(math.sin(t * 12 - ribbon.Index) * 0.18 * ribbon.Index, 0, 0)
		end
		-- A missing or unowned AnimationId loads with zero length: fall back to procedural.
		local custom = track
		if custom and (custom.Length > 0 or t < 0.4) then
			return
		end
		pcall(function()
			local rp, ry, rr, re, lp, ly, lr, le, lean, turn = poseAngles(pose, t)
			arm(rightShoulder, 1, rp, ry, rr)
			arm(leftShoulder, -1, lp, ly, lr)
			if rightElbow then
				rightElbow.Transform = CFrame.Angles(math.rad(re), 0, 0)
			end
			if leftElbow then
				leftElbow.Transform = CFrame.Angles(math.rad(le), 0, 0)
			end
			if waist then
				waist.Transform = CFrame.Angles(math.rad(-lean), math.rad(turn), 0)
			end
		end)
	end)

	animationCleanup = function()
		connection:Disconnect()
		if track then
			track:Stop(0.1)
		end
		for _, joint in joints do
			pcall(function()
				joint.Transform = CFrame.identity
			end)
		end
		for _, inst in trash do
			inst:Destroy()
		end
	end
end

---------------------------------------------------------------------------
-- Feedback pop
---------------------------------------------------------------------------
local function popMessage(text: string)
	local label = UITheme.Text(gui, {
		Name = "ActivityPop",
		Text = text,
		Size = UDim2.fromOffset(math.min(360, UITheme.GetLayout(gui).Width - 24), 48),
		Position = UDim2.fromScale(0.5, 0.36),
		Anchor = Vector2.new(0.5, 0.5),
		Display = true,
		Color = C.ImperialGold,
		TextSize = 30,
		Scaled = true,
		Outline = 3,
		ZIndex = 20,
	})
	if not UITheme.IsLowFX() then
		local scale = Instance.new("UIScale")
		scale.Scale = 0.5
		scale.Parent = label
		UITheme.Tween(scale, 0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
	end
	task.delay(1.2, function()
		label:Destroy()
	end)
end

---------------------------------------------------------------------------
-- Timing bar shared by both QTEs
---------------------------------------------------------------------------
local function cursorPosition(active: QTE): number
	local elapsed = os.clock() - active.StartedAt
	if active.Kind == "Noodle" then
		return math.clamp(elapsed / NOODLE_DURATION, 0, 1)
	end
	local x = elapsed / (COOK_DURATION / 2) -- one sweep right, one sweep back
	return math.clamp(if x <= 1 then x else 2 - x, 0, 1)
end

local function closeTiming()
	qte = nil
	if qteConnection then
		qteConnection:Disconnect()
		qteConnection = nil
	end
	ContextActionService:UnbindAction(SPACE_ACTION)
	timingHolder.Visible = false
end

local function cancelQTE()
	if qte then
		local wasCook = qte.Kind == "Cook"
		closeTiming()
		stopAnimation()
		if wasCook then
			CameraDirectorController.Cancel()
		end
	end
end

local function finishCook(active: QTE)
	local distance = math.abs(cursorPosition(active) - 0.5)
	local accuracy = if distance <= 0.08 then 1 else math.clamp(1 - (distance - 0.08) / 0.42, 0, 1)
	local isPerfect = accuracy >= EconomyConfig.COOK_PERFECT_ACCURACY
	closeTiming()
	cookReadyAt = os.clock() + EconomyConfig.COOK_COOLDOWN_SEC + 0.25 -- latency slack
	Remotes.GetEvent(Remotes.Events.RequestCookDish):FireServer(accuracy)
	popMessage(if isPerfect then "CHEF'S SPECIAL! PERFECT!" else "TASTY!")
	actionBusyUntil = os.clock() + 1.2
	playAnimation("Toss", 1.2)
	CameraDirectorController.PulseCookRelease(isPerfect)
end

local function finishNoodle(active: QTE)
	if active.Beat == 0 then
		cancelQTE() -- never tapped: keep the server window for a retry
		return
	end
	local accuracy = math.clamp(active.Score / #NOODLE_BEATS, 0, 1)
	closeTiming()
	noodleUntil = 0
	noodleReadyAt = os.clock() + 12.5 -- server cooldown is 12s
	Remotes.GetEvent(Remotes.Events.RequestCompleteNoodleQTE):FireServer(accuracy)
	popMessage(if accuracy >= 0.8 then "NOODLE MASTER!" else "NICE MOVES!")
	actionBusyUntil = os.clock() + 1.6
	playAnimation("Noodle", 1.6)
end

local function pressTiming()
	local active = qte
	if not active then
		return
	end
	if active.Kind == "Cook" then
		finishCook(active)
		return
	end
	-- Tap N scores beat N, so mashing the button scores badly.
	active.Beat += 1
	local distance = math.abs(cursorPosition(active) - NOODLE_BEATS[active.Beat])
	active.Score += if distance <= 0.05 then 1 else math.max(0, 1 - (distance - 0.05) / 0.15)
	local zone = zoneFolder:FindFirstChild("Beat" .. tostring(active.Beat)) :: Frame?
	if zone then
		zone.BackgroundColor3 = if distance <= 0.12 then C.Green else C.Disabled
	end
	if active.Beat >= #NOODLE_BEATS then
		finishNoodle(active)
	end
end

local function addZone(name: string, from: number, to: number, color: Color3, zindex: number)
	local zone = UITheme.Frame(zoneFolder, name, UDim2.fromScale(to - from, 1), UDim2.fromScale(from, 0), color, zindex)
	UITheme.Corner(zone, 6)
end

local function startQTE(kind: "Cook" | "Noodle", anchor: Vector3)
	if qte then
		return
	end
	for _, child in zoneFolder:GetChildren() do
		child:Destroy()
	end
	if kind == "Cook" then
		timingTitle.Text = "HIT THE GOLD!"
		timingMarker.Text = "🔥"
		timingButton.Label.Text = "TOSS WOK!"
		addZone("Good", 0.30, 0.70, C.Green, 4)
		addZone("Perfect", 0.42, 0.58, C.ImperialGold, 5)
	else
		timingTitle.Text = "TAP ON 3 BEATS!"
		timingMarker.Text = "🍜"
		timingButton.Label.Text = "SWING!"
		for i, beat in NOODLE_BEATS do
			addZone("Beat" .. tostring(i), beat - 0.05, beat + 0.05, C.ImperialGold, 4)
		end
	end

	local active: QTE = {
		Kind = kind,
		StartedAt = os.clock(),
		Duration = if kind == "Cook" then COOK_DURATION else NOODLE_DURATION,
		Anchor = anchor,
		Beat = 0,
		Score = 0,
	}
	qte = active
	timingMarker.Position = UDim2.fromScale(0, 0.5)
	timingHolder.Visible = true
	promptButton.Holder.Visible = false
	noodleButton.Holder.Visible = false
	currentPrompt = nil
	if kind == "Cook" then
		playAnimation("Stir", COOK_DURATION + 0.2)
		CameraDirectorController.StartCookFocus(anchor)
	end

	-- Space tosses instead of jumping while the bar is open.
	ContextActionService:BindActionAtPriority(SPACE_ACTION, function(_, state: Enum.UserInputState)
		if state == Enum.UserInputState.Begin then
			pressTiming()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 1, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)

	qteConnection = RunService.RenderStepped:Connect(function()
		local root = getRoot()
		if not root or (root.Position - active.Anchor).Magnitude > LEASH_RANGE then
			cancelQTE()
			return
		end
		if os.clock() - active.StartedAt >= active.Duration then
			if active.Kind == "Noodle" then
				finishNoodle(active)
			else
				cancelQTE()
				popMessage("TOO SLOW! TRY AGAIN")
			end
			return
		end
		timingMarker.Position = UDim2.fromScale(cursorPosition(active), 0.5)
	end)
end

---------------------------------------------------------------------------
-- Contextual prompts
---------------------------------------------------------------------------
local function nearestWindow(windows: { [string]: TableWindow }, root: BasePart, now: number): (string?, TableWindow?)
	local bestKey: string? = nil
	local best: TableWindow? = nil
	local bestDistance = math.huge
	for key, window in windows do
		if now >= window.Expires then
			windows[key] = nil
		elseif window.PlotIndex == myPlotIndex then
			local pos = tableWorldPos(window.PlotIndex, window.TableId)
			if pos and isNear(root, pos) then
				local distance = (root.Position - pos).Magnitude
				if distance < bestDistance then
					bestKey, best, bestDistance = key, window, distance
				end
			end
		end
	end
	return bestKey, best
end

local function showPrompt(prompt: Prompt, text: string, color: Color3, lipColor: Color3, textColor: Color3)
	currentPrompt = prompt
	promptButton.Label.Text = text
	promptButton.Label.TextColor3 = textColor
	UITheme.Recolor(promptButton.Face, promptButton.Lip, color, lipColor)
	promptButton.Holder.Visible = true
end

-- One proximity pill at a time: Cook > Pour Soup > Clear Table. A cooling-down Cook pill
-- yields to a table that can actually be helped.
local function refreshPrompts()
	local root = getRoot()
	local plotIndex = myPlotIndex
	local now = os.clock()
	if not root or not plotIndex or qte or now < actionBusyUntil then
		currentPrompt = nil
		promptButton.Holder.Visible = false
		noodleButton.Holder.Visible = false
		return
	end
	local origin = plotOrigin(plotIndex)

	noodleButton.Holder.Visible = unlockedPads["z1b_bian_lian_stage"] == true
		and now >= noodleReadyAt
		and now < noodleUntil - NOODLE_DURATION
		and (root.Position - origin.Position).Magnitude <= NOODLE_PLOT_RANGE

	local kitchen = (origin * CFrame.new(27.5, 0, 8.5)).Position
	local atKitchen = EconomyConfig.CanCookSpecial(unlockedPads) and isNear(root, kitchen)
	if atKitchen and now >= cookReadyAt then
		showPrompt({ Kind = "Cook" }, "🔥 COOK SPECIAL!", C.LacquerRed, C.DeepRed, C.WarmCream)
		return
	end
	local soupKey, soup = nearestWindow(soupWindows, root, now)
	if soupKey and soup then
		showPrompt({ Kind = "Soup", Key = soupKey, TableId = soup.TableId }, "🍲 POUR SOUP (+25%!)", C.ImperialGold, C.GoldShadow, C.Charcoal)
		return
	end
	local clearKey, clearing = nearestWindow(clearWindows, root, now)
	if clearKey and clearing then
		showPrompt({ Kind = "Clear", Key = clearKey, TableId = clearing.TableId }, "✨ CLEAR TABLE!", C.Green, C.DeepGreen, C.Charcoal)
		return
	end
	if atKitchen then
		local text = string.format("🔥 COOK SPECIAL! (%ds)", math.ceil(cookReadyAt - now))
		showPrompt({ Kind = "Cooling" }, text, C.Disabled, C.DisabledShade, C.Charcoal)
		return
	end
	currentPrompt = nil
	promptButton.Holder.Visible = false
end

local function onPromptPressed()
	local prompt = currentPrompt
	local root = getRoot()
	local plotIndex = myPlotIndex
	if not prompt or not root or not plotIndex or qte or os.clock() < actionBusyUntil then
		return
	end
	if prompt.Kind == "Cook" then
		if os.clock() >= cookReadyAt then
			startQTE("Cook", (plotOrigin(plotIndex) * CFrame.new(27.5, 0, 8.5)).Position)
		end
		return
	end
	local key, tableId = prompt.Key, prompt.TableId
	if prompt.Kind == "Cooling" or not key or not tableId then
		return
	end
	local isSoup = prompt.Kind == "Soup"
	local windows = if isSoup then soupWindows else clearWindows
	if not windows[key] then
		return
	end
	windows[key] = nil
	local remote = if isSoup then Remotes.Events.RequestPourSoupBase else Remotes.Events.RequestClearTable
	Remotes.GetEvent(remote):FireServer(tableId)
	local duration = if isSoup then 0.9 else 0.7
	actionBusyUntil = os.clock() + duration
	promptButton.Holder.Visible = false
	playAnimation(if isSoup then "Pour" else "Sweep", duration)
end

local function onDiningEvent(payload: any)
	if type(payload) ~= "table" or type(payload.PlotIndex) ~= "number" or type(payload.TableId) ~= "string" then
		return
	end
	local key = string.format("%d:%s", payload.PlotIndex, payload.TableId)
	local function window(seconds: number): TableWindow
		return { PlotIndex = payload.PlotIndex, TableId = payload.TableId, Expires = os.clock() + seconds }
	end
	if payload.Action == "SeatParty" then
		clearWindows[key] = nil
		soupWindows[key] = if payload.SoupState == "Pending" then window(EconomyConfig.SOUP_AUTO_POUR_SEC) else nil
	elseif payload.Action == "PourSoup" or payload.Action == "CheckoutViaCashier" then
		soupWindows[key] = nil
	elseif payload.Action == "TableClearing" then
		soupWindows[key] = nil
		clearWindows[key] = if payload.ByPlayer then nil else window(CLEAR_WINDOW)
	end
end

---------------------------------------------------------------------------
-- UI construction
---------------------------------------------------------------------------
local function buildUI()
	promptButton = UITheme.Button(gui, {
		Name = "ActivityPrompt",
		Size = UDim2.fromOffset(250, 66),
		Anchor = Vector2.new(0.5, 1),
		GoldTrim = true,
		ZIndex = 8,
		TextSize = 20,
	})
	promptButton.Holder.Visible = false
	promptButton.Button.Activated:Connect(onPromptPressed)

	noodleButton = UITheme.Button(gui, {
		Name = "NoodlePrompt",
		Size = UDim2.fromOffset(220, 66),
		Anchor = Vector2.new(0.5, 0),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		ZIndex = 8,
		Text = "🍜 NOODLE DANCE QTE!",
		TextColor = C.Charcoal,
		TextSize = 18,
	})
	noodleButton.Holder.Visible = false
	noodleButton.Button.Activated:Connect(function()
		local root = getRoot()
		if root and os.clock() >= actionBusyUntil then
			startQTE("Noodle", root.Position)
		end
	end)

	local holder, face = UITheme.Panel(gui, {
		Name = "ActivityTimingBar",
		Size = UDim2.fromOffset(340, 104),
		Anchor = Vector2.new(0.5, 1),
		GoldTrim = true,
		ZIndex = 9,
	})
	holder.Visible = false
	timingHolder = holder
	timingTitle = UITheme.Text(face, { Display = true, Color = C.WarmCream, TextSize = 18, Scaled = true, Outline = 1.5, ZIndex = 4 })
	timingBar = UITheme.Frame(face, "Bar", UDim2.fromOffset(180, 30), nil, C.CreamShade, 4)
	UITheme.Corner(timingBar, 8)
	UITheme.Stroke(timingBar, 2)
	zoneFolder = UITheme.Frame(timingBar, "Zones", UDim2.fromScale(1, 1), nil, nil, 4)
	timingMarker = UITheme.Text(timingBar, {
		Name = "Marker",
		Size = UDim2.fromOffset(34, 34),
		Anchor = Vector2.new(0.5, 0.5),
		TextSize = 28,
		ZIndex = 8,
	})
	timingButton = UITheme.Button(face, {
		Name = "TimingPress",
		Size = UDim2.fromOffset(124, 68),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		TextColor = C.Charcoal,
		TextSize = 20,
		ZIndex = 5,
	})
	-- Down, not Activated: timing should register on press.
	timingButton.Button.MouseButton1Down:Connect(pressTiming)

	-- Bottom-centre, kept clear of the thumbstick, jump button, Bian Lian and tutorial banner.
	UITheme.OnLayoutChanged(gui, function(layout: UITheme.Layout)
		local bottom = if layout.Narrow
			then layout.PerkOffset.Y + layout.MaxPerks * 72 + 12
			elseif layout.Compact then 104
			else 120
		promptButton.Holder.Position = UDim2.new(0.5, 0, 1, -bottom)
		timingHolder.Position = UDim2.new(0.5, 0, 1, -bottom)
		noodleButton.Holder.Position = UDim2.new(0.5, 0, 0, if layout.Narrow then 140 else 86)

		if layout.Narrow then
			local width = math.clamp(layout.Width - 196, 240, 340)
			timingHolder.Size = UDim2.fromOffset(width, 150)
			timingTitle.Size = UDim2.new(1, -16, 0, 22)
			timingTitle.Position = UDim2.fromOffset(8, 6)
			timingBar.Size = UDim2.new(1, -40, 0, 30)
			timingBar.Position = UDim2.fromOffset(20, 34)
			timingButton.Holder.AnchorPoint = Vector2.new(0.5, 1)
			timingButton.Holder.Position = UDim2.new(0.5, 0, 1, -6)
			timingButton.Holder.Size = UDim2.fromOffset(180, 66)
		else
			local width = math.clamp(layout.Width - 485, 280, 340)
			timingHolder.Size = UDim2.fromOffset(width, 104)
			timingTitle.Size = UDim2.new(1, -152, 0, 26)
			timingTitle.Position = UDim2.fromOffset(12, 12)
			timingBar.Size = UDim2.new(1, -168, 0, 30)
			timingBar.Position = UDim2.fromOffset(20, 50)
			timingButton.Holder.AnchorPoint = Vector2.new(1, 0.5)
			timingButton.Holder.Position = UDim2.new(1, -10, 0.5, 0)
			timingButton.Holder.Size = UDim2.fromOffset(124, 68)
		end
	end)
end

---------------------------------------------------------------------------
-- Public API
---------------------------------------------------------------------------
function PlayerActivityController.Init(rootGui: ScreenGui)
	gui = rootGui
	buildUI()

	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(onDiningEvent)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(info: any)
		if type(info) == "table" and info.OwnerUserId == localPlayer.UserId then
			noodleUntil = os.clock() + (info.ActiveDurationSec or EconomyConfig.BIAN_LIAN_DURATION_SEC)
		end
	end)

	Remotes.GetEvent(Remotes.Events.TablePerkSpawned).OnClientEvent:Connect(function()
		if unlockedPads["z1b_bian_lian_stage"] then
			noodleUntil = os.clock() + 18 -- matches the server window
		end
	end)

	localPlayer.CharacterRemoving:Connect(function()
		cancelQTE()
		stopAnimation()
		actionBusyUntil = 0
	end)

	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		if elapsed >= 0.15 then
			elapsed = 0
			refreshPrompts()
		end
	end)
end

function PlayerActivityController.SetMyPlotIndex(plotIndex: number?)
	if plotIndex ~= myPlotIndex then
		cancelQTE()
		myPlotIndex = plotIndex
	end
end

function PlayerActivityController.UpdateProfile(profile: any)
	if type(profile) == "table" and type(profile.UnlockedPads) == "table" then
		unlockedPads = profile.UnlockedPads
	end
end

return PlayerActivityController
