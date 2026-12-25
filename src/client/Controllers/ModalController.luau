--!strict
-- Minimalist Modals Controller: Food Index (31 Dishes + 5 Pots), Shop (4 Gamepasses ONLY),
-- More/Settings, Daily Playtime Rewards & EXP-06 Nudge.
-- Each view is built once when opened and then updated in place, so the 5 s profile
-- sync never resets scroll position or interrupts a button press.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local FoodConfig = require(Shared.Config.FoodConfig)
local PotConfig = require(Shared.Config.PotConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local GamepassConfig = require(Shared.Config.GamepassConfig)
local PlaytimeRewardConfig = require(Shared.Config.PlaytimeRewardConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local ModalController = {}

local gui: ScreenGui
local modal: UITheme.Modal
local titleLabel: TextLabel
local footerLabel: TextLabel
local contentScroll: ScrollingFrame
local content: Frame? = nil
local tabBar: Frame
local tabPill: Frame
local dishTabLabel: TextLabel
local potTabLabel: TextLabel

local activeModalName: string? = nil
local currentRefresh: (() -> ())? = nil
local viewToken = 0
local latestProfile: any = nil
local latestLeaderboard: { { DisplayName: string, BestStreak: number } } = {}
local currentIndexTab = "Dishes"
local playtimeBase = 0
local playtimeSyncedAt = 0

local PASS_GLYPHS: { [string]: string } = { FastWalk = "👟", AutoCollect = "🧲", Cash2x = "💰", VIP = "👑" }
local REWARD_GLYPHS: { [string]: string } = { Coins = "🪙", SpeedBoost = "⚡", DoubleCustomers = "👥", TimeSkip = "⏱️" }

local function send(eventName: string, ...: any)
	Remotes.GetEvent(eventName):FireServer(...)
end

local function newList(parent: Instance, padding: number)
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, padding)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = parent
end

local function resetContent(): Frame
	if content then
		content:Destroy()
	end
	local frame = UITheme.Frame(contentScroll, "View", UDim2.new(1, -16, 0, 0), UDim2.fromOffset(6, 4))
	frame.AutomaticSize = Enum.AutomaticSize.Y
	local pad = Instance.new("UIPadding")
	pad.PaddingBottom = UDim.new(0, 12) -- keeps the last drop shadow visible
	pad.Parent = frame
	content = frame
	contentScroll.CanvasPosition = Vector2.zero
	return frame
end

local function card(parent: Instance, name: string, height: number, order: number): (Frame, Frame)
	local _, face, lip = UITheme.Panel(parent, {
		Name = name,
		Size = UDim2.new(1, 0, 0, height),
		Color = C.CardIvory,
		LipColor = C.CreamShade,
		Radius = 12,
		LayoutOrder = order,
	})
	return face, lip
end

local function iconBox(parent: Instance, assetId: string, glyph: string, size: number, position: UDim2): (Frame, Frame)
	local box = UITheme.Frame(parent, "IconBox", UDim2.fromOffset(size, size), position, C.WarmCream, 3)
	UITheme.Corner(box, 10)
	UITheme.Stroke(box, 1.5, C.CreamShade)
	local slot = UITheme.IconSlot(box, assetId, glyph, size - 16, UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5))
	return box, slot
end

local function leftText(parent: Instance, x: number, y: number, rightSpace: number, height: number, size: number, display: boolean): TextLabel
	return UITheme.Text(parent, {
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.new(1, -(x + rightSpace), 0, height),
		XAlign = Enum.TextXAlignment.Left,
		TextSize = size,
		Display = display,
		Scaled = true,
	})
end

---------------------------------------------------------------------------
-- Food Index
---------------------------------------------------------------------------
local function buildDishes(view: Frame): () -> ()
	newList(view, 12)
	local updaters: { (number) -> boolean } = {}

	for order, dish in ipairs(FoodConfig.Dishes) do
		local face, lip = card(view, dish.Id, 100, order)
		local assetId = if dish.IconAssetId ~= "" then dish.IconAssetId else UITheme.ResolveIcon(dish.Id)
		local _, icon = iconBox(face, assetId, "🥢", 72, UDim2.fromOffset(10, 11))
		local question = UITheme.Text(face, {
			Position = UDim2.fromOffset(10, 11),
			Size = UDim2.fromOffset(72, 72),
			Display = true,
			TextSize = 38,
			Color = C.LockedSlate,
			Text = "?",
			ZIndex = 4,
		})

		local name = leftText(face, 94, 6, 12, 24, 18, true)
		local sub = leftText(face, 94, 30, 12, 18, 14, false)
		local stars = leftText(face, 94, 49, 12, 20, 19, true)
		stars.RichText = true

		local bar = UITheme.Frame(face, "Progress", UDim2.new(1, -200, 0, 13), UDim2.fromOffset(94, 73), C.LockedSlate, 3)
		UITheme.Corner(bar, -1)
		UITheme.Stroke(bar, 1.5)
		local fill = UITheme.Frame(bar, "Fill", UDim2.fromScale(0, 1), nil, C.Green, 1)
		UITheme.Corner(fill, -1)
		local count = UITheme.Text(face, {
			Position = UDim2.new(1, -98, 0, 69),
			Size = UDim2.fromOffset(88, 20),
			XAlign = Enum.TextXAlignment.Right,
			Display = true,
			TextSize = 13,
			Scaled = true,
			Color = C.LacquerRed,
		})

		table.insert(updaters, function(highestChef: number): boolean
			local unlocked = dish.ChefLv <= highestChef
			local mastery = latestProfile and latestProfile.FoodMastery
			local servings: number = if mastery then (mastery[dish.Id] or 0) else 0
			local starCount, mult, nextReq = EconomyConfig.GetMasteryState(servings)

			UITheme.Recolor(face, lip, if unlocked then C.CardIvory else C.LockedSlate, if unlocked then C.CreamShade else C.SlateShade)
			icon.Visible = unlocked
			question.Visible = not unlocked
			stars.Visible = unlocked
			bar.Visible = unlocked
			count.Visible = unlocked
			name.TextColor3 = if unlocked then C.Charcoal else C.WarmCream
			sub.TextColor3 = if unlocked then C.LockedSlate else C.ImperialGold

			if unlocked then
				name.Text = dish.Name
				sub.Text = string.format("%s • %s • +%d%% payout", dish.Rarity, EconomyConfig.FormatCash(dish.BaseValue), math.floor((mult - 1) * 100 + 0.5))
				stars.Text = string.format(
					'<font color="#E59A00">%s</font><font color="#C9BFB4">%s</font>',
					string.rep("★", starCount),
					string.rep("★", 5 - starCount)
				)
				fill.Size = UDim2.fromScale(if nextReq then math.clamp(servings / nextReq, 0, 1) else 1, 1)
				count.Text = if nextReq then string.format("%d / %d", servings, nextReq) else "5★ MAX!"
			else
				name.Text = string.format("??? — Chef Lv %d", dish.ChefLv)
				sub.Text = string.format("🔒 Unlocks at Chef Lv %d", dish.ChefLv)
			end
			return unlocked
		end)
	end

	return function()
		local cooks = latestProfile and latestProfile.Staff and latestProfile.Staff.Cook
		local highestChef = StaffConfig.GetHighestRoleTier(cooks)
		local total = 0
		for _, update in updaters do
			if update(highestChef) then
				total += 1
			end
		end
		footerLabel.Text = string.format("%d / %d DISHES UNLOCKED", total, #FoodConfig.Dishes)
	end
end

local function isPotDiscovered(discovered: { [any]: boolean }?, tier: number): boolean
	if not discovered then
		return false
	end
	return discovered[tier] == true or discovered[tostring(tier)] == true
end

local function buildPots(view: Frame): () -> ()
	newList(view, 12)
	local tags: { [number]: Frame } = {}

	for tier = 1, 5 do
		local pot = PotConfig.Vessels[tier]
		local face = card(view, pot.Id, 100, tier)
		iconBox(face, UITheme.ResolveIcon(pot.Id), "🍲", 72, UDim2.fromOffset(10, 11))
		leftText(face, 94, 10, 12, 26, 18, true).Text = string.format("Tier %d • %s", pot.Tier, pot.Name)
		local sub = leftText(face, 94, 40, 110, 20, 15, false)
		sub.Text = string.format("%s • %.1fx multiplier", pot.Rarity, pot.Multiplier)
		sub.TextColor3 = C.LacquerRed
		leftText(face, 94, 64, 12, 20, 14, false).Text = pot.BrothDesc

		local tag = UITheme.Frame(face, "Served", UDim2.fromOffset(92, 24), UDim2.new(1, -102, 0, 38), C.Green, 3)
		UITheme.Corner(tag, -1)
		UITheme.Stroke(tag, 1.5)
		UITheme.Text(tag, { Display = true, TextSize = 13, Text = "SERVED ✓" })
		tags[tier] = tag
	end

	return function()
		local discovered = latestProfile and latestProfile.DiscoveredPots
		for tier, tag in tags do
			tag.Visible = isPotDiscovered(discovered, tier)
		end
		footerLabel.Text = "5 HOT POT VESSELS"
	end
end

local function updateTabs()
	local discovered = latestProfile and latestProfile.DiscoveredPots
	local count = 0
	for tier = 1, 5 do
		if isPotDiscovered(discovered, tier) then
			count += 1
		end
	end
	dishTabLabel.Text = string.format("DISHES (%d)", #FoodConfig.Dishes)
	potTabLabel.Text = string.format("POTS (%d/5)", count)
	dishTabLabel.TextColor3 = if currentIndexTab == "Dishes" then C.WarmCream else C.CreamShade
	potTabLabel.TextColor3 = if currentIndexTab == "Pots" then C.WarmCream else C.CreamShade
end

---------------------------------------------------------------------------
-- Shop (exactly the 4 passes in GamepassConfig)
---------------------------------------------------------------------------
local function buildShop(view: Frame): () -> ()
	local narrow = UITheme.GetLayout(gui).Narrow
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.fromOffset(12, 12)
	grid.CellSize = if narrow then UDim2.new(1, 0, 0, 184) else UDim2.new(0.5, -6, 0, 184)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = view

	local updaters: { () -> () } = {}

	for order, pass in ipairs(GamepassConfig.Passes) do
		local isVip = pass.Key == "VIP"
		local _, face = UITheme.Panel(view, {
			Name = pass.Key,
			Size = UDim2.fromOffset(0, 0), -- the grid sets the size
			Color = if isVip then Color3.fromHex("FFE39A") else C.CardIvory,
			LipColor = if isVip then C.GoldShadow else C.CreamShade,
			GoldTrim = isVip,
			LayoutOrder = order,
		})
		local iconKey = (string.gsub(pass.IconFile, "%.png$", ""))
		iconBox(face, UITheme.ResolveIcon(iconKey), PASS_GLYPHS[pass.Key] or "⭐", 60, UDim2.fromOffset(10, 9))
		leftText(face, 80, 22, 10, 30, 21, true).Text = pass.Name
		UITheme.Text(face, {
			Position = UDim2.fromOffset(12, 72),
			Size = UDim2.new(1, -24, 0, 38),
			TextSize = 14,
			Wrapped = true,
			Scaled = true,
			Text = pass.Description,
		})

		local function owned(): boolean
			local passes = latestProfile and latestProfile.GamepassesOwned
			return passes ~= nil and passes[pass.Key] == true
		end

		local buy = UITheme.Button(face, {
			Name = "Buy",
			Size = UDim2.new(1, -20, 0, 64),
			Position = UDim2.new(0.5, 0, 1, -6),
			Anchor = Vector2.new(0.5, 1),
			ZIndex = 3,
			TextSize = 22,
			Outline = 2,
			Enabled = function(): boolean
				return not owned()
			end,
		})
		buy.Button.Activated:Connect(function()
			if not owned() then
				send(Remotes.Events.RequestPurchaseGamepass, pass.Key)
			end
		end)

		table.insert(updaters, function()
			local has = owned()
			UITheme.Recolor(buy.Face, buy.Lip, if has then C.Disabled else C.Green, if has then C.DisabledShade else C.DeepGreen)
			buy.Label.Text = if has then "OWNED ✓" else string.format("%d R$", pass.PriceRobux)
		end)
	end

	return function()
		for _, update in updaters do
			update()
		end
	end
end

---------------------------------------------------------------------------
-- More: settings, teleport, leaderboard
---------------------------------------------------------------------------
local function settingsNow(): { MusicVolume: number, SFXVolume: number, LowFXMode: boolean }
	if latestProfile and latestProfile.Settings then
		return latestProfile.Settings
	end
	return { MusicVolume = 0.4, SFXVolume = 0.8, LowFXMode = false }
end

local function wideButton(view: Frame, name: string, order: number, iconKey: string, glyph: string): UITheme.Button3D
	local b = UITheme.Button(view, {
		Name = name,
		Size = UDim2.new(1, 0, 0, 68),
		LayoutOrder = order,
		TextSize = 19,
	})
	UITheme.IconSlot(b.Face, UITheme.ResolveIcon(iconKey), glyph, 36, UDim2.new(0, 14, 0.5, 0), Vector2.new(0, 0.5))
	b.Label.Size = UDim2.new(1, -116, 1, -12)
	b.Label.Position = UDim2.fromOffset(58, 6)
	return b
end

local function buildMore(view: Frame): () -> ()
	newList(view, 12)

	local low = wideButton(view, "LowFX", 1, "more_low_fx", "⚡")
	low.Button.Activated:Connect(function()
		send(Remotes.Events.RequestUpdateSettings, { LowFXMode = not settingsNow().LowFXMode })
	end)

	local function volumeButton(order: number, key: string, iconKey: string, glyph: string): UITheme.Button3D
		local b = wideButton(view, key, order, iconKey, glyph)
		UITheme.Recolor(b.Face, b.Lip, C.CardIvory, C.CreamShade)
		b.Label.TextColor3 = C.Charcoal
		b.Button.Activated:Connect(function()
			local value: number = (settingsNow() :: any)[key]
			local nextVolume = (math.floor(value * 5 + 0.5) + 1) % 6 / 5
			send(Remotes.Events.RequestUpdateSettings, { [key] = nextVolume })
		end)
		return b
	end
	local music = volumeButton(2, "MusicVolume", "more_music", "🎵")
	local sfx = volumeButton(3, "SFXVolume", "more_sfx", "🔊")

	local teleport = wideButton(view, "Teleport", 4, "more_teleport_home", "🏮")
	teleport.Label.Text = "Teleport to My Restaurant"
	teleport.Label.TextColor3 = C.ImperialGold
	teleport.Button.Activated:Connect(function()
		send(Remotes.Events.RequestTeleportHome)
		ModalController.Close()
	end)

	local heading = UITheme.Text(view, {
		Size = UDim2.new(1, 0, 0, 34),
		Display = true,
		TextSize = 17,
		Color = C.LacquerRed,
		Text = "🌶️ SERVER SPICE LEADERBOARD",
	})
	heading.LayoutOrder = 5

	local board = UITheme.Frame(view, "Leaderboard", UDim2.new(1, 0, 0, 0))
	board.LayoutOrder = 6
	board.AutomaticSize = Enum.AutomaticSize.Y
	newList(board, 6)
	local drawnBoard: any = nil

	return function()
		local settings = settingsNow()
		UITheme.Recolor(low.Face, low.Lip, if settings.LowFXMode then C.Green else C.ImperialGold, if settings.LowFXMode then C.DeepGreen else C.GoldShadow)
		low.Label.TextColor3 = C.Charcoal
		low.Label.Text = "Low-FX Mobile Mode: " .. (if settings.LowFXMode then "ON" else "OFF")
		music.Label.Text = string.format("Music: %d%%  (tap to adjust)", math.floor(settings.MusicVolume * 100 + 0.5))
		sfx.Label.Text = string.format("SFX: %d%%  (tap to adjust)", math.floor(settings.SFXVolume * 100 + 0.5))

		if drawnBoard ~= latestLeaderboard then
			drawnBoard = latestLeaderboard
			for _, child in board:GetChildren() do
				if child:IsA("TextLabel") then
					child:Destroy()
				end
			end
			for rank, row in latestLeaderboard do
				local line = UITheme.Text(board, {
					Size = UDim2.new(1, 0, 0, 32),
					TextSize = 15,
					Scaled = true,
					Text = string.format("#%d  %s — Best Spice Streak: %d", rank, row.DisplayName, row.BestStreak),
				})
				line.LayoutOrder = rank
				line.BackgroundTransparency = 0
				line.BackgroundColor3 = C.CardIvory
				UITheme.Corner(line, 8)
			end
		end
		footerLabel.Text = ""
	end
end

---------------------------------------------------------------------------
-- Daily Playtime Rewards
---------------------------------------------------------------------------
local function buildRewards(view: Frame): () -> ()
	newList(view, 12)
	local updaters: { (number) -> () } = {}

	local function playedSeconds(): number
		return playtimeBase + (if latestProfile then os.clock() - playtimeSyncedAt else 0)
	end
	local function isClaimed(id: string): boolean
		local claimed = latestProfile and latestProfile.ClaimedPlaytimeRewards
		return claimed ~= nil and claimed[id] == true
	end

	for order, listed in ipairs(PlaytimeRewardConfig.Rewards) do
		local spec = PlaytimeRewardConfig.ById[listed.Id]
		local face, lip = card(view, spec.Id, 96, order)
		iconBox(face, UITheme.ResolveIcon("reward_" .. spec.Kind), REWARD_GLYPHS[spec.Kind] or "🎁", 60, UDim2.fromOffset(10, 15))
		leftText(face, 80, 10, 150, 26, 17, true).Text = string.format("%dm • %s", math.floor(spec.RequiredSec / 60), spec.Title)
		local desc = leftText(face, 80, 38, 150, 46, 14, false)
		desc.TextWrapped = true
		desc.TextColor3 = C.LacquerRed

		local function ready(): boolean
			return not isClaimed(spec.Id) and playedSeconds() >= spec.RequiredSec
		end

		local claim = UITheme.Button(face, {
			Name = "Claim",
			Size = UDim2.fromOffset(132, 66),
			Position = UDim2.new(1, -10, 0.5, 0),
			Anchor = Vector2.new(1, 0.5),
			ZIndex = 3,
			TextSize = 18,
			Outline = 1.5,
			Enabled = ready,
		})
		local lastClaim = 0
		claim.Button.Activated:Connect(function()
			if ready() and os.clock() - lastClaim > 0.5 then
				lastClaim = os.clock()
				send(Remotes.Events.RequestClaimPlaytimeReward, spec.Id)
			end
		end)

		table.insert(updaters, function(played: number)
			local claimed = isClaimed(spec.Id)
			local isReady = ready()
			local color, shade = C.LockedSlate, C.SlateShade
			if claimed then
				color, shade = C.Disabled, C.DisabledShade
			elseif isReady then
				color, shade = C.Green, C.DeepGreen
			end
			UITheme.Recolor(claim.Face, claim.Lip, color, shade)
			UITheme.Recolor(face, lip, if isReady then Color3.fromHex("FFF0BF") else C.CardIvory, if isReady then C.GoldShadow else C.CreamShade)
			claim.Label.Text = if claimed
				then "CLAIMED ✓"
				elseif isReady then "CLAIM!"
				else "🔒 " .. PlaytimeRewardConfig.FormatCountdown(math.ceil(spec.RequiredSec - played))

			local suffix = ""
			if spec.Kind == "Coins" or spec.Kind == "TimeSkip" then
				local rate: number = if latestProfile then (latestProfile.RollingCashPerMin or 60) else 60
				suffix = " • +" .. EconomyConfig.FormatCash(PlaytimeRewardConfig.ComputeCashAmount(spec, rate))
			end
			desc.Text = spec.Description .. suffix
		end)
	end

	return function()
		local played = playedSeconds()
		for _, update in updaters do
			update(played)
		end
		footerLabel.Text = "Resets daily at 00:00 UTC"
	end
end

---------------------------------------------------------------------------
-- View switching
---------------------------------------------------------------------------
local function layoutBody(hasTabs: boolean)
	local compact = UITheme.GetLayout(gui).Compact
	local top = if hasTabs then 142 else 78
	local footer = if compact then 8 else 30
	tabBar.Visible = hasTabs
	footerLabel.Visible = not compact
	contentScroll.Position = UDim2.fromOffset(8, top)
	contentScroll.Size = UDim2.new(1, -16, 1, -(top + footer))
end

local TITLES: { [string]: string } = {
	Index = "FOOD INDEX",
	Shop = "SHOP",
	More = "MORE",
	Rewards = "PLAYTIME REWARDS",
}

local function showView(name: string)
	viewToken += 1
	local token = viewToken
	titleLabel.Text = TITLES[name]
	layoutBody(name == "Index")
	local view = resetContent()

	local refresh: () -> ()
	if name == "Index" then
		local body: () -> () = if currentIndexTab == "Dishes" then buildDishes(view) else buildPots(view)
		refresh = function()
			updateTabs()
			body()
		end
	elseif name == "Shop" then
		refresh = buildShop(view)
	elseif name == "More" then
		refresh = buildMore(view)
	else
		refresh = buildRewards(view)
		task.spawn(function()
			while token == viewToken and activeModalName == "Rewards" do
				task.wait(1)
				if token == viewToken and activeModalName == "Rewards" then
					refresh()
				end
			end
		end)
	end
	currentRefresh = refresh
	refresh()
end

local function buildShell()
	local panel = modal.Panel

	local _, header = UITheme.Panel(panel, {
		Name = "Header",
		Size = UDim2.new(1, -16, 0, 64),
		Position = UDim2.fromOffset(8, 8),
		GoldTrim = true,
	})
	titleLabel = UITheme.Text(header, {
		Size = UDim2.new(1, -144, 1, -16),
		Position = UDim2.fromOffset(72, 8),
		Display = true,
		Color = C.WarmCream,
		TextSize = 26,
		Scaled = true,
		Outline = 2,
	})

	local close = UITheme.Button(panel, {
		Name = "Close",
		Size = UDim2.fromOffset(62, 64),
		Position = UDim2.new(1, -10, 0, 8),
		Anchor = Vector2.new(1, 0),
		Color = Color3.fromHex("D93B2B"),
		LipColor = C.DeepRed,
		Radius = -1,
		GoldTrim = true,
		ZIndex = 5,
		Text = "✕",
		TextSize = 28,
	})
	close.Button.Activated:Connect(function()
		ModalController.Close()
	end)

	-- Segmented Dishes / Pots control with a sliding pill
	tabBar = UITheme.Frame(panel, "Tabs", UDim2.new(1, -48, 0, 62), UDim2.fromOffset(24, 76), C.DeepRed, 3)
	UITheme.Corner(tabBar, -1)
	UITheme.Stroke(tabBar)
	tabPill = UITheme.Frame(tabBar, "ActivePill", UDim2.new(0.5, -8, 1, -8), UDim2.fromOffset(4, 4), C.LacquerRed, 1)
	UITheme.Corner(tabPill, -1)
	UITheme.Stroke(tabPill, 2.5, C.ImperialGold)

	for index, tabName in ipairs({ "Dishes", "Pots" }) do
		local tab = Instance.new("TextButton")
		tab.Name = "Tab_" .. tabName
		tab.Size = UDim2.fromScale(0.5, 1)
		tab.Position = UDim2.fromScale((index - 1) * 0.5, 0)
		tab.BackgroundTransparency = 1
		tab.AutoButtonColor = false
		tab.Text = ""
		tab.ZIndex = 2
		tab.Parent = tabBar
		local label = UITheme.Text(tab, { Display = true, TextSize = 18 })
		if tabName == "Dishes" then
			dishTabLabel = label
		else
			potTabLabel = label
		end

		tab.Activated:Connect(function()
			if currentIndexTab == tabName then
				return
			end
			currentIndexTab = tabName
			local x = if index == 1 then UDim2.fromOffset(4, 4) else UDim2.new(0.5, 4, 0, 4)
			UITheme.Tween(tabPill, 0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Position = x })
			if activeModalName == "Index" then
				showView("Index")
				local view = content
				if view then
					view.Position = UDim2.fromOffset(if index == 1 then -24 else 36, 4)
					UITheme.Tween(view, 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Position = UDim2.fromOffset(6, 4) })
				end
			end
		end)
	end

	contentScroll = Instance.new("ScrollingFrame")
	contentScroll.Name = "Content"
	contentScroll.BackgroundTransparency = 1
	contentScroll.BorderSizePixel = 0
	contentScroll.ScrollBarThickness = 6
	contentScroll.ScrollBarImageColor3 = C.LacquerRed
	contentScroll.ScrollingDirection = Enum.ScrollingDirection.Y
	contentScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	contentScroll.CanvasSize = UDim2.fromScale(0, 0)
	contentScroll.ZIndex = 3
	contentScroll.Parent = panel

	footerLabel = UITheme.Text(panel, {
		Name = "Footer",
		Size = UDim2.new(1, -24, 0, 22),
		Position = UDim2.new(0, 12, 1, -26),
		Display = true,
		TextSize = 14,
		Scaled = true,
	})
end

local function showShopNudge(rootGui: ScreenGui)
	local y = if UITheme.GetLayout(rootGui).Narrow then 218 else 96
	local nudge = UITheme.Button(rootGui, {
		Name = "SoftShopNudge",
		Size = UDim2.fromOffset(330, 66),
		Position = UDim2.new(0.5, 0, 0, -90),
		Anchor = Vector2.new(0.5, 0),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		ZIndex = 25,
		Text = "Zone 1B Unlocked! Tip: Check Auto-Collect (49 R$)",
		TextColor = C.Charcoal,
		TextSize = 15,
	})
	UITheme.Tween(nudge.Holder, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = UDim2.new(0.5, 0, 0, y) })
	nudge.Button.Activated:Connect(function()
		nudge.Holder:Destroy()
		if activeModalName ~= "Shop" then
			ModalController.Toggle("Shop")
		end
	end)
	task.delay(7, function()
		if nudge.Holder.Parent then
			nudge.Holder:Destroy()
		end
	end)
end

function ModalController.Init(rootGui: ScreenGui)
	gui = rootGui
	modal = UITheme.CreateModal(rootGui, "MainModalContainer", Vector2.new(600, 460), 40, function()
		ModalController.Close()
	end)
	buildShell()

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		modal.SetSize(Vector2.new(math.min(600, layout.Width - 24), math.min(460, layout.Height - 12)))
		if activeModalName then
			layoutBody(activeModalName == "Index")
		end
	end)

	Remotes.GetEvent(Remotes.Events.SoftShopNudge).OnClientEvent:Connect(function(_passKey: string)
		showShopNudge(rootGui)
	end)

	Remotes.GetEvent(Remotes.Events.SpiceLeaderboardSync).OnClientEvent:Connect(function(board: any)
		if type(board) == "table" then
			latestLeaderboard = board
			if activeModalName == "More" and currentRefresh then
				currentRefresh()
			end
		end
	end)
end

function ModalController.UpdateProfile(profile: any)
	latestProfile = profile
	local played: number = profile.PlaytimeTodaySec or 0
	if played ~= playtimeBase then
		playtimeBase = played
		playtimeSyncedAt = os.clock()
	end
	if activeModalName and currentRefresh then
		currentRefresh()
	end
end

function ModalController.Toggle(modalName: string)
	if activeModalName == modalName then
		ModalController.Close()
		return
	end
	if not TITLES[modalName] then
		return
	end
	activeModalName = modalName
	showView(modalName)
	modal.Open()
end

function ModalController.Close()
	activeModalName = nil
	currentRefresh = nil
	viewToken += 1
	modal.Close()
end

return ModalController
