--!strict
-- EXP-02 A/B Onboarding Tutorial Controller (Simple 3-Step vs SuperSimple 1-Step Instant 5->1 Merge)
-- Strictly NEVER teaches manual hot pot chores (per Zero-Stall AFK spec).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local TutorialController = {}

local banner: Frame
local bannerScale: UIScale
local stepLabel: TextLabel
local restPosition = UDim2.new(0.5, 0, 1, -18)

local function send(step: string)
	Remotes.GetEvent(Remotes.Events.RequestTutorialStep):FireServer(step)
end

local function show(text: string)
	local changed = stepLabel.Text ~= text
	stepLabel.Text = text
	if not banner.Visible then
		banner.Visible = true
		banner.Position = restPosition + UDim2.fromOffset(0, 140)
		UITheme.Tween(banner, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = restPosition })
	elseif changed and not UITheme.IsLowFX() then
		bannerScale.Scale = 1.06
		UITheme.Tween(bannerScale, 0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
	end
end

function TutorialController.Init(rootGui: ScreenGui)
	local holder, face = UITheme.Panel(rootGui, {
		Name = "OnboardingBanner",
		Size = UDim2.fromOffset(440, 78),
		Position = restPosition,
		Anchor = Vector2.new(0.5, 1),
		GoldTrim = true,
		ZIndex = 8,
	})
	holder.Visible = false
	banner = holder
	bannerScale = Instance.new("UIScale")
	bannerScale.Parent = holder

	stepLabel = UITheme.Text(face, {
		Size = UDim2.new(1, -112, 1, -14),
		Position = UDim2.fromOffset(14, 7),
		Display = true,
		Color = C.WarmCream,
		XAlign = Enum.TextXAlignment.Left,
		Wrapped = true,
		Scaled = true,
		TextSize = 16,
	})

	local skip = UITheme.Button(face, {
		Name = "Skip",
		Size = UDim2.fromOffset(84, 64),
		Position = UDim2.new(1, -7, 0.5, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		Text = "Skip",
		TextColor = C.Charcoal,
		TextSize = 18,
		ZIndex = 3,
	})
	skip.Button.Activated:Connect(function()
		banner.Visible = false
		send("Skip")
	end)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		-- Portrait phones: lift above the bottom-right controls.
		restPosition = UDim2.new(0.5, 0, 1, if layout.Narrow then -124 else -18)
		banner.Size = UDim2.fromOffset(math.min(440, layout.Width - 24), 78)
		banner.Position = restPosition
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

	if (profile.Suppliers[2] or 0) >= 1 and (isSuperSimple or profile.UnlockedPads["z1a_starter_hall"]) then
		send("Complete")
		banner.Visible = false
	elseif isSuperSimple then
		-- EXP-02 Variant B (~10s, 1 step): 4 Walkers active -> step on $0 pad for 5th -> instant 5->1 Bicycle!
		show("Quick Start: Step on the FREE ($0) Lv 1 Walker Pad to trigger an instant 5→1 Bicycle Merge!")
	elseif not profile.UnlockedPads["z1a_starter_hall"] then
		-- EXP-02 Variant A (~30s, 3 steps): Starter Pad -> Collect Cashier -> First 5->1 Merge
		show("Step 1/3: Step on the glowing Green Entrance Pad to open your Hot Pot Hall!")
	elseif (profile.PendingCashAtCashier or 0) > 0 then
		show("Step 2/3: Walk over the glowing Green Collect Cash Pad behind the Level 1 Cashier!")
	else
		show("Step 3/3: Hire 5 Lv 1 Walkers at the Rear Dock Pad to trigger your first automatic 5→1 Merge!")
	end
end

return TutorialController
