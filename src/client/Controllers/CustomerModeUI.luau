--!strict
-- Decoupled Playable Customer Mode UI (GDD Fig 6.4):
-- "7-Up, 8-Down" circular timing gauge, Spice Tolerance Meter + Sour Plum Juice / Ice Jelly cool-downs,
-- and 1-5 Star Peer Review popup.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

local CustomerModeUI = {}

local panel: Frame
local heatFill: Frame
local heatText: TextLabel
local streakText: TextLabel
local ringCursor: Frame
local reviewFrame: Frame

local isActive = false
local dipPhase = 0 -- 0..1 circular timing sweep; Perfect Golden Zone is 0.68..0.84

local function decorate(g: GuiObject, r: number, t: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r)
	c.Parent = g
	local s = Instance.new("UIStroke")
	s.Color = Color3.fromHex("1E1514")
	s.Thickness = t
	s.Parent = g
end

function CustomerModeUI.Init(rootGui: ScreenGui)
	panel = Instance.new("Frame")
	panel.Name = "CustomerModePanel"
	panel.Size = UDim2.fromOffset(390, 260)
	panel.Position = UDim2.new(0.5, 0, 1, -18)
	panel.AnchorPoint = Vector2.new(0.5, 1)
	panel.BackgroundColor3 = Color3.fromHex("FFF8EE")
	panel.Visible = false
	panel.Parent = rootGui
	decorate(panel, 16, 4)

	local header = Instance.new("TextLabel")
	header.Size = UDim2.new(1, -60, 0, 44)
	header.BackgroundColor3 = Color3.fromHex("8B1E14")
	header.Font = Enum.Font.GothamBlack
	header.TextColor3 = Color3.fromHex("F5B841")
	header.TextSize = 15
	header.Text = "CUSTOMER MODE — 7-UP, 8-DOWN"
	header.Parent = panel
	decorate(header, 12, 2)

	-- High #4 Fix: Explicit Exit button (>= 52px touch target) so player can ALWAYS leave Customer Mode
	local exitBtn = Instance.new("TextButton")
	exitBtn.Name = "ExitCustomerBtn"
	exitBtn.Size = UDim2.fromOffset(56, 44)
	exitBtn.Position = UDim2.new(1, -56, 0, 0)
	exitBtn.BackgroundColor3 = Color3.fromHex("D93B2B")
	exitBtn.Font = Enum.Font.GothamBlack
	exitBtn.TextColor3 = Color3.fromHex("FFF8EE")
	exitBtn.TextSize = 14
	exitBtn.Text = "EXIT"
	exitBtn.Parent = panel
	decorate(exitBtn, 10, 2)
	exitBtn.Activated:Connect(function()
		reviewFrame.Visible = false
		Remotes.GetEvent(Remotes.Events.RequestExitCustomerMode):FireServer()
	end)

	-- Timing Bar / 7-Up 8-Down Golden Zone
	local track = Instance.new("Frame")
	track.Size = UDim2.new(1, -32, 0, 28)
	track.Position = UDim2.fromOffset(16, 56)
	track.BackgroundColor3 = Color3.fromHex("3A2B2A")
	track.Parent = panel
	decorate(track, 10, 2)

	local goldenZone = Instance.new("Frame")
	goldenZone.Size = UDim2.fromScale(0.16, 1)
	goldenZone.Position = UDim2.fromScale(0.68, 0)
	goldenZone.BackgroundColor3 = Color3.fromHex("4EE44E")
	goldenZone.Parent = track

	ringCursor = Instance.new("Frame")
	ringCursor.Size = UDim2.new(0, 10, 1, 6)
	ringCursor.Position = UDim2.new(0, 0, 0.5, 0)
	ringCursor.AnchorPoint = Vector2.new(0.5, 0.5)
	ringCursor.BackgroundColor3 = Color3.fromHex("F5B841")
	ringCursor.Parent = track
	decorate(ringCursor, 4, 2)

	-- Dip / Lift Touch-Friendly Button (>= 52px) — server evaluates timing directly
	local dipBtn = Instance.new("TextButton")
	dipBtn.Size = UDim2.fromOffset(170, 54)
	dipBtn.Position = UDim2.fromOffset(16, 94)
	dipBtn.BackgroundColor3 = Color3.fromHex("4EE44E")
	dipBtn.Font = Enum.Font.GothamBlack
	dipBtn.TextColor3 = Color3.fromHex("1E1514")
	dipBtn.TextSize = 16
	dipBtn.Text = "DIP / LIFT!"
	dipBtn.Parent = panel
	decorate(dipBtn, 12, 3)

	dipBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestCustomerDipResult):FireServer()
	end)

	-- Spice Tolerance Meter Bar
	local heatBg = Instance.new("Frame")
	heatBg.Size = UDim2.fromOffset(176, 22)
	heatBg.Position = UDim2.fromOffset(198, 96)
	heatBg.BackgroundColor3 = Color3.fromHex("3A2B2A")
	heatBg.Parent = panel
	decorate(heatBg, 8, 2)

	heatFill = Instance.new("Frame")
	heatFill.Size = UDim2.fromScale(0.15, 1)
	heatFill.BackgroundColor3 = Color3.fromHex("E5422B")
	heatFill.Parent = heatBg
	decorate(heatFill, 8, 1)

	heatText = Instance.new("TextLabel")
	heatText.Size = UDim2.fromOffset(176, 20)
	heatText.Position = UDim2.fromOffset(198, 120)
	heatText.BackgroundTransparency = 1
	heatText.Font = Enum.Font.GothamBold
	heatText.TextColor3 = Color3.fromHex("8B1E14")
	heatText.TextSize = 13
	heatText.Text = "Spice Heat: 15%"
	heatText.Parent = panel

	streakText = Instance.new("TextLabel")
	streakText.Size = UDim2.fromOffset(176, 20)
	streakText.Position = UDim2.fromOffset(198, 138)
	streakText.BackgroundTransparency = 1
	streakText.Font = Enum.Font.GothamBlack
	streakText.TextColor3 = Color3.fromHex("1E1514")
	streakText.TextSize = 13
	streakText.Text = "Streak: 0"
	streakText.Parent = panel

	-- Cool-Down Drinks (Sour Plum Juice -40%, Ice Jelly -60%)
	local plumBtn = Instance.new("TextButton")
	plumBtn.Size = UDim2.fromOffset(114, 54)
	plumBtn.Position = UDim2.fromOffset(16, 166)
	plumBtn.BackgroundColor3 = Color3.fromHex("9446C9")
	plumBtn.Font = Enum.Font.GothamBlack
	plumBtn.TextColor3 = Color3.fromHex("FFF8EE")
	plumBtn.TextSize = 12
	plumBtn.Text = "Plum Juice\n-40% ($25)"
	plumBtn.Parent = panel
	decorate(plumBtn, 10, 2)
	plumBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestCustomerCoolDown):FireServer("SourPlumJuice")
	end)

	local jellyBtn = Instance.new("TextButton")
	jellyBtn.Size = UDim2.fromOffset(114, 54)
	jellyBtn.Position = UDim2.fromOffset(138, 166)
	jellyBtn.BackgroundColor3 = Color3.fromHex("3FD8F5")
	jellyBtn.Font = Enum.Font.GothamBlack
	jellyBtn.TextColor3 = Color3.fromHex("1E1514")
	jellyBtn.TextSize = 12
	jellyBtn.Text = "Ice Jelly\n-60% ($35)"
	jellyBtn.Parent = panel
	decorate(jellyBtn, 10, 2)
	jellyBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestCustomerCoolDown):FireServer("IceJelly")
	end)

	local reviewBtn = Instance.new("TextButton")
	reviewBtn.Size = UDim2.fromOffset(114, 54)
	reviewBtn.Position = UDim2.fromOffset(260, 166)
	reviewBtn.BackgroundColor3 = Color3.fromHex("F5B841")
	reviewBtn.Font = Enum.Font.GothamBlack
	reviewBtn.TextColor3 = Color3.fromHex("1E1514")
	reviewBtn.TextSize = 13
	reviewBtn.Text = "Leave Review\n& Exit"
	reviewBtn.Parent = panel
	decorate(reviewBtn, 10, 2)
	reviewBtn.Activated:Connect(function()
		reviewFrame.Visible = true
	end)

	-- 1-5 Star Peer Review Modal
	reviewFrame = Instance.new("Frame")
	reviewFrame.Size = UDim2.fromOffset(340, 140)
	reviewFrame.Position = UDim2.fromScale(0.5, 0.42)
	reviewFrame.AnchorPoint = Vector2.new(0.5, 0.5)
	reviewFrame.BackgroundColor3 = Color3.fromHex("FFF8EE")
	reviewFrame.Visible = false
	reviewFrame.Parent = rootGui
	decorate(reviewFrame, 16, 4)

	local rTitle = Instance.new("TextLabel")
	rTitle.Size = UDim2.new(1, 0, 0, 42)
	rTitle.BackgroundColor3 = Color3.fromHex("8B1E14")
	rTitle.Font = Enum.Font.GothamBlack
	rTitle.TextColor3 = Color3.fromHex("F5B841")
	rTitle.TextSize = 16
	rTitle.Text = "RATE THIS RESTAURANT (1-5 ★)"
	rTitle.Parent = reviewFrame
	decorate(rTitle, 12, 2)

	for star = 1, 5 do
		local sb = Instance.new("TextButton")
		sb.Size = UDim2.fromOffset(56, 56) -- >= 52px mobile touch target
		sb.Position = UDim2.fromOffset(14 + (star - 1) * 63, 62)
		sb.BackgroundColor3 = Color3.fromHex("F5B841")
		sb.Font = Enum.Font.GothamBlack
		sb.TextColor3 = Color3.fromHex("1E1514")
		sb.TextSize = 18
		sb.Text = tostring(star) .. "★"
		sb.Parent = reviewFrame
		decorate(sb, 12, 2)
		sb.Activated:Connect(function()
			reviewFrame.Visible = false
			Remotes.GetEvent(Remotes.Events.RequestSubmitPeerReview):FireServer(star)
		end)
	end

	-- Sync state & authoritative phase from CustomerModeService
	Remotes.GetEvent(Remotes.Events.CustomerModeState).OnClientEvent:Connect(function(st: any)
		isActive = st and st.Active == true
		panel.Visible = isActive
		if not isActive then
			reviewFrame.Visible = false
			return
		end
		if type(st.Phase) == "number" then
			dipPhase = st.Phase % 1.0
		end
		local pct = math.clamp(st.HeatPercent or 0, 0, 100)
		heatFill.Size = UDim2.fromScale(pct / 100, 1)
		heatText.Text = string.format("Spice Heat: %d%%", math.floor(pct))
		streakText.Text = string.format("Streak: %d", st.CurrentStreak or 0)
	end)

	-- Smooth client-side timing cursor sweep synchronized to server CycleSpeed (0.55)
	RunService.RenderStepped:Connect(function(dt: number)
		if not isActive then
			return
		end
		dipPhase = (dipPhase + dt * 0.55) % 1.0
		ringCursor.Position = UDim2.new(dipPhase, 0, 0.5, 0)
	end)
end

return CustomerModeUI
