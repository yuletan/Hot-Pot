--!strict
-- Minimalist Cross-Play HUD Controller (PC & Mobile Safe Zones — TRAP 10 Compliant)
-- Strict Spec Rules:
--   * NO bottom hotbar. NO Fleet/Staff Merge button or Merge UI.
--   * Top-Left: Cash pill ($42,850 (+$1.2K/s))
--   * Top-Right: Star Rating pill + Guests X/Y pill
--   * Left Vertical Rail: EXACTLY 3 Buttons (Index, Shop, More) >= 56x56px, AnchorPoint(0, 0.5) above left thumbstick
--   * Bottom-Right Contextual Button: Bian Lian Ready! (visible ONLY when unlocked & off cooldown, right-thumb arc)
--   * Top-Center Toast: Auto-Merge 5->1 golden celebration banner (fades automatically)
--   * Welcome Back! Offline Cash Bank modal

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local PlaytimeRewardConfig = require(Shared.Config.PlaytimeRewardConfig)
local Remotes = require(Shared.Net.Remotes)

local FONT_DISPLAY = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)
local FONT_BODY = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.SemiBold)

local PALETTE = {
	LacquerRed = Color3.fromHex("8B1E14"),
	WarmCream = Color3.fromHex("FFF8EE"),
	ImperialGold = Color3.fromHex("F5B841"),
	VibrantGreen = Color3.fromHex("4EE44E"),
	OutlineCharcoal = Color3.fromHex("1E1514"),
}

local HUDController = {}

local screenGui: ScreenGui
local cashLabel: TextLabel
local starLabel: TextLabel
local guestLabel: TextLabel
local rewardsBtn: TextButton
local rewardsTimerLabel: TextLabel
local rewardsBadge: TextLabel
local bianLianBtn: TextButton
local toastFrame: Frame
local toastTitle: TextLabel
local toastSub: TextLabel
local offlineModal: Frame
local offlineAmountLabel: TextLabel
local offlineTimeLabel: TextLabel

local onNavClickCallback: ((string) -> ())? = nil
local bianLianReadyAt = 0
local stageUnlocked = false

local function addStrokeAndCorner(inst: GuiObject, radius: number, strokePx: number, strokeCol: Color3?)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = inst

	local stroke = Instance.new("UIStroke")
	stroke.Color = strokeCol or PALETTE.OutlineCharcoal
	stroke.Thickness = strokePx
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Parent = inst
end

local function makePill(parent: Instance, name: string, size: UDim2, pos: UDim2, anchor: Vector2): (Frame, TextLabel)
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.Size = size
	frame.Position = pos
	frame.AnchorPoint = anchor
	frame.BackgroundColor3 = PALETTE.LacquerRed
	frame.Parent = parent
	addStrokeAndCorner(frame, 14, 3, PALETTE.OutlineCharcoal)

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.GothamBlack
	lbl.TextColor3 = PALETTE.WarmCream
	lbl.TextScaled = true
	lbl.Text = ""
	lbl.Parent = frame

	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 12)
	pad.PaddingRight = UDim.new(0, 12)
	pad.PaddingTop = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 6)
	pad.Parent = lbl

	return frame, lbl
end

function HUDController.Init(rootGui: ScreenGui, onNavClick: (string) -> ())
	screenGui = rootGui
	onNavClickCallback = onNavClick

	-- 1. Top-Left Economy Cash Pill
	local _, cLbl = makePill(screenGui, "CashPill", UDim2.fromOffset(256, 52), UDim2.new(0, 14, 0, 12), Vector2.new(0, 0))
	cashLabel = cLbl
	cashLabel.TextColor3 = PALETTE.VibrantGreen
	cashLabel.Text = "$75 (+$0/s)"

	-- 2. Top-Right Star Rating & Guests Capacity Pills
	local _, gLbl = makePill(screenGui, "GuestsPill", UDim2.fromOffset(146, 52), UDim2.new(1, -14, 0, 12), Vector2.new(1, 0))
	guestLabel = gLbl
	guestLabel.Text = "Guests 0/4"

	local _, sLbl = makePill(screenGui, "StarPill", UDim2.fromOffset(124, 52), UDim2.new(1, -170, 0, 12), Vector2.new(1, 0))
	starLabel = sLbl
	starLabel.TextColor3 = PALETTE.ImperialGold
	starLabel.Text = "★ 3.0"

	-- 3. Left Vertical Rail — EXACTLY 3 Buttons (Index, Shop, More) >= 56px touch targets, above left thumbstick
	local rail = Instance.new("Frame")
	rail.Name = "LeftNavRail"
	rail.Size = UDim2.fromOffset(72, 224)
	rail.Position = UDim2.new(0, 14, 0.44, 0)
	rail.AnchorPoint = Vector2.new(0, 0.5)
	rail.BackgroundTransparency = 1
	rail.Parent = screenGui

	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 12)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.Parent = rail

	for _, nav in ipairs({
		{ Id = "Index", Label = "Index" },
		{ Id = "Shop", Label = "Shop" },
		{ Id = "More", Label = "More" },
	}) do
		local btn = Instance.new("TextButton")
		btn.Name = "Nav_" .. nav.Id
		btn.Size = UDim2.fromOffset(66, 66) -- >= 52x52 mobile touch target standard
		btn.BackgroundColor3 = PALETTE.LacquerRed
		btn.Font = Enum.Font.GothamBlack
		btn.TextColor3 = PALETTE.ImperialGold
		btn.TextSize = 15
		btn.Text = nav.Label
		btn.AutoButtonColor = true
		btn.Parent = rail
		addStrokeAndCorner(btn, 14, 3, PALETTE.OutlineCharcoal)

		btn.Activated:Connect(function()
			if onNavClickCallback then
				onNavClickCallback(nav.Id)
			end
		end)
	end

	-- 3B. Right-Side Playtime Rewards Icon Button (Coins, Speed, 2x Customers 5m, & AFK Time-Skip!)
	rewardsBtn = Instance.new("TextButton")
	rewardsBtn.Name = "RightRewardsBtn"
	rewardsBtn.Size = UDim2.fromOffset(72, 72) -- >= 52x52 mobile touch target
	rewardsBtn.Position = UDim2.new(1, -14, 0.33, 0)
	rewardsBtn.AnchorPoint = Vector2.new(1, 0.5)
	rewardsBtn.BackgroundColor3 = PALETTE.ImperialGold
	rewardsBtn.FontFace = FONT_DISPLAY
	rewardsBtn.TextColor3 = PALETTE.OutlineCharcoal
	rewardsBtn.TextSize = 14
	rewardsBtn.Text = "Rewards"
	rewardsBtn.TextYAlignment = Enum.TextYAlignment.Bottom
	rewardsBtn.Parent = screenGui
	addStrokeAndCorner(rewardsBtn, 16, 3, PALETTE.OutlineCharcoal)

	local rPad = Instance.new("UIPadding")
	rPad.PaddingBottom = UDim.new(0, 6)
	rPad.Parent = rewardsBtn

	rewardsTimerLabel = Instance.new("TextLabel")
	rewardsTimerLabel.Name = "TimerLabel"
	rewardsTimerLabel.Size = UDim2.new(1, -6, 0, 22)
	rewardsTimerLabel.Position = UDim2.fromOffset(3, 6)
	rewardsTimerLabel.BackgroundTransparency = 1
	rewardsTimerLabel.FontFace = FONT_DISPLAY
	rewardsTimerLabel.TextColor3 = PALETTE.LacquerRed
	rewardsTimerLabel.TextSize = 13
	rewardsTimerLabel.Text = "05:00"
	rewardsTimerLabel.Parent = rewardsBtn

	rewardsBadge = Instance.new("TextLabel")
	rewardsBadge.Name = "ClaimBadge"
	rewardsBadge.Size = UDim2.fromOffset(66, 22)
	rewardsBadge.Position = UDim2.new(0.5, 0, 0, -10)
	rewardsBadge.AnchorPoint = Vector2.new(0.5, 0.5)
	rewardsBadge.BackgroundColor3 = PALETTE.VibrantGreen
	rewardsBadge.FontFace = FONT_DISPLAY
	rewardsBadge.TextColor3 = PALETTE.OutlineCharcoal
	rewardsBadge.TextSize = 11
	rewardsBadge.Text = "CLAIM!"
	rewardsBadge.Visible = false
	rewardsBadge.Parent = rewardsBtn
	addStrokeAndCorner(rewardsBadge, 10, 2, PALETTE.OutlineCharcoal)

	rewardsBtn.Activated:Connect(function()
		if onNavClickCallback then
			onNavClickCallback("Rewards")
		end
	end)

	-- 4. Bottom-Right Contextual Bian Lian Show Button (visible ONLY when unlocked & off cooldown, right-thumb arc)
	bianLianBtn = Instance.new("TextButton")
	bianLianBtn.Name = "BianLianContextBtn"
	bianLianBtn.Size = UDim2.fromOffset(186, 62)
	bianLianBtn.Position = UDim2.new(1, -18, 0.78, 0)
	bianLianBtn.AnchorPoint = Vector2.new(1, 0.5)
	bianLianBtn.BackgroundColor3 = PALETTE.ImperialGold
	bianLianBtn.FontFace = FONT_DISPLAY
	bianLianBtn.TextColor3 = PALETTE.OutlineCharcoal
	bianLianBtn.TextSize = 17
	bianLianBtn.Text = "Bian Lian Ready!"
	bianLianBtn.Visible = false
	bianLianBtn.Parent = screenGui
	addStrokeAndCorner(bianLianBtn, 16, 3, PALETTE.OutlineCharcoal)

	bianLianBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestStartBianLian):FireServer()
		bianLianBtn.Visible = false
	end)

	-- 5. Top-Center Auto-Merge 5->1 Celebration Toast (non-intrusive, auto-fades)
	toastFrame = Instance.new("Frame")
	toastFrame.Name = "AutoMergeToast"
	toastFrame.Size = UDim2.fromOffset(390, 66)
	toastFrame.Position = UDim2.new(0.5, 0, 0, 14)
	toastFrame.AnchorPoint = Vector2.new(0.5, 0)
	toastFrame.BackgroundColor3 = PALETTE.LacquerRed
	toastFrame.Visible = false
	toastFrame.Parent = screenGui
	addStrokeAndCorner(toastFrame, 16, 3, PALETTE.ImperialGold)

	toastTitle = Instance.new("TextLabel")
	toastTitle.Size = UDim2.new(1, -16, 0, 28)
	toastTitle.Position = UDim2.fromOffset(8, 6)
	toastTitle.BackgroundTransparency = 1
	toastTitle.FontFace = FONT_DISPLAY
	toastTitle.TextColor3 = PALETTE.ImperialGold
	toastTitle.TextSize = 18
	toastTitle.Text = "AUTO-MERGE 5→1!"
	toastTitle.Parent = toastFrame

	toastSub = Instance.new("TextLabel")
	toastSub.Size = UDim2.new(1, -16, 0, 24)
	toastSub.Position = UDim2.fromOffset(8, 36)
	toastSub.BackgroundTransparency = 1
	toastSub.FontFace = FONT_BODY
	toastSub.TextColor3 = PALETTE.WarmCream
	toastSub.TextSize = 15
	toastSub.Text = ""
	toastSub.Parent = toastFrame

	-- 6. Welcome Back! Offline Cash Bank Modal (GDD Fig 6.3)
	offlineModal = Instance.new("Frame")
	offlineModal.Name = "OfflineCashModal"
	offlineModal.Size = UDim2.fromOffset(360, 230)
	offlineModal.Position = UDim2.fromScale(0.5, 0.5)
	offlineModal.AnchorPoint = Vector2.new(0.5, 0.5)
	offlineModal.BackgroundColor3 = PALETTE.WarmCream
	offlineModal.Visible = false
	offlineModal.Parent = screenGui
	addStrokeAndCorner(offlineModal, 18, 4, PALETTE.OutlineCharcoal)

	local header = Instance.new("TextLabel")
	header.Size = UDim2.new(1, 0, 0, 50)
	header.BackgroundColor3 = PALETTE.LacquerRed
	header.FontFace = FONT_DISPLAY
	header.TextColor3 = PALETTE.ImperialGold
	header.TextSize = 20
	header.Text = "WELCOME BACK! OFFLINE BANK"
	header.Parent = offlineModal
	addStrokeAndCorner(header, 14, 2, PALETTE.OutlineCharcoal)

	offlineTimeLabel = Instance.new("TextLabel")
	offlineTimeLabel.Size = UDim2.new(1, -24, 0, 28)
	offlineTimeLabel.Position = UDim2.fromOffset(12, 62)
	offlineTimeLabel.BackgroundTransparency = 1
	offlineTimeLabel.FontFace = FONT_BODY
	offlineTimeLabel.TextColor3 = PALETTE.OutlineCharcoal
	offlineTimeLabel.TextSize = 15
	offlineTimeLabel.Text = "Earned while away:"
	offlineTimeLabel.Parent = offlineModal

	offlineAmountLabel = Instance.new("TextLabel")
	offlineAmountLabel.Size = UDim2.new(1, -24, 0, 50)
	offlineAmountLabel.Position = UDim2.fromOffset(12, 92)
	offlineAmountLabel.BackgroundTransparency = 1
	offlineAmountLabel.FontFace = FONT_DISPLAY
	offlineAmountLabel.TextColor3 = Color3.fromHex("1E9C33")
	offlineAmountLabel.TextSize = 36
	offlineAmountLabel.Text = "+$0"
	offlineAmountLabel.Parent = offlineModal

	local claimBtn = Instance.new("TextButton")
	claimBtn.Size = UDim2.fromOffset(220, 54) -- >= 52px mobile target
	claimBtn.Position = UDim2.new(0.5, 0, 1, -18)
	claimBtn.AnchorPoint = Vector2.new(0.5, 1)
	claimBtn.BackgroundColor3 = PALETTE.VibrantGreen
	claimBtn.FontFace = FONT_DISPLAY
	claimBtn.TextColor3 = PALETTE.OutlineCharcoal
	claimBtn.TextSize = 18
	claimBtn.Text = "CLAIM CASH"
	claimBtn.Parent = offlineModal
	addStrokeAndCorner(claimBtn, 14, 3, PALETTE.OutlineCharcoal)

	claimBtn.Activated:Connect(function()
		offlineModal.Visible = false
		Remotes.GetEvent(Remotes.Events.RequestClaimOfflineBank):FireServer()
	end)

	-- Listen to Server Toasts, Offline Bank & Bian Lian Cooldowns
	Remotes.GetEvent(Remotes.Events.AutoMergeToast).OnClientEvent:Connect(function(payload: any)
		HUDController.ShowAutoMergeToast(payload)
	end)

	Remotes.GetEvent(Remotes.Events.OfflineBankReady).OnClientEvent:Connect(function(summary: any)
		HUDController.ShowOfflineModal(summary)
	end)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(info: any)
		if info.OwnerUserId == Players.LocalPlayer.UserId then
			bianLianReadyAt = os.clock() + (info.CooldownSec or EconomyConfig.BIAN_LIAN_COOLDOWN_SEC)
			bianLianBtn.Visible = false
			task.delay(info.CooldownSec or EconomyConfig.BIAN_LIAN_COOLDOWN_SEC, function()
				if stageUnlocked and os.clock() >= bianLianReadyAt - 0.1 then
					bianLianBtn.Visible = true
				end
			end)
		end
	end)
end

function HUDController.UpdateProfile(profile: any, guestsSeated: number?, guestsCap: number?)
	local perSec = math.floor((profile.RollingCashPerMin or 0) / 60 + 0.5)
	cashLabel.Text = string.format("%s (+%s/s)", EconomyConfig.FormatCash(profile.Cash or 0), EconomyConfig.FormatCash(perSec))
	starLabel.Text = string.format("★ %.1f", profile.StarRating or 3.0)
	if guestsSeated ~= nil and guestsCap ~= nil then
		guestLabel.Text = string.format("Guests %d/%d", guestsSeated, math.max(4, guestsCap))
	end
	stageUnlocked = profile.UnlockedPads and profile.UnlockedPads["z1b_bian_lian_stage"] == true
	bianLianBtn.Visible = stageUnlocked and (os.clock() >= bianLianReadyAt)

	-- Update Right-Side Playtime Rewards badge & live countdown
	local ptSec = profile.PlaytimeTodaySec or 0
	local claimed = profile.ClaimedPlaytimeRewards
	local claimable = PlaytimeRewardConfig.GetClaimableCount(ptSec, claimed)
	if claimable > 0 then
		rewardsBadge.Visible = true
		rewardsBadge.Text = if claimable == 1 then "CLAIM!" else string.format("CLAIM (%d)", claimable)
		rewardsTimerLabel.Text = "READY!"
	else
		rewardsBadge.Visible = false
		local rem = PlaytimeRewardConfig.GetNextUnlockRemainingSec(ptSec, claimed)
		rewardsTimerLabel.Text = if rem then PlaytimeRewardConfig.FormatCountdown(rem) else "DONE"
	end
end

function HUDController.ShowAutoMergeToast(payload: any)
	if type(payload) ~= "table" then
		return
	end
	toastTitle.Text = string.format("AUTO-MERGE 5→1! Lv %d Unlocked!", payload.ToTier or 2)
	toastSub.Text = tostring(payload.UnitName or "New Unit")
	toastFrame.Visible = true
	toastFrame.Position = UDim2.new(0.5, 0, 0, -70)
	TweenService:Create(toastFrame, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Position = UDim2.new(0.5, 0, 0, 14),
	}):Play()

	task.delay(3.2, function()
		if toastFrame.Visible then
			toastFrame.Visible = false
		end
	end)
end

function HUDController.ShowOfflineModal(summary: any)
	if type(summary) ~= "table" or (summary.EarnedCash or 0) <= 0 then
		return
	end
	local mins = math.floor((summary.AwaySeconds or 0) / 60)
	local hrs = math.floor(mins / 60)
	local remMins = mins % 60
	offlineTimeLabel.Text = if hrs > 0
		then string.format("Earned while away (%dh %dm):", hrs, remMins)
		else string.format("Earned while away (%dm):", remMins)
	offlineAmountLabel.Text = "+" .. EconomyConfig.FormatCash(summary.EarnedCash)
	offlineModal.Visible = true
end

return HUDController
