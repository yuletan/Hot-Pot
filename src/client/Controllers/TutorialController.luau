--!strict
-- EXP-02 A/B Onboarding Tutorial Controller (Simple 3-Step vs SuperSimple 1-Step Instant 5->1 Merge)
-- Strictly NEVER teaches manual hot pot chores (per Zero-Stall AFK spec).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

local TutorialController = {}

local banner: Frame
local stepLabel: TextLabel

function TutorialController.Init(rootGui: ScreenGui)
	banner = Instance.new("Frame")
	banner.Name = "OnboardingBanner"
	banner.Size = UDim2.fromOffset(420, 62)
	banner.Position = UDim2.new(0.5, 0, 1, -18)
	banner.AnchorPoint = Vector2.new(0.5, 1)
	banner.BackgroundColor3 = Color3.fromHex("8B1E14")
	banner.Visible = false
	banner.Parent = rootGui

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 14)
	corner.Parent = banner

	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.fromHex("F5B841")
	stroke.Thickness = 3
	stroke.Parent = banner

	stepLabel = Instance.new("TextLabel")
	stepLabel.Size = UDim2.new(1, -92, 1, 0)
	stepLabel.Position = UDim2.fromOffset(14, 0)
	stepLabel.BackgroundTransparency = 1
	stepLabel.Font = Enum.Font.GothamBlack
	stepLabel.TextColor3 = Color3.fromHex("FFF8EE")
	stepLabel.TextXAlignment = Enum.TextXAlignment.Left
	stepLabel.TextWrapped = true
	stepLabel.TextSize = 14
	stepLabel.Parent = banner

	local skipBtn = Instance.new("TextButton")
	skipBtn.Size = UDim2.fromOffset(72, 52) -- >= 52px mobile touch target
	skipBtn.Position = UDim2.new(1, -6, 0.5, 0)
	skipBtn.AnchorPoint = Vector2.new(1, 0.5)
	skipBtn.BackgroundColor3 = Color3.fromHex("F5B841")
	skipBtn.Font = Enum.Font.GothamBlack
	skipBtn.TextColor3 = Color3.fromHex("1E1514")
	skipBtn.TextSize = 14
	skipBtn.Text = "Skip"
	skipBtn.Parent = banner

	local sc = Instance.new("UICorner")
	sc.CornerRadius = UDim.new(0, 10)
	sc.Parent = skipBtn

	skipBtn.Activated:Connect(function()
		banner.Visible = false
		Remotes.GetEvent(Remotes.Events.RequestTutorialStep):FireServer("Skip")
	end)
end

function TutorialController.UpdateProfile(profile: any)
	if not banner then
		return
	end
	if profile.TutorialCompleted then
		banner.Visible = false
		return
	end

	local isSuperSimple = profile.Experiments and profile.Experiments["EXP-02_TutorialMode"] == "EXP02_B"
	banner.Visible = true

	if isSuperSimple then
		-- EXP-02 Variant B (~10s, 1 step): 4 Walkers active -> step on $0 pad for 5th -> instant 5->1 Bicycle!
		if (profile.Suppliers[2] or 0) >= 1 then
			Remotes.GetEvent(Remotes.Events.RequestTutorialStep):FireServer("Complete")
			banner.Visible = false
		else
			stepLabel.Text = "Quick Start: Step on the FREE ($0) Lv 1 Walker Pad to trigger an instant 5→1 Bicycle Merge!"
		end
	else
		-- EXP-02 Variant A (~30s, 3 steps): Starter Pad -> Collect Cashier -> First 5->1 Merge
		if not profile.UnlockedPads["z1a_starter_hall"] then
			stepLabel.Text = "Step 1/3: Step on the glowing Green Entrance Pad to open your Hot Pot Hall!"
		elseif (profile.Suppliers[2] or 0) >= 1 then
			Remotes.GetEvent(Remotes.Events.RequestTutorialStep):FireServer("Complete")
			banner.Visible = false
		elseif (profile.PendingCashAtCashier or 0) > 0 then
			stepLabel.Text = "Step 2/3: Walk over the glowing Green Collect Cash Pad behind the Level 1 Cashier!"
		else
			stepLabel.Text = "Step 3/3: Hire 5 Lv 1 Walkers at the Rear Dock Pad to trigger your first automatic 5→1 Merge!"
		end
	end
end

return TutorialController
