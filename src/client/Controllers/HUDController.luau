--!strict
-- Minimalist Cross-Play HUD Controller (PC & Mobile Safe Zones — TRAP 10 Compliant)
-- Strict Spec Rules:
--   * NO bottom hotbar. NO Fleet/Staff Merge button or Merge UI.
--   * Top-Left: Cash pill. Top-Right: Star Rating pill + Guests X / Y pill.
--   * Left Vertical Rail: EXACTLY 3 Buttons (Index, Shop, More), AnchorPoint(0, 0.5)
--   * Right upper-middle: Playtime Rewards button. Bottom-Right: contextual Bian Lian Ready!
--   * Top-Center Toast: Auto-Merge 5->1 celebration banner
--   * Welcome Back! Offline Cash Bank modal

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local PlaytimeRewardConfig = require(Shared.Config.PlaytimeRewardConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local HUDController = {}

local cashLabel: TextLabel
local cashScale: UIScale
local rateLabel: TextLabel
local starLabel: TextLabel
local guestLabel: TextLabel
local rewardsLabel: TextLabel
local rewardsBadge: Frame
local badgeLabel: TextLabel
local badgeScale: UIScale
local badgePulse: Tween? = nil
local bianHolder: Frame
local bianBreath: UIScale
local bianHalo: Frame
local bianTweens: { Tween } = {}
local toastFrame: Frame
local toastTitle: TextLabel
local toastSub: TextLabel
local playToastSheen: () -> ()
local offlineModal: UITheme.Modal
local offlineAmountLabel: TextLabel
local offlineTimeLabel: TextLabel

local bianLianReadyAt = 0
local stageUnlocked = false
local toastToken = 0
local toastShownY = 8

-- Rolling cash counter
local shownCash: number? = nil
local targetCash = 0
local cashConnection: RBXScriptConnection? = nil

-- Local playtime estimate so the countdown ticks between server syncs
local playtimeBase = -1
local playtimeSyncedAt = 0
local claimedRewards: { [string]: boolean }? = nil

local function formatCash(n: number): string
	local whole = math.floor(n + 0.5)
	if math.abs(whole) >= 1000000 then
		return EconomyConfig.FormatCash(whole)
	end
	local text = tostring(whole)
	while true do
		local replaced, count = string.gsub(text, "^(-?%d+)(%d%d%d)", "%1,%2")
		text = replaced
		if count == 0 then
			break
		end
	end
	return "$" .. text
end

local function stopCashRoll()
	if cashConnection then
		cashConnection:Disconnect()
		cashConnection = nil
	end
end

local function setCash(value: number, perSec: number)
	local current = shownCash
	if current == nil then
		shownCash = value
		targetCash = value
		cashLabel.Text = formatCash(value)
		return
	end
	if value == targetCash then
		return
	end

	if value - targetCash >= math.max(50, perSec * 15) then
		-- Reversing tweens always return to rest, even if payouts overlap.
		TweenService:Create(cashScale, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, true), { Scale = 1.07 }):Play()
		cashLabel.TextColor3 = Color3.fromHex("C8FFC0")
		UITheme.Tween(cashLabel, 0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { TextColor3 = C.Green })
	end

	targetCash = value
	stopCashRoll()
	local from = current
	local started = os.clock()
	cashConnection = RunService.RenderStepped:Connect(function()
		local alpha = math.min(1, (os.clock() - started) / 0.35)
		local now = from + (value - from) * (1 - (1 - alpha) ^ 2)
		shownCash = now
		cashLabel.Text = formatCash(now)
		if alpha >= 1 then
			stopCashRoll()
		end
	end)
end

local function setBadgePulse(active: boolean)
	local want = active and not UITheme.IsLowFX()
	if want and not badgePulse then
		local tween = TweenService:Create(badgeScale, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.14 })
		tween:Play()
		badgePulse = tween
	elseif not want and badgePulse then
		badgePulse:Cancel()
		badgePulse = nil
		badgeScale.Scale = 1
	end
end

local function refreshRewards()
	if playtimeBase < 0 then
		return
	end
	local played = playtimeBase + (os.clock() - playtimeSyncedAt)
	local claimable = PlaytimeRewardConfig.GetClaimableCount(played, claimedRewards)
	if claimable > 0 then
		rewardsBadge.Visible = true
		badgeLabel.Text = if claimable == 1 then "CLAIM!" else string.format("CLAIM! %d", claimable)
		rewardsLabel.Text = "Rewards"
	else
		rewardsBadge.Visible = false
		local remaining = PlaytimeRewardConfig.GetNextUnlockRemainingSec(played, claimedRewards)
		rewardsLabel.Text = if remaining then PlaytimeRewardConfig.FormatCountdown(remaining) else "Rewards"
	end
	setBadgePulse(claimable > 0)
end

local function stopBianEffects()
	for _, tween in bianTweens do
		tween:Cancel()
	end
	table.clear(bianTweens)
	bianBreath.Scale = 1
end

local function refreshBianLian()
	local visible = stageUnlocked and os.clock() >= bianLianReadyAt
	bianHolder.Visible = visible
	bianHalo.Visible = visible and not UITheme.IsLowFX()

	if not visible or UITheme.IsLowFX() then
		stopBianEffects()
		return
	end
	if #bianTweens > 0 then
		return
	end
	local breathe = TweenService:Create(bianBreath, TweenInfo.new(1.1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.04 })
	table.insert(bianTweens, breathe)
	local gradient = bianHalo:FindFirstChildOfClass("UIGradient")
	if gradient then
		gradient.Rotation = 0
		table.insert(bianTweens, TweenService:Create(gradient, TweenInfo.new(4, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = 360 }))
	end
	for _, tween in bianTweens do
		tween:Play()
	end
end

local function buildPills(rootGui: ScreenGui)
	-- Top-left cash pill with the per-second tag hanging under it
	local cashHolder, cashFace = UITheme.Panel(rootGui, {
		Name = "CashPill",
		Size = UDim2.fromOffset(246, 54),
		Position = UDim2.fromOffset(14, 8),
		ZIndex = 2,
	})
	UITheme.IconSlot(cashFace, UITheme.ResolveIcon("hud_cash"), "🪙", 36, UDim2.new(0, 8, 0.5, 0), Vector2.new(0, 0.5))
	cashLabel = UITheme.Text(cashFace, {
		Name = "Cash",
		Size = UDim2.new(1, -58, 1, -10),
		Position = UDim2.new(0.5, 21, 0.5, 0),
		Anchor = Vector2.new(0.5, 0.5),
		Display = true,
		Color = C.Green,
		TextSize = 28,
		Scaled = true,
		Outline = 2,
		Text = "$0",
	})
	cashScale = Instance.new("UIScale")
	cashScale.Parent = cashLabel

	local rateTag = UITheme.Frame(cashHolder, "RateTag", UDim2.fromOffset(116, 22), UDim2.new(0.5, 0, 1, -8), C.DeepRed, 4)
	rateTag.AnchorPoint = Vector2.new(0.5, 0)
	UITheme.Corner(rateTag, 8)
	UITheme.Stroke(rateTag, 2)
	rateLabel = UITheme.Text(rateTag, { Display = true, Color = C.WarmCream, TextSize = 14, Scaled = true, Text = "+$0/s" })

	-- Top-right guests + star rating
	local guestHolder, guestFace = UITheme.Panel(rootGui, {
		Name = "GuestsPill",
		Size = UDim2.fromOffset(148, 54),
		Position = UDim2.new(1, -14, 0, 8),
		Anchor = Vector2.new(1, 0),
		ZIndex = 2,
	})
	UITheme.IconSlot(guestFace, UITheme.ResolveIcon("hud_guests"), "👥", 30, UDim2.new(0, 10, 0.5, 0), Vector2.new(0, 0.5))
	guestLabel = UITheme.Text(guestFace, {
		Size = UDim2.new(1, -52, 1, -12),
		Position = UDim2.fromOffset(46, 6),
		Display = true,
		Color = C.WarmCream,
		TextSize = 22,
		Scaled = true,
		Outline = 1.5,
		Text = "0 / 4",
	})

	local starHolder, starFace = UITheme.Panel(rootGui, {
		Name = "StarPill",
		Size = UDim2.fromOffset(112, 54),
		Position = UDim2.new(1, -172, 0, 8),
		Anchor = Vector2.new(1, 0),
		ZIndex = 2,
	})
	UITheme.IconSlot(starFace, UITheme.ResolveIcon("hud_star"), "⭐", 30, UDim2.new(0, 10, 0.5, 0), Vector2.new(0, 0.5))
	starLabel = UITheme.Text(starFace, {
		Size = UDim2.new(1, -52, 1, -12),
		Position = UDim2.fromOffset(46, 6),
		Display = true,
		Color = C.WarmCream,
		TextSize = 22,
		Scaled = true,
		Outline = 1.5,
		Text = "3.0",
	})

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		-- Portrait phones have no room for both right pills beside the cash pill.
		cashHolder.Size = UDim2.fromOffset(if layout.Narrow then 206 else 246, 54)
		starHolder.Position = if layout.Narrow then UDim2.new(1, -14, 0, 70) else UDim2.new(1, -172, 0, 8)
		starHolder.Size = UDim2.fromOffset(if layout.Narrow then guestHolder.Size.X.Offset else 112, 54)
	end)
end

local function buildRail(rootGui: ScreenGui, onNavClick: (string) -> ())
	local rail = UITheme.Frame(rootGui, "LeftNavRail", UDim2.fromOffset(76, 258), UDim2.new(0, 14, 0.44, 0), nil, 2)
	rail.AnchorPoint = Vector2.new(0, 0.5)

	local list = Instance.new("UIListLayout")
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = rail

	local navs = {
		{ Id = "Index", Icon = "nav_index", Glyph = "📖" },
		{ Id = "Shop", Icon = "nav_shop", Glyph = "🧺" },
		{ Id = "More", Icon = "nav_more", Glyph = "⚙️" },
	}
	local buttons: { UITheme.Button3D } = {}
	local icons: { Frame } = {}

	for order, nav in navs do
		local b = UITheme.Button(rail, {
			Name = "Nav_" .. nav.Id,
			Size = UDim2.fromOffset(76, 78),
			LayoutOrder = order,
		})
		b.Label.Text = nav.Id
		b.Label.Size = UDim2.new(1, -8, 0, 20)
		b.Label.Position = UDim2.new(0, 4, 1, -22)
		b.Label.TextColor3 = C.WarmCream
		local icon = UITheme.IconSlot(b.Face, UITheme.ResolveIcon(nav.Icon), nav.Glyph, 40, UDim2.new(0.5, 0, 0, 6), Vector2.new(0.5, 0))
		table.insert(buttons, b)
		table.insert(icons, icon)

		b.Button.Activated:Connect(function()
			onNavClick(nav.Id)
		end)
	end

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		local compact = layout.Compact
		local width = if compact then 68 else 76
		local height = if compact then UITheme.MIN_TOUCH else 78
		local gap = if compact then 4 else 12
		local total = height * 3 + gap * 2
		list.Padding = UDim.new(0, gap)
		rail.Size = UDim2.fromOffset(width, total)
		-- Short phones: sit just under the cash pill so the thumbstick stays clear.
		rail.Position = if compact then UDim2.fromOffset(14, 80 + total / 2) else UDim2.new(0, 14, 0.44, 0)
		for i, b in buttons do
			b.Holder.Size = UDim2.fromOffset(width, height)
			b.Label.TextSize = if compact then 14 else 17
			local iconSize = if compact then 30 else 40
			icons[i].Size = UDim2.fromOffset(iconSize, iconSize)
			icons[i].Position = UDim2.new(0.5, 0, 0, if compact then 3 else 6)
		end
	end)
end

local function buildRewardsButton(rootGui: ScreenGui, onNavClick: (string) -> ())
	local b = UITheme.Button(rootGui, {
		Name = "RightRewardsBtn",
		Size = UDim2.fromOffset(76, 82),
		Position = UDim2.new(1, -14, 0.33, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		Radius = 16,
		ZIndex = 3,
	})
	UITheme.IconSlot(b.Face, UITheme.ResolveIcon("hud_rewards"), "🎁", 46, UDim2.new(0.5, 0, 0, 5), Vector2.new(0.5, 0))
	rewardsLabel = b.Label
	rewardsLabel.Size = UDim2.new(1, -6, 0, 20)
	rewardsLabel.Position = UDim2.new(0, 3, 1, -23)
	rewardsLabel.TextColor3 = C.DeepRed
	rewardsLabel.Text = "Rewards"

	rewardsBadge = UITheme.Frame(b.Face, "ClaimBadge", UDim2.fromOffset(76, 24), UDim2.new(0.5, 0, 0, -2), C.Green, 5)
	rewardsBadge.AnchorPoint = Vector2.new(0.5, 0.5)
	rewardsBadge.Visible = false
	UITheme.Corner(rewardsBadge, -1)
	UITheme.Stroke(rewardsBadge, 2)
	badgeLabel = UITheme.Text(rewardsBadge, { Display = true, TextSize = 13, Scaled = true, Text = "CLAIM!" })
	badgeScale = Instance.new("UIScale")
	badgeScale.Parent = rewardsBadge

	b.Button.Activated:Connect(function()
		onNavClick("Rewards")
	end)
end

local function buildBianLian(rootGui: ScreenGui)
	bianHolder = UITheme.Frame(rootGui, "BianLianContext", UDim2.fromOffset(104, 104), nil, nil, 3)
	bianHolder.AnchorPoint = Vector2.new(1, 1)
	bianHolder.Visible = false

	bianHalo = UITheme.Frame(bianHolder, "Halo", UDim2.fromScale(1.28, 1.28), UDim2.fromScale(0.5, 0.5), C.ImperialGold, 0)
	bianHalo.AnchorPoint = Vector2.new(0.5, 0.5)
	UITheme.Corner(bianHalo, -1)
	local gradient = Instance.new("UIGradient")
	gradient.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(0.5, 1),
		NumberSequenceKeypoint.new(1, 0.35),
	})
	gradient.Parent = bianHalo

	local breath = UITheme.Frame(bianHolder, "Breath", UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5), nil, 1)
	breath.AnchorPoint = Vector2.new(0.5, 0.5)
	bianBreath = Instance.new("UIScale")
	bianBreath.Parent = breath

	local b = UITheme.Button(breath, {
		Name = "BianLianContextBtn",
		Size = UDim2.fromScale(1, 1),
		Radius = -1,
		GoldTrim = true,
	})
	UITheme.IconSlot(b.Face, UITheme.ResolveIcon("hud_bian_lian"), "🎭", 48, UDim2.new(0.5, 0, 0.42, 0), Vector2.new(0.5, 0.5))

	local ribbon = UITheme.Frame(b.Face, "Ribbon", UDim2.new(1.3, 0, 0, 24), UDim2.new(0.5, 0, 1, -10), C.DeepRed, 5)
	ribbon.AnchorPoint = Vector2.new(0.5, 0.5)
	UITheme.Corner(ribbon, 8)
	UITheme.Stroke(ribbon, 2, C.ImperialGold)
	b.Label.Parent = ribbon
	b.Label.Size = UDim2.new(1, -8, 1, -4)
	b.Label.Position = UDim2.fromOffset(4, 2)
	b.Label.TextColor3 = C.ImperialGold
	b.Label.TextSize = 14
	b.Label.Text = "Bian Lian Ready!"

	b.Button.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestStartBianLian):FireServer()
		-- Short debounce; the server's BianLianState sets the real cooldown.
		-- If the server rejects (too far away), the button simply comes back.
		bianLianReadyAt = os.clock() + 2
		refreshBianLian()
		task.delay(2.1, refreshBianLian)
	end)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		bianHolder.Size = UDim2.fromOffset(layout.BianLianSize, layout.BianLianSize)
		bianHolder.Position = UDim2.new(1, -layout.BianLianOffset.X, 1, -layout.BianLianOffset.Y)
	end)
end

local function buildToast(rootGui: ScreenGui)
	local holder, face = UITheme.Panel(rootGui, {
		Name = "AutoMergeToast",
		Size = UDim2.fromOffset(390, 76),
		Position = UDim2.new(0.5, 0, 0, -100),
		Anchor = Vector2.new(0.5, 0),
		GoldTrim = true,
		ZIndex = 30,
	})
	holder.Visible = false
	toastFrame = holder
	toastTitle = UITheme.Text(face, {
		Size = UDim2.new(1, -20, 0, 34),
		Position = UDim2.fromOffset(10, 6),
		Display = true,
		Color = C.ImperialGold,
		TextSize = 24,
		Scaled = true,
		Outline = 2,
		Text = "AUTO-MERGE 5→1!",
	})
	toastSub = UITheme.Text(face, {
		Size = UDim2.new(1, -20, 0, 24),
		Position = UDim2.fromOffset(10, 40),
		Color = C.WarmCream,
		TextSize = 17,
		Scaled = true,
	})
	playToastSheen = UITheme.CreateSheen(face, 14)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		toastShownY = if layout.Narrow then 134 else 8
		holder.Size = UDim2.fromOffset(math.min(390, layout.Width - 20), 76)
		if holder.Visible then
			holder.Position = UDim2.new(0.5, 0, 0, toastShownY)
		end
	end)
end

local function buildOfflineModal(rootGui: ScreenGui)
	offlineModal = UITheme.CreateModal(rootGui, "OfflineCashModal", Vector2.new(380, 270), 45, nil)
	local panel = offlineModal.Panel

	local _, ribbon = UITheme.Panel(panel, {
		Name = "Ribbon",
		Size = UDim2.new(1, -28, 0, 56),
		Position = UDim2.new(0.5, 0, 0, 10),
		Anchor = Vector2.new(0.5, 0),
		GoldTrim = true,
	})
	UITheme.Text(ribbon, { Display = true, Color = C.WarmCream, TextSize = 24, Scaled = true, Outline = 2, Text = "WELCOME BACK!" })

	UITheme.IconSlot(panel, UITheme.ResolveIcon("hud_offline_clock"), "💰", 78, UDim2.fromOffset(20, 80), nil)
	offlineAmountLabel = UITheme.Text(panel, {
		Size = UDim2.new(1, -128, 0, 50),
		Position = UDim2.fromOffset(110, 82),
		Display = true,
		Color = C.Green,
		TextSize = 40,
		Scaled = true,
		Outline = 2.5,
		Text = "+$0",
	})
	offlineTimeLabel = UITheme.Text(panel, {
		Size = UDim2.new(1, -128, 0, 36),
		Position = UDim2.fromOffset(110, 132),
		Color = C.Charcoal,
		TextSize = 16,
		Wrapped = true,
		Scaled = true,
		Text = "EARNED WHILE AWAY",
	})

	local claim = UITheme.Button(panel, {
		Name = "ClaimCash",
		Size = UDim2.fromOffset(240, 68),
		Position = UDim2.new(0.5, 0, 1, -12),
		Anchor = Vector2.new(0.5, 1),
		Color = C.Green,
		LipColor = C.DeepGreen,
		Text = "CLAIM CASH",
		TextColor = C.WarmCream,
		TextSize = 24,
		Outline = 2,
	})
	claim.Button.Activated:Connect(function()
		if not offlineModal.IsOpen() then
			return
		end
		offlineModal.Close()
		Remotes.GetEvent(Remotes.Events.RequestClaimOfflineBank):FireServer()
	end)

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		offlineModal.SetSize(Vector2.new(math.min(380, layout.Width - 24), 270))
	end)
end

function HUDController.Init(rootGui: ScreenGui, onNavClick: (string) -> ())
	buildPills(rootGui)
	buildRail(rootGui, onNavClick)
	buildRewardsButton(rootGui, onNavClick)
	buildBianLian(rootGui)
	buildToast(rootGui)
	buildOfflineModal(rootGui)

	UITheme.OnLowFXChanged(function()
		refreshBianLian()
		refreshRewards()
	end)

	task.spawn(function()
		while rootGui.Parent do
			task.wait(1)
			refreshRewards()
		end
	end)

	Remotes.GetEvent(Remotes.Events.AutoMergeToast).OnClientEvent:Connect(function(payload: any)
		HUDController.ShowAutoMergeToast(payload)
	end)

	Remotes.GetEvent(Remotes.Events.OfflineBankReady).OnClientEvent:Connect(function(summary: any)
		HUDController.ShowOfflineModal(summary)
	end)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(info: any)
		if info.OwnerUserId == Players.LocalPlayer.UserId then
			local cooldown: number = info.CooldownSec or EconomyConfig.BIAN_LIAN_COOLDOWN_SEC
			bianLianReadyAt = os.clock() + cooldown
			refreshBianLian()
			task.delay(cooldown + 0.05, refreshBianLian)
		end
	end)
end

function HUDController.UpdateProfile(profile: any, guestsSeated: number?, guestsCap: number?)
	local perSec = math.floor((profile.RollingCashPerMin or 0) / 60 + 0.5)
	setCash(profile.Cash or 0, perSec)
	rateLabel.Text = string.format("+%s/s", EconomyConfig.FormatCash(perSec))
	starLabel.Text = string.format("%.1f", profile.StarRating or 3.0)
	if guestsSeated ~= nil and guestsCap ~= nil then
		guestLabel.Text = string.format("%d / %d", guestsSeated, math.max(4, guestsCap))
	end

	stageUnlocked = profile.UnlockedPads ~= nil and profile.UnlockedPads["z1b_bian_lian_stage"] == true
	refreshBianLian()

	-- Guest-count updates replay the same profile, so only re-anchor on a new value.
	local played: number = profile.PlaytimeTodaySec or 0
	if played ~= playtimeBase then
		playtimeBase = played
		playtimeSyncedAt = os.clock()
	end
	claimedRewards = profile.ClaimedPlaytimeRewards
	refreshRewards()
end

function HUDController.ShowAutoMergeToast(payload: any)
	if type(payload) ~= "table" then
		return
	end
	toastTitle.Text = "AUTO-MERGE 5→1!"
	toastSub.Text = string.format("✨ Lv %d %s Unlocked! ✨", payload.ToTier or 2, tostring(payload.UnitName or "New Unit"))

	-- A newer merge owns the banner; older hide timers are ignored.
	toastToken += 1
	local token = toastToken
	toastFrame.Visible = true
	toastFrame.Position = UDim2.new(0.5, 0, 0, -100)
	UITheme.Tween(toastFrame, 0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = UDim2.new(0.5, 0, 0, toastShownY) })
	task.delay(0.3, function()
		if token == toastToken then
			playToastSheen()
		end
	end)

	task.delay(0.32 + 3.4, function()
		if token ~= toastToken then
			return
		end
		UITheme.Tween(toastFrame, 0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { Position = UDim2.new(0.5, 0, 0, -100) })
		task.delay(0.3, function()
			if token == toastToken then
				toastFrame.Visible = false
			end
		end)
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
		then string.format("EARNED WHILE AWAY (%dh %dm)", hrs, remMins)
		else string.format("EARNED WHILE AWAY (%dm)", remMins)
	offlineAmountLabel.Text = "+" .. EconomyConfig.FormatCash(summary.EarnedCash)
	offlineModal.Open()
end

return HUDController
