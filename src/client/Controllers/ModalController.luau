--!strict
-- Minimalist Modals Controller: Food Index (31 Dishes + 5 Pots), Shop (4 Gamepasses ONLY), More/Settings & EXP-06 Nudge

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local FoodConfig = require(Shared.Config.FoodConfig)
local PotConfig = require(Shared.Config.PotConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local GamepassConfig = require(Shared.Config.GamepassConfig)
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
	LockedSlate = Color3.fromHex("3B302F"),
}

local ModalController = {}

local activeModalName: string? = nil
local modalContainer: Frame
local titleLabel: TextLabel
local contentScroll: ScrollingFrame
local tabBar: Frame
local latestProfile: any = nil
local latestLeaderboard: { { DisplayName: string, BestStreak: number } } = {}
local currentIndexTab = "Dishes"

local function styleBox(gui: GuiObject, radius: number, strokePx: number, strokeCol: Color3?)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = gui
	local s = Instance.new("UIStroke")
	s.Color = strokeCol or PALETTE.OutlineCharcoal
	s.Thickness = strokePx
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = gui
end

local function clearContent()
	for _, child in ipairs(contentScroll:GetChildren()) do
		if not child:IsA("UIListLayout") and not child:IsA("UIGridLayout") and not child:IsA("UIPadding") then
			child:Destroy()
		end
	end
end

local function renderIndexModal()
	titleLabel.Text = "FOOD INDEX & MASTERY CODEX"
	tabBar.Visible = true
	clearContent()

	local highestChef = if latestProfile then StaffConfig.GetHighestRoleTier(latestProfile.Staff and latestProfile.Staff.Cook) else 1

	if currentIndexTab == "Dishes" then
		for _, dish in ipairs(FoodConfig.Dishes) do
			local unlocked = dish.ChefLv <= highestChef
			local servings = if latestProfile and latestProfile.FoodMastery then (latestProfile.FoodMastery[dish.Id] or 0) else 0
			local stars, mult, nextReq = EconomyConfig.GetMasteryState(servings)

			local card = Instance.new("Frame")
			card.Size = UDim2.new(1, -16, 0, 68)
			card.BackgroundColor3 = if unlocked then Color3.fromHex("FFFDF8") else PALETTE.LockedSlate
			card.Parent = contentScroll
			styleBox(card, 12, 2, PALETTE.OutlineCharcoal)

			local lbl = Instance.new("TextLabel")
			lbl.Size = UDim2.new(0.68, 0, 1, 0)
			lbl.Position = UDim2.fromOffset(14, 0)
			lbl.BackgroundTransparency = 1
			lbl.Font = Enum.Font.GothamBlack
			lbl.TextXAlignment = Enum.TextXAlignment.Left
			lbl.TextSize = 15
			lbl.TextColor3 = if unlocked then PALETTE.OutlineCharcoal else PALETTE.ImperialGold
			lbl.Text = if unlocked
				then string.format("%s (%s • %s) | %d★ (+%d%%)", dish.Name, dish.Rarity, EconomyConfig.FormatCash(dish.BaseValue), stars, math.floor((mult - 1) * 100 + 0.5))
				else string.format("??? [LOCKED — Unlock at Chef Lv %d]", dish.ChefLv)
			lbl.Parent = card

			local prog = Instance.new("TextLabel")
			prog.Size = UDim2.new(0.28, -12, 1, 0)
			prog.Position = UDim2.new(0.72, 0, 0, 0)
			prog.BackgroundTransparency = 1
			prog.Font = Enum.Font.GothamBold
			prog.TextXAlignment = Enum.TextXAlignment.Right
			prog.TextSize = 13
			prog.TextColor3 = if unlocked then PALETTE.LacquerRed else PALETTE.WarmCream
			prog.Text = if not unlocked
				then "LOCKED"
				elseif nextReq then string.format("%d / %d", servings, nextReq)
				else "5★ MAX!"
			prog.Parent = card
		end
	else
		-- Pots (5/5) Tab
		for tier = 1, 5 do
			local pot = PotConfig.Vessels[tier]
			local card = Instance.new("Frame")
			card.Size = UDim2.new(1, -16, 0, 68)
			card.BackgroundColor3 = Color3.fromHex("FFFDF8")
			card.Parent = contentScroll
			styleBox(card, 12, 2, PALETTE.ImperialGold)

			local lbl = Instance.new("TextLabel")
			lbl.Size = UDim2.new(1, -24, 1, 0)
			lbl.Position = UDim2.fromOffset(12, 0)
			lbl.BackgroundTransparency = 1
			lbl.Font = Enum.Font.GothamBlack
			lbl.TextXAlignment = Enum.TextXAlignment.Left
			lbl.TextSize = 15
			lbl.TextColor3 = PALETTE.OutlineCharcoal
			lbl.Text = string.format("Tier %d %s (%s) — %.1fx Multiplier • %s", pot.Tier, pot.Name, pot.Rarity, pot.Multiplier, pot.BrothDesc)
			lbl.Parent = card
		end
	end
end

local function renderShopModal()
	titleLabel.Text = "SHOP — 4 PERMANENT GAMEPASSES"
	tabBar.Visible = false
	clearContent()

	for _, pass in ipairs(GamepassConfig.Passes) do
		local owned = latestProfile and latestProfile.GamepassesOwned and latestProfile.GamepassesOwned[pass.Key] == true
		local card = Instance.new("Frame")
		card.Size = UDim2.new(1, -16, 0, 74)
		card.BackgroundColor3 = Color3.fromHex("FFFDF8")
		card.Parent = contentScroll
		styleBox(card, 12, 2, PALETTE.OutlineCharcoal)

		local info = Instance.new("TextLabel")
		info.Size = UDim2.new(0.68, 0, 1, 0)
		info.Position = UDim2.fromOffset(14, 0)
		info.BackgroundTransparency = 1
		info.Font = Enum.Font.GothamBold
		info.TextXAlignment = Enum.TextXAlignment.Left
		info.TextWrapped = true
		info.TextSize = 14
		info.TextColor3 = PALETTE.OutlineCharcoal
		info.Text = string.format("%s — %s", pass.Name, pass.Description)
		info.Parent = card

		local buyBtn = Instance.new("TextButton")
		buyBtn.Size = UDim2.fromOffset(124, 52) -- >= 52px mobile touch target
		buyBtn.Position = UDim2.new(1, -12, 0.5, 0)
		buyBtn.AnchorPoint = Vector2.new(1, 0.5)
		buyBtn.BackgroundColor3 = if owned then PALETTE.VibrantGreen else PALETTE.ImperialGold
		buyBtn.Font = Enum.Font.GothamBlack
		buyBtn.TextColor3 = PALETTE.OutlineCharcoal
		buyBtn.TextSize = 16
		buyBtn.Text = if owned then "OWNED" else string.format("%d R$", pass.PriceRobux)
		buyBtn.Parent = card
		styleBox(buyBtn, 12, 2, PALETTE.OutlineCharcoal)

		if not owned then
			buyBtn.Activated:Connect(function()
				Remotes.GetEvent(Remotes.Events.RequestPurchaseGamepass):FireServer(pass.Key)
			end)
		end
	end
end

local function renderMoreModal()
	titleLabel.Text = "MORE — SETTINGS, LEADERBOARD & TELEPORT"
	tabBar.Visible = false
	clearContent()

	local settings = if latestProfile and latestProfile.Settings
		then latestProfile.Settings
		else { MusicVolume = 0.4, SFXVolume = 0.8, LowFXMode = false }

	-- Low-FX Mobile Toggle
	local lowBtn = Instance.new("TextButton")
	lowBtn.Size = UDim2.new(1, -16, 0, 56)
	lowBtn.BackgroundColor3 = if settings.LowFXMode then PALETTE.VibrantGreen else PALETTE.ImperialGold
	lowBtn.Font = Enum.Font.GothamBlack
	lowBtn.TextColor3 = PALETTE.OutlineCharcoal
	lowBtn.TextSize = 16
	lowBtn.Text = "Low-FX Mobile Mode: " .. (if settings.LowFXMode then "ON" else "OFF")
	lowBtn.Parent = contentScroll
	styleBox(lowBtn, 12, 2, PALETTE.OutlineCharcoal)
	lowBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestUpdateSettings):FireServer({ LowFXMode = not settings.LowFXMode })
	end)

	-- Music & SFX Volume Cycle Buttons (touch-friendly >= 52px)
	local musBtn = Instance.new("TextButton")
	musBtn.Size = UDim2.new(1, -16, 0, 54)
	musBtn.BackgroundColor3 = Color3.fromHex("FFFDF8")
	musBtn.Font = Enum.Font.GothamBold
	musBtn.TextColor3 = PALETTE.OutlineCharcoal
	musBtn.TextSize = 15
	musBtn.Text = string.format("Music Volume: %d%% (Tap to adjust)", math.floor(settings.MusicVolume * 100 + 0.5))
	musBtn.Parent = contentScroll
	styleBox(musBtn, 12, 2, PALETTE.OutlineCharcoal)
	musBtn.Activated:Connect(function()
		local nextVol = (math.floor(settings.MusicVolume * 5 + 0.5) + 1) % 6 / 5
		Remotes.GetEvent(Remotes.Events.RequestUpdateSettings):FireServer({ MusicVolume = nextVol })
	end)

	local sfxBtn = Instance.new("TextButton")
	sfxBtn.Size = UDim2.new(1, -16, 0, 54)
	sfxBtn.BackgroundColor3 = Color3.fromHex("FFFDF8")
	sfxBtn.Font = Enum.Font.GothamBold
	sfxBtn.TextColor3 = PALETTE.OutlineCharcoal
	sfxBtn.TextSize = 15
	sfxBtn.Text = string.format("SFX Volume: %d%% (Tap to adjust)", math.floor(settings.SFXVolume * 100 + 0.5))
	sfxBtn.Parent = contentScroll
	styleBox(sfxBtn, 12, 2, PALETTE.OutlineCharcoal)
	sfxBtn.Activated:Connect(function()
		local nextVol = (math.floor(settings.SFXVolume * 5 + 0.5) + 1) % 6 / 5
		Remotes.GetEvent(Remotes.Events.RequestUpdateSettings):FireServer({ SFXVolume = nextVol })
	end)

	-- Teleport to My Plot Button
	local tpBtn = Instance.new("TextButton")
	tpBtn.Size = UDim2.new(1, -16, 0, 56)
	tpBtn.BackgroundColor3 = PALETTE.LacquerRed
	tpBtn.Font = Enum.Font.GothamBlack
	tpBtn.TextColor3 = PALETTE.ImperialGold
	tpBtn.TextSize = 16
	tpBtn.Text = "Teleport to My Restaurant Plot"
	tpBtn.Parent = contentScroll
	styleBox(tpBtn, 12, 2, PALETTE.OutlineCharcoal)
	tpBtn.Activated:Connect(function()
		Remotes.GetEvent(Remotes.Events.RequestTeleportHome):FireServer()
		ModalController.Close()
	end)

	-- Server-Wide Spice Challenge Leaderboard
	local lbHead = Instance.new("TextLabel")
	lbHead.Size = UDim2.new(1, -16, 0, 34)
	lbHead.BackgroundTransparency = 1
	lbHead.Font = Enum.Font.GothamBlack
	lbHead.TextColor3 = PALETTE.LacquerRed
	lbHead.TextSize = 16
	lbHead.Text = "SERVER SPICE CHALLENGE LEADERBOARD"
	lbHead.Parent = contentScroll

	for rank, row in ipairs(latestLeaderboard) do
		local rLbl = Instance.new("TextLabel")
		rLbl.Size = UDim2.new(1, -16, 0, 30)
		rLbl.BackgroundColor3 = Color3.fromHex("FFFDF8")
		rLbl.Font = Enum.Font.GothamBold
		rLbl.TextColor3 = PALETTE.OutlineCharcoal
		rLbl.TextSize = 14
		rLbl.Text = string.format("#%d  %s — Best Spice Streak: %d", rank, row.DisplayName, row.BestStreak)
		rLbl.Parent = contentScroll
		styleBox(rLbl, 8, 1, PALETTE.OutlineCharcoal)
	end
end

function ModalController.Init(rootGui: ScreenGui)
	modalContainer = Instance.new("Frame")
	modalContainer.Name = "MainModalContainer"
	modalContainer.Size = UDim2.fromOffset(560, 410)
	modalContainer.Position = UDim2.fromScale(0.5, 0.5)
	modalContainer.AnchorPoint = Vector2.new(0.5, 0.5)
	modalContainer.BackgroundColor3 = PALETTE.WarmCream
	modalContainer.Visible = false
	modalContainer.Parent = rootGui
	styleBox(modalContainer, 18, 4, PALETTE.OutlineCharcoal)

	local header = Instance.new("Frame")
	header.Size = UDim2.new(1, 0, 0, 56)
	header.BackgroundColor3 = PALETTE.LacquerRed
	header.Parent = modalContainer
	styleBox(header, 14, 2, PALETTE.OutlineCharcoal)

	titleLabel = Instance.new("TextLabel")
	titleLabel.Size = UDim2.new(1, -74, 1, 0)
	titleLabel.Position = UDim2.fromOffset(16, 0)
	titleLabel.BackgroundTransparency = 1
	titleLabel.Font = Enum.Font.GothamBlack
	titleLabel.TextColor3 = PALETTE.ImperialGold
	titleLabel.TextXAlignment = Enum.TextXAlignment.Left
	titleLabel.TextSize = 18
	titleLabel.Parent = header

	local closeBtn = Instance.new("TextButton")
	closeBtn.Size = UDim2.fromOffset(52, 52) -- >= 52px mobile touch target
	closeBtn.Position = UDim2.new(1, -4, 0.5, 0)
	closeBtn.AnchorPoint = Vector2.new(1, 0.5)
	closeBtn.BackgroundColor3 = PALETTE.ImperialGold
	closeBtn.Font = Enum.Font.GothamBlack
	closeBtn.TextColor3 = PALETTE.OutlineCharcoal
	closeBtn.TextSize = 20
	closeBtn.Text = "X"
	closeBtn.Parent = header
	styleBox(closeBtn, 12, 2, PALETTE.OutlineCharcoal)
	closeBtn.Activated:Connect(function()
		ModalController.Close()
	end)

	-- Sub-tabs for Index (Dishes 31 / Pots 5)
	tabBar = Instance.new("Frame")
	tabBar.Size = UDim2.new(1, -24, 0, 46)
	tabBar.Position = UDim2.fromOffset(12, 62)
	tabBar.BackgroundTransparency = 1
	tabBar.Visible = false
	tabBar.Parent = modalContainer

	local tLayout = Instance.new("UIListLayout")
	tLayout.FillDirection = Enum.FillDirection.Horizontal
	tLayout.Padding = UDim.new(0, 12)
	tLayout.Parent = tabBar

	for _, tabName in ipairs({ "Dishes", "Pots" }) do
		local tb = Instance.new("TextButton")
		tb.Size = UDim2.fromOffset(160, 44)
		tb.BackgroundColor3 = PALETTE.ImperialGold
		tb.Font = Enum.Font.GothamBlack
		tb.TextColor3 = PALETTE.OutlineCharcoal
		tb.TextSize = 15
		tb.Text = if tabName == "Dishes" then "DISHES (31)" else "POTS (5/5)"
		tb.Parent = tabBar
		styleBox(tb, 10, 2, PALETTE.OutlineCharcoal)
		tb.Activated:Connect(function()
			currentIndexTab = tabName
			if activeModalName == "Index" then
				renderIndexModal()
			end
		end)
	end

	contentScroll = Instance.new("ScrollingFrame")
	contentScroll.Size = UDim2.new(1, -24, 1, -124)
	contentScroll.Position = UDim2.fromOffset(12, 114)
	contentScroll.BackgroundTransparency = 1
	contentScroll.ScrollBarThickness = 6
	contentScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	contentScroll.CanvasSize = UDim2.fromScale(0, 0)
	contentScroll.Parent = modalContainer

	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, 8)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.Parent = contentScroll

	-- EXP-06 Variant B: Soft Non-Blocking Prompt after Zone 1B Unlock
	Remotes.GetEvent(Remotes.Events.SoftShopNudge).OnClientEvent:Connect(function(_passKey: string)
		local nudge = Instance.new("TextButton")
		nudge.Name = "SoftShopNudge"
		nudge.Size = UDim2.fromOffset(270, 54)
		nudge.Position = UDim2.new(0.5, 0, 0, 86)
		nudge.AnchorPoint = Vector2.new(0.5, 0)
		nudge.BackgroundColor3 = PALETTE.ImperialGold
		nudge.Font = Enum.Font.GothamBlack
		nudge.TextColor3 = PALETTE.OutlineCharcoal
		nudge.TextSize = 14
		nudge.Text = "Zone 1B Unlocked! Tip: Check Auto-Collect (49 R$)"
		nudge.Parent = rootGui
		styleBox(nudge, 14, 3, PALETTE.OutlineCharcoal)
		nudge.Activated:Connect(function()
			nudge:Destroy()
			ModalController.Toggle("Shop")
		end)
		task.delay(7, function()
			if nudge.Parent then
				nudge:Destroy()
			end
		end)
	end)

	Remotes.GetEvent(Remotes.Events.SpiceLeaderboardSync).OnClientEvent:Connect(function(board: any)
		if type(board) == "table" then
			latestLeaderboard = board
			if activeModalName == "More" then
				renderMoreModal()
			end
		end
	end)
end

local function renderRewardsModal()
	titleLabel.Text = "PLAYTIME REWARDS (DAILY)"
	tabBar.Visible = false
	clearContent()

	local ptSec = if latestProfile then (latestProfile.PlaytimeTodaySec or 0) else 0
	local claimed = if latestProfile and type(latestProfile.ClaimedPlaytimeRewards) == "table" then latestProfile.ClaimedPlaytimeRewards else {}
	local ratePerMin = if latestProfile then (latestProfile.RollingCashPerMin or 60) else 60

	for _, spec in ipairs(PlaytimeRewardConfig.Rewards) do
		local isClaimed = claimed[spec.Id] == true
		local isReady = (not isClaimed) and (ptSec >= spec.RequiredSec)

		local card = Instance.new("Frame")
		card.Size = UDim2.new(1, -16, 0, 74)
		card.BackgroundColor3 = if isReady then Color3.fromHex("FFF5D6") elseif isClaimed then Color3.fromHex("E9E2D8") else Color3.fromHex("FFFDF8")
		card.Parent = contentScroll
		styleBox(card, 12, 2, if isReady then PALETTE.ImperialGold else PALETTE.OutlineCharcoal)

		local valueSuffix = ""
		if spec.Kind == "Coins" or spec.Kind == "TimeSkip" then
			local amt = PlaytimeRewardConfig.ComputeCashAmount(spec, ratePerMin)
			valueSuffix = " • +" .. EconomyConfig.FormatCash(amt)
		end

		local title = Instance.new("TextLabel")
		title.Size = UDim2.new(0.66, 0, 0, 30)
		title.Position = UDim2.fromOffset(14, 8)
		title.BackgroundTransparency = 1
		title.FontFace = FONT_DISPLAY
		title.TextXAlignment = Enum.TextXAlignment.Left
		title.TextSize = 15
		title.TextColor3 = PALETTE.OutlineCharcoal
		title.Text = string.format("%dm: %s%s", math.floor(spec.RequiredSec / 60), spec.Title, valueSuffix)
		title.Parent = card

		local desc = Instance.new("TextLabel")
		desc.Size = UDim2.new(0.66, 0, 0, 26)
		desc.Position = UDim2.fromOffset(14, 38)
		desc.BackgroundTransparency = 1
		desc.FontFace = FONT_BODY
		desc.TextXAlignment = Enum.TextXAlignment.Left
		desc.TextSize = 13
		desc.TextColor3 = PALETTE.LacquerRed
		desc.Text = spec.Description
		desc.Parent = card

		local btn = Instance.new("TextButton")
		btn.Size = UDim2.fromOffset(124, 52) -- >= 52px mobile touch target
		btn.Position = UDim2.new(1, -12, 0.5, 0)
		btn.AnchorPoint = Vector2.new(1, 0.5)
		btn.FontFace = FONT_DISPLAY
		btn.TextSize = 14
		btn.BackgroundColor3 = if isReady then PALETTE.VibrantGreen elseif isClaimed then Color3.fromHex("9A938E") else PALETTE.LockedSlate
		btn.TextColor3 = if isReady then PALETTE.OutlineCharcoal else PALETTE.WarmCream
		btn.Text = if isClaimed
			then "CLAIMED"
			elseif isReady then "CLAIM!"
			else PlaytimeRewardConfig.FormatCountdown(spec.RequiredSec - ptSec)
		btn.Parent = card
		styleBox(btn, 10, 2, PALETTE.OutlineCharcoal)

		if isReady then
			btn.Activated:Connect(function()
				Remotes.GetEvent(Remotes.Events.RequestClaimPlaytimeReward):FireServer(spec.Id)
			end)
		end
	end
end

function ModalController.UpdateProfile(profile: any)
	latestProfile = profile
	if activeModalName == "Index" then
		renderIndexModal()
	elseif activeModalName == "Shop" then
		renderShopModal()
	elseif activeModalName == "More" then
		renderMoreModal()
	elseif activeModalName == "Rewards" then
		renderRewardsModal()
	end
end

function ModalController.Toggle(modalName: string)
	if activeModalName == modalName then
		ModalController.Close()
		return
	end
	activeModalName = modalName
	modalContainer.Visible = true
	if modalName == "Index" then
		renderIndexModal()
	elseif modalName == "Shop" then
		renderShopModal()
	elseif modalName == "More" then
		renderMoreModal()
	elseif modalName == "Rewards" then
		renderRewardsModal()
	end
end

function ModalController.Close()
	activeModalName = nil
	modalContainer.Visible = false
end

return ModalController
