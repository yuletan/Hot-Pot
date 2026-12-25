--!strict
-- Decoupled Playable Customer Mode UI (GDD Fig 6.4):
-- "7-Up, 8-Down" timing gauge, Spice Tolerance Meter + Sour Plum Juice / Ice Jelly cool-downs,
-- and 1-5 Star Peer Review. The server alone judges dip timing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local CustomerModeUI = {}

local PANEL_W, PANEL_H = 440, 286
local CRIMSON = Color3.fromHex("C4161C")
local ORANGE = Color3.fromHex("F5821F")
local DIP_DEBOUNCE_SEC = 1.5 -- mirrors CustomerModeService

local panel: Frame
local panelScale: UIScale
local body: Frame
local reviewFrame: Frame
local heatFill: Frame
local heatText: TextLabel
local streakText: TextLabel
local streakScale: UIScale
local dipsText: TextLabel
local ringCursor: Frame
local dipButton: UITheme.Button3D
local edgeGui: ScreenGui
local edges: { Frame } = {}

local isActive = false
local dipPhase = 0 -- 0..1 sweep; the drawn Golden Zone is 0.68..0.84
local heatTarget = 15
local heatShown = 15
local lastStreak = 0
local dipReadyAt = 0
local loop: RBXScriptConnection? = nil

local function send(eventName: string, ...: any)
	Remotes.GetEvent(eventName):FireServer(...)
end

local function heatColor(pct: number): Color3
	if pct <= 75 then
		return C.ImperialGold:Lerp(ORANGE, math.clamp((pct - 40) / 35, 0, 1))
	end
	return ORANGE:Lerp(CRIMSON, math.clamp((pct - 75) / 10, 0, 1))
end

local function setEdges(transparency: number)
	for _, edge in edges do
		edge.Visible = transparency < 1
		edge.BackgroundTransparency = transparency
	end
end

local function step(dt: number)
	dipPhase = (dipPhase + dt * 0.55) % 1.0 -- matches the server's cycle speed
	ringCursor.Position = UDim2.new(dipPhase, 0, 0.5, 0)

	heatShown += (heatTarget - heatShown) * math.min(1, dt * 8)
	heatFill.Size = UDim2.fromScale(math.clamp(heatShown / 100, 0, 1), 1)
	heatFill.BackgroundColor3 = heatColor(heatShown)

	if heatTarget >= 85 then
		setEdges(if UITheme.IsLowFX() then 0.55 else 0.45 + 0.25 * math.sin(os.clock() * 6))
	else
		setEdges(1)
	end

	local waiting = os.clock() < dipReadyAt
	UITheme.Recolor(dipButton.Face, dipButton.Lip, if waiting then C.Disabled else C.Green, if waiting then C.DisabledShade else C.DeepGreen)
	dipButton.Label.Text = if waiting then "WAIT…" else "DIP / LIFT!"
end

local function showReview(show: boolean)
	body.Visible = not show
	reviewFrame.Visible = show
end

local function setActive(active: boolean)
	if active == isActive then
		return
	end
	isActive = active
	if active then
		showReview(false)
		heatShown = heatTarget
		lastStreak = 0
		dipReadyAt = 0
		panel.Visible = true
		panel.Position = UDim2.new(0.5, 0, 1, PANEL_H + 40)
		UITheme.Tween(panel, 0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = UDim2.new(0.5, 0, 1, -10) })
		loop = RunService.RenderStepped:Connect(step)
	else
		panel.Visible = false
		setEdges(1)
		if loop then
			loop:Disconnect()
			loop = nil
		end
	end
end

local function buildEdges(rootGui: ScreenGui)
	edgeGui = Instance.new("ScreenGui")
	edgeGui.Name = "ImperialHotPotSpiceWarning"
	edgeGui.ResetOnSpawn = false
	edgeGui.IgnoreGuiInset = true
	edgeGui.ScreenInsets = Enum.ScreenInsets.None
	edgeGui.Parent = rootGui.Parent

	for _, spec in ipairs({
		{ Size = UDim2.new(1, 0, 0, 70), Pos = UDim2.fromScale(0, 0), Anchor = Vector2.new(0, 0), Rot = 90 },
		{ Size = UDim2.new(1, 0, 0, 70), Pos = UDim2.fromScale(0, 1), Anchor = Vector2.new(0, 1), Rot = 270 },
		{ Size = UDim2.new(0, 70, 1, 0), Pos = UDim2.fromScale(0, 0), Anchor = Vector2.new(0, 0), Rot = 0 },
		{ Size = UDim2.new(0, 70, 1, 0), Pos = UDim2.fromScale(1, 0), Anchor = Vector2.new(1, 0), Rot = 180 },
	}) do
		local edge = UITheme.Frame(edgeGui, "Edge", spec.Size, spec.Pos, CRIMSON)
		edge.AnchorPoint = spec.Anchor
		edge.Visible = false
		local gradient = Instance.new("UIGradient")
		gradient.Rotation = spec.Rot
		gradient.Transparency = NumberSequence.new(0, 1)
		gradient.Parent = edge
		table.insert(edges, edge)
	end
end

local function label(parent: Instance, text: string, position: UDim2, size: UDim2, textSize: number): TextLabel
	return UITheme.Text(parent, { Text = text, Position = position, Size = size, TextSize = textSize, Display = true, Scaled = true })
end

local function buildBody()
	label(body, "7-UP\n8-DOWN", UDim2.fromOffset(10, 76), UDim2.fromOffset(76, 40), 14)

	local track = UITheme.Frame(body, "Track", UDim2.new(1, -108, 0, 28), UDim2.fromOffset(92, 82), Color3.fromHex("C23B2E"), 3)
	UITheme.Corner(track, 9)
	UITheme.Stroke(track)
	UITheme.Frame(track, "NearLow", UDim2.fromScale(0.08, 1), UDim2.fromScale(0.60, 0), C.ImperialGold)
	UITheme.Frame(track, "Golden", UDim2.fromScale(0.16, 1), UDim2.fromScale(0.68, 0), C.Green)
	UITheme.Frame(track, "NearHigh", UDim2.fromScale(0.08, 1), UDim2.fromScale(0.84, 0), C.ImperialGold)
	ringCursor = UITheme.Frame(track, "Cursor", UDim2.new(0, 10, 1, 10), UDim2.fromScale(0, 0.5), C.ImperialGold, 3)
	ringCursor.AnchorPoint = Vector2.new(0.5, 0.5)
	UITheme.Corner(ringCursor, 4)
	UITheme.Stroke(ringCursor)

	label(body, "🔥 SPICE", UDim2.fromOffset(10, 124), UDim2.fromOffset(76, 22), 15)
	local heatBg = UITheme.Frame(body, "Heat", UDim2.new(1, -108, 0, 22), UDim2.fromOffset(92, 124), C.LockedSlate, 3)
	UITheme.Corner(heatBg, -1)
	UITheme.Stroke(heatBg)
	heatFill = UITheme.Frame(heatBg, "Fill", UDim2.fromScale(0.15, 1), nil, C.ImperialGold)
	UITheme.Corner(heatFill, -1)

	heatText = label(body, "Spice Heat: 15%", UDim2.fromOffset(92, 149), UDim2.fromOffset(116, 20), 13)
	streakText = label(body, "Streak: 0", UDim2.fromOffset(212, 148), UDim2.fromOffset(130, 22), 15)
	streakText.TextColor3 = C.LacquerRed
	streakScale = Instance.new("UIScale")
	streakScale.Parent = streakText
	dipsText = label(body, "", UDim2.new(1, -96, 0, 149), UDim2.fromOffset(82, 20), 12)

	dipButton = UITheme.Button(body, {
		Name = "Dip",
		Size = UDim2.fromOffset(150, 96),
		Position = UDim2.fromOffset(10, 175),
		Color = C.Green,
		LipColor = C.DeepGreen,
		Text = "DIP / LIFT!",
		TextSize = 24,
		Outline = 2,
		ZIndex = 3,
	})
	dipButton.Button.Activated:Connect(function()
		if os.clock() < dipReadyAt then
			return
		end
		dipReadyAt = os.clock() + DIP_DEBOUNCE_SEC
		send(Remotes.Events.RequestCustomerDipResult)
	end)

	local function sideButton(name: string, x: number, text: string, color: Color3, textColor: Color3): UITheme.Button3D
		return UITheme.Button(body, {
			Name = name,
			Size = UDim2.fromOffset(83, 96),
			Position = UDim2.fromOffset(x, 175),
			Color = color,
			Text = text,
			TextColor = textColor,
			TextSize = 16,
			ZIndex = 3,
		})
	end
	sideButton("Plum", 168, "Plum Juice\n-40%\n$25", Color3.fromHex("9446C9"), C.WarmCream).Button.Activated:Connect(function()
		send(Remotes.Events.RequestCustomerCoolDown, "SourPlumJuice")
	end)
	sideButton("Jelly", 257, "Ice Jelly\n-60%\n$35", Color3.fromHex("3FD8F5"), C.Charcoal).Button.Activated:Connect(function()
		send(Remotes.Events.RequestCustomerCoolDown, "IceJelly")
	end)
	sideButton("Review", 346, "Leave\nReview\n& Exit", C.ImperialGold, C.Charcoal).Button.Activated:Connect(function()
		showReview(true)
	end)
end

local function buildReview()
	label(reviewFrame, "RATE THIS RESTAURANT", UDim2.fromOffset(12, 78), UDim2.new(1, -24, 0, 30), 20)

	local row = UITheme.Frame(reviewFrame, "Stars", UDim2.new(1, -16, 0, 68), UDim2.fromOffset(8, 118), nil, 3)
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.Padding = UDim.new(0, 10)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = row

	for star = 1, 5 do
		local b = UITheme.Button(row, {
			Name = "Star" .. tostring(star),
			Size = UDim2.fromOffset(66, 68),
			Color = C.ImperialGold,
			LipColor = C.GoldShadow,
			LayoutOrder = star,
			Text = tostring(star) .. "★",
			TextColor = C.Charcoal,
			TextSize = 22,
		})
		b.Button.Activated:Connect(function()
			showReview(false)
			send(Remotes.Events.RequestSubmitPeerReview, star)
		end)
	end

	local back = UITheme.Button(reviewFrame, {
		Name = "Back",
		Size = UDim2.fromOffset(150, 66),
		Position = UDim2.new(0.5, 0, 0, 200),
		Anchor = Vector2.new(0.5, 0),
		Color = C.LockedSlate,
		Text = "BACK",
		TextSize = 18,
		ZIndex = 3,
	})
	back.Button.Activated:Connect(function()
		showReview(false)
	end)
end

function CustomerModeUI.Init(rootGui: ScreenGui)
	local holder, face = UITheme.Panel(rootGui, {
		Name = "CustomerModePanel",
		Size = UDim2.fromOffset(PANEL_W, PANEL_H),
		Position = UDim2.new(0.5, 0, 1, -10),
		Anchor = Vector2.new(0.5, 1),
		Color = C.WarmCream,
		LipColor = C.CreamShade,
		Radius = 16,
		ZIndex = 10,
	})
	holder.Visible = false
	panel = holder
	panelScale = Instance.new("UIScale")
	panelScale.Parent = holder

	local _, header = UITheme.Panel(face, {
		Name = "Header",
		Size = UDim2.new(1, -116, 0, 62),
		Position = UDim2.fromOffset(10, 8),
		GoldTrim = true,
		ZIndex = 3,
	})
	UITheme.Text(header, {
		Size = UDim2.new(1, -16, 1, -14),
		Position = UDim2.fromOffset(8, 7),
		Display = true,
		Color = C.ImperialGold,
		TextSize = 19,
		Scaled = true,
		Text = "CUSTOMER MODE",
	})

	body = UITheme.Frame(face, "Body", UDim2.fromScale(1, 1), nil, nil, 3)
	reviewFrame = UITheme.Frame(face, "Review", UDim2.fromScale(1, 1), nil, nil, 3)
	reviewFrame.Visible = false

	-- EXIT lives in the header so neither gameplay nor the review can ever cover it.
	local exit = UITheme.Button(face, {
		Name = "ExitCustomerBtn",
		Size = UDim2.fromOffset(92, 64),
		Position = UDim2.new(1, -10, 0, 7),
		Anchor = Vector2.new(1, 0),
		Color = Color3.fromHex("D93B2B"),
		LipColor = C.DeepRed,
		Text = "EXIT",
		TextSize = 22,
		Outline = 2,
		ZIndex = 8,
	})
	exit.Button.Activated:Connect(function()
		showReview(false)
		send(Remotes.Events.RequestExitCustomerMode)
	end)

	buildBody()
	buildReview()
	buildEdges(rootGui)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		panelScale.Scale = math.min(1, (layout.Width - 16) / PANEL_W, (layout.Height - 12) / PANEL_H)
	end)

	Remotes.GetEvent(Remotes.Events.CustomerModeState).OnClientEvent:Connect(function(st: any)
		local active = st ~= nil and st.Active == true
		if not active then
			setActive(false)
			return
		end
		if type(st.Phase) == "number" then
			dipPhase = st.Phase % 1.0
		end
		heatTarget = math.clamp(st.HeatPercent or 0, 0, 100)
		setActive(true)

		local streak: number = st.CurrentStreak or 0
		heatText.Text = string.format("Spice Heat: %d%%", math.floor(heatTarget))
		if streak > lastStreak then
			streakText.Text = string.format("PERFECT! x%d", streak)
			if not UITheme.IsLowFX() then
				streakScale.Scale = 1.3
				UITheme.Tween(streakScale, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
			end
		else
			streakText.Text = string.format("Streak: %d", streak)
		end
		lastStreak = streak
		dipsText.Text = if type(st.DipsRemaining) == "number" then string.format("Dips left: %d", st.DipsRemaining) else ""
	end)
end

return CustomerModeUI
