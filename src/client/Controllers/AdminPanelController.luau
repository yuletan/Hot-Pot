--!strict
-- Owner/Admin-Only In-Game Analytics & Read-Only DataStore Inspector Panel
-- * Completely hidden from non-admin players (only revealed when server confirms IsAdmin == true).
-- * Every data fetch is re-verified server-side via AdminAnalyticsService.IsAdmin(player).
-- * 4 Tabs:
--     1. Overview        — Live server KPIs (Avg/Total Playtime, Avg Cash, Customers Served, Floors, Merges, Tutorial %)
--     2. Players         — Every online player with playtime, cash, customers, pads/46, cohorts & 1-tap Inspect
--     3. Funnels & A/B   — All 7 A/B experiments (Variant A vs B), Tutorial steps, Floor unlocks, Merges & Per-Pad %
--     4. User DataStore  — Lookup ANY player (Online OR Offline!) by UserId or Username (read-only, zero lock risk)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local AdminPanelController = {}

local authorized = false
local rootGuiRef: ScreenGui
local openButton: UITheme.Button3D
local modal: UITheme.Modal
local tabButtons: { [string]: UITheme.Button3D } = {}
local contentScroll: ScrollingFrame
local statusLabel: TextLabel

local activeTab = "Overview"
local selectedExpId = "EXP-01_SupplyPickup"
local lastOverview: any = nil
local lastFunnels: any = nil
local lastInspected: any = nil
local lastSearchQuery = ""
local fetchToken = 0
local isBusy = false

local TABS = {
	{ Id = "Overview", Label = "Overview" },
	{ Id = "Players", Label = "Players" },
	{ Id = "Funnels", Label = "Funnels & A/B" },
	{ Id = "Inspector", Label = "User DataStore" },
}

local function formatDuration(sec: number?): string
	local s = math.max(0, math.floor(sec or 0))
	local h = math.floor(s / 3600)
	local m = math.floor((s % 3600) / 60)
	local rem = s % 60
	if h > 0 then
		return string.format("%dh %02dm", h, m)
	elseif m > 0 then
		return string.format("%dm %02ds", m, rem)
	end
	return string.format("%ds", rem)
end

local function formatUnixDate(unix: number?): string
	if type(unix) ~= "number" or unix <= 0 then
		return "N/A"
	end
	local ok, formatted = pcall(function()
		return os.date("!%Y-%m-%d %H:%M UTC", unix)
	end)
	return if ok and type(formatted) == "string" then formatted else tostring(unix)
end

local function clearContent()
	for _, child in ipairs(contentScroll:GetChildren()) do
		if not child:IsA("UIListLayout") and not child:IsA("UIPadding") then
			child:Destroy()
		end
	end
end

local function addSectionHeader(title: string, order: number)
	local lbl = UITheme.Text(contentScroll, {
		Name = "Sec_" .. title,
		Text = title,
		Size = UDim2.new(1, 0, 0, 26),
		Display = true,
		Color = C.LacquerRed,
		XAlign = Enum.TextXAlignment.Left,
		TextSize = 17,
		ZIndex = 4,
	})
	lbl.LayoutOrder = order
end

local function addCard(name: string, height: number, order: number, bg: Color3?): Frame
	local card = UITheme.Frame(contentScroll, name, UDim2.new(1, 0, 0, height), nil, bg or C.CardIvory, 3)
	card.LayoutOrder = order
	UITheme.Corner(card, 12)
	UITheme.Stroke(card, 2, C.Charcoal)
	return card
end

local function addKeyValueBlock(title: string, lines: { string }, order: number)
	local card = UITheme.Frame(contentScroll, "Block_" .. title, UDim2.new(1, 0, 0, 0), nil, C.CardIvory, 3)
	card.AutomaticSize = Enum.AutomaticSize.Y
	card.LayoutOrder = order
	UITheme.Corner(card, 12)
	UITheme.Stroke(card, 2, C.Charcoal)

	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 10)
	pad.PaddingBottom = UDim.new(0, 10)
	pad.PaddingLeft = UDim.new(0, 12)
	pad.PaddingRight = UDim.new(0, 12)
	pad.Parent = card

	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, 4)
	list.Parent = card

	local hdr = UITheme.Text(card, {
		Name = "Title",
		Text = title,
		Size = UDim2.new(1, 0, 0, 22),
		Display = true,
		Color = C.LacquerRed,
		XAlign = Enum.TextXAlignment.Left,
		TextSize = 15,
		ZIndex = 4,
	})
	hdr.LayoutOrder = 1

	local bodyText = if #lines > 0 then table.concat(lines, "\n") else "No data recorded yet."
	local body = UITheme.Text(card, {
		Name = "Body",
		Text = bodyText,
		Size = UDim2.new(1, 0, 0, 0),
		Display = false,
		Color = C.Charcoal,
		XAlign = Enum.TextXAlignment.Left,
		Wrapped = true,
		TextSize = 14,
		ZIndex = 4,
	})
	body.AutomaticSize = Enum.AutomaticSize.Y
	body.LayoutOrder = 2
end

local function addMetricGrid(items: { { Label: string, Value: string, Accent: Color3? } }, order: number)
	local wrap = UITheme.Frame(contentScroll, "MetricGrid_" .. tostring(order), UDim2.new(1, 0, 0, 0), nil, nil, 3)
	wrap.AutomaticSize = Enum.AutomaticSize.Y
	wrap.LayoutOrder = order

	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(0.32, 0, 0, 68)
	grid.CellPadding = UDim2.fromOffset(8, 8)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = wrap

	for i, item in ipairs(items) do
		local tile = UITheme.Frame(wrap, "Tile_" .. tostring(i), UDim2.new(1, 0, 1, 0), nil, C.CardIvory, 4)
		tile.LayoutOrder = i
		UITheme.Corner(tile, 10)
		UITheme.Stroke(tile, 2, C.Charcoal)

		UITheme.Text(tile, {
			Name = "Lbl",
			Text = item.Label,
			Size = UDim2.new(1, -12, 0, 20),
			Position = UDim2.fromOffset(6, 6),
			Display = false,
			Color = C.LockedSlate,
			XAlign = Enum.TextXAlignment.Left,
			TextSize = 12,
			Scaled = true,
			ZIndex = 5,
		})
		UITheme.Text(tile, {
			Name = "Val",
			Text = item.Value,
			Size = UDim2.new(1, -12, 0, 32),
			Position = UDim2.fromOffset(6, 28),
			Display = true,
			Color = item.Accent or C.LacquerRed,
			XAlign = Enum.TextXAlignment.Left,
			TextSize = 20,
			Scaled = true,
			ZIndex = 5,
		})
	end
end

-- Forward declarations
local renderActiveTab: () -> ()
local inspectUser: (query: any) -> ()

local function updateTabStyles()
	for id, btn in pairs(tabButtons) do
		if id == activeTab then
			UITheme.Recolor(btn.Face, btn.Lip, C.ImperialGold, C.GoldShadow)
			btn.Label.TextColor3 = C.Charcoal
		else
			UITheme.Recolor(btn.Face, btn.Lip, C.LacquerRed, C.DeepRed)
			btn.Label.TextColor3 = C.WarmCream
		end
	end
end

local function fetchOverview()
	fetchToken += 1
	local myToken = fetchToken
	isBusy = true
	statusLabel.Text = "Loading live server analytics..."
	task.spawn(function()
		local ok, res = pcall(function()
			return Remotes.GetFunction(Remotes.Functions.AdminGetOverview):InvokeServer()
		end)
		if myToken ~= fetchToken then
			return
		end
		isBusy = false
		if ok and type(res) == "table" then
			lastOverview = res
			statusLabel.Text = string.format("Live Server • %d online • Uptime %s", res.PlayerCount or 0, formatDuration(res.ServerUptimeSec))
		else
			statusLabel.Text = "Failed to fetch live overview."
		end
		if modal.IsOpen() and (activeTab == "Overview" or activeTab == "Players") then
			renderActiveTab()
		end
	end)
end

local function fetchFunnels()
	fetchToken += 1
	local myToken = fetchToken
	isBusy = true
	statusLabel.Text = "Loading live A/B funnels & per-pad stats..."
	task.spawn(function()
		local ok, res = pcall(function()
			return Remotes.GetFunction(Remotes.Functions.AdminGetFunnelStats):InvokeServer()
		end)
		if myToken ~= fetchToken then
			return
		end
		isBusy = false
		if ok and type(res) == "table" then
			lastFunnels = res
			statusLabel.Text = string.format("Funnels & A/B Cohort Report (%s)", tostring(res.date_range or "Today"))
		else
			statusLabel.Text = "Failed to fetch funnel report."
		end
		if modal.IsOpen() and activeTab == "Funnels" then
			renderActiveTab()
		end
	end)
end

inspectUser = function(query: any)
	fetchToken += 1
	local myToken = fetchToken
	lastSearchQuery = tostring(query or "")
	activeTab = "Inspector"
	updateTabStyles()
	isBusy = true
	statusLabel.Text = "Querying DataStore (read-only) for " .. lastSearchQuery .. "..."
	task.spawn(function()
		local ok, res = pcall(function()
			return Remotes.GetFunction(Remotes.Functions.AdminInspectUser):InvokeServer(query)
		end)
		if myToken ~= fetchToken then
			return
		end
		isBusy = false
		if ok and type(res) == "table" then
			lastInspected = res
			if res.Ok and res.Data then
				statusLabel.Text = string.format("Inspected %s (@%s • %d) [%s]", res.Data.DisplayName, res.Data.Username, res.Data.UserId, res.Data.Status)
			else
				statusLabel.Text = tostring(res.Error or "Lookup failed.")
			end
		else
			lastInspected = { Ok = false, Error = "Remote invoke failed." }
			statusLabel.Text = "DataStore lookup failed."
		end
		if modal.IsOpen() and activeTab == "Inspector" then
			renderActiveTab()
		end
	end)
end

local function renderOverviewTab()
	local ov = lastOverview
	if not ov or not ov.LiveSummary then
		addKeyValueBlock("Server Analytics", { "Loading live metrics... tap Refresh if empty." }, 1)
		return
	end
	local s = ov.LiveSummary
	addSectionHeader("LIVE SERVER KPI SUMMARY", 1)
	addMetricGrid({
		{ Label = "ONLINE PLAYERS", Value = tostring(ov.PlayerCount or 0), Accent = C.LacquerRed },
		{ Label = "AVG PLAYTIME (TOTAL)", Value = string.format("%.1f min", s.AvgPlaytimeMin or 0), Accent = C.DeepGreen },
		{ Label = "TOTAL PLAYTIME", Value = string.format("%.1f min", s.TotalPlaytimeMin or 0), Accent = C.DeepGreen },
		{ Label = "AVG SESSION TIME", Value = string.format("%.1f min", s.AvgSessionMin or 0), Accent = C.Charcoal },
		{ Label = "AVG CASH / USER", Value = EconomyConfig.FormatCash(s.AvgCash or 0), Accent = C.GoldShadow },
		{ Label = "TOTAL SERVER CASH", Value = EconomyConfig.FormatCash(s.TotalCash or 0), Accent = C.GoldShadow },
		{ Label = "AVG INCOME / MIN", Value = EconomyConfig.FormatCash(s.AvgCashPerMin or 0) .. "/m", Accent = C.DeepGreen },
		{ Label = "CUSTOMERS SERVED", Value = EconomyConfig.FormatNumber(s.TotalCustomersServed or 0), Accent = C.LacquerRed },
		{ Label = "AVG CUST / USER", Value = EconomyConfig.FormatNumber(s.AvgCustomersPerUser or 0), Accent = C.LacquerRed },
		{ Label = "DISHES SERVED", Value = EconomyConfig.FormatNumber(s.TotalDishesServed or 0), Accent = C.Charcoal },
		{ Label = "AVG PADS UNLOCKED", Value = string.format("%.1f / 46", s.AvgPadsUnlocked or 0), Accent = C.DeepGreen },
		{ Label = "TOTAL 5→1 MERGES", Value = EconomyConfig.FormatNumber(s.TotalMerges or 0), Accent = C.GoldShadow },
	}, 2)

	local fc = s.FloorCounts or { F1 = 0, F2 = 0, F3 = 0 }
	addKeyValueBlock("PROGRESSION & ONBOARDING SNAPSHOT", {
		string.format("Tutorial Completed: %d%% of live players", s.TutorialCompletedPct or 0),
		string.format("Floor Distribution:  Floor 1 = %d  |  Floor 2 = %d  |  Floor 3 = %d", fc.F1 or 0, fc.F2 or 0, fc.F3 or 0),
		string.format("Server Uptime: %s  (Tip: Use 'User DataStore' tab to inspect ANY offline player's saved profile!)", formatDuration(ov.ServerUptimeSec)),
	}, 3)
end

local function renderPlayersTab()
	local ov = lastOverview
	local list = if ov then ov.LivePlayers else nil
	if not list or #list == 0 then
		addKeyValueBlock("Live Players", { "No players currently loaded on this server." }, 1)
		return
	end
	addSectionHeader(string.format("LIVE PLAYERS ON SERVER (%d)", #list), 1)
	for i, p in ipairs(list) do
		local card = addCard("Player_" .. tostring(p.UserId), 94, i + 1)
		UITheme.Text(card, {
			Name = "Name",
			Text = string.format("%s (@%s • ID %d)  |  Plot #%s  |  F%d", p.DisplayName, p.Username, p.UserId, tostring(p.PlotIndex or "-"), p.HighestFloor or 1),
			Size = UDim2.new(1, -124, 0, 22),
			Position = UDim2.fromOffset(12, 8),
			Display = true,
			Color = C.LacquerRed,
			XAlign = Enum.TextXAlignment.Left,
			TextSize = 15,
			Scaled = true,
			ZIndex = 4,
		})
		UITheme.Text(card, {
			Name = "Stats1",
			Text = string.format(
				"Cash: %s (%s/m)   •   Customers: %s   •   Pads: %d/46   •   Merges: %d",
				EconomyConfig.FormatCash(p.Cash or 0),
				EconomyConfig.FormatCash(p.RollingCashPerMin or 0),
				EconomyConfig.FormatNumber(p.TotalCustomersServed or 0),
				p.UniquePadsUnlocked or 0,
				p.TotalMerges or 0
			),
			Size = UDim2.new(1, -124, 0, 22),
			Position = UDim2.fromOffset(12, 34),
			Display = false,
			Color = C.Charcoal,
			XAlign = Enum.TextXAlignment.Left,
			TextSize = 13,
			Scaled = true,
			ZIndex = 4,
		})
		UITheme.Text(card, {
			Name = "Stats2",
			Text = string.format(
				"Playtime: %s total (%s session)   •   ★%.1f   •   Tut: %s   •   A/B: %s",
				formatDuration(p.TotalPlaytimeSec),
				formatDuration(p.SessionSec),
				p.StarRating or 3.0,
				if p.TutorialCompleted then "Done" else "Active",
				tostring(p.CohortTag or "-")
			),
			Size = UDim2.new(1, -124, 0, 22),
			Position = UDim2.fromOffset(12, 60),
			Display = false,
			Color = C.LockedSlate,
			XAlign = Enum.TextXAlignment.Left,
			TextSize = 12,
			Scaled = true,
			ZIndex = 4,
		})

		local inspectBtn = UITheme.Button(card, {
			Name = "Inspect",
			Size = UDim2.fromOffset(96, 62),
			Position = UDim2.new(1, -10, 0.5, 0),
			Anchor = Vector2.new(1, 0.5),
			Color = C.ImperialGold,
			LipColor = C.GoldShadow,
			Text = "Inspect",
			TextColor = C.Charcoal,
			TextSize = 15,
			ZIndex = 5,
		})
		local uid = p.UserId
		inspectBtn.Button.Activated:Connect(function()
			inspectUser(uid)
		end)
	end
end

local function formatSortedMapLines(tbl: { [string]: any }?, formatter: (string, any) -> string, maxItems: number?): { string }
	if type(tbl) ~= "table" then
		return {}
	end
	local entries: { { K: string, V: any } } = {}
	for k, v in pairs(tbl) do
		table.insert(entries, { K = tostring(k), V = v })
	end
	table.sort(entries, function(a, b)
		if type(a.V) == "number" and type(b.V) == "number" and a.V ~= b.V then
			return a.V > b.V
		end
		return a.K < b.K
	end)
	local out: { string } = {}
	local cap = maxItems or 50
	for i = 1, math.min(#entries, cap) do
		table.insert(out, formatter(entries[i].K, entries[i].V))
	end
	return out
end

local function renderFunnelsTab()
	addSectionHeader("SELECT A/B EXPERIMENT (LIVE + ENDED SESSIONS)", 1)

	-- Experiment selector chips
	local chipRow = UITheme.Frame(contentScroll, "ExpChips", UDim2.new(1, 0, 0, 0), nil, nil, 3)
	chipRow.AutomaticSize = Enum.AutomaticSize.Y
	chipRow.LayoutOrder = 2
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.fromOffset(102, 42)
	grid.CellPadding = UDim2.fromOffset(6, 6)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = chipRow

	for idx, expDef in ipairs(ExperimentConfig.Definitions) do
		local shortId = string.sub(expDef.Id, 1, 6)
		local isSel = expDef.Id == selectedExpId
		local chip = UITheme.Button(chipRow, {
			Name = shortId,
			Size = UDim2.fromOffset(102, 42),
			Color = if isSel then C.ImperialGold else C.LacquerRed,
			LipColor = if isSel then C.GoldShadow else C.DeepRed,
			Text = shortId,
			TextColor = if isSel then C.Charcoal else C.WarmCream,
			TextSize = 14,
			LayoutOrder = idx,
			ZIndex = 4,
		})
		local expId = expDef.Id
		chip.Button.Activated:Connect(function()
			selectedExpId = expId
			renderActiveTab()
		end)
	end

	local expReport = if lastFunnels and lastFunnels.experiments then lastFunnels.experiments[selectedExpId] else nil
	local cohorts = if expReport then expReport.cohorts else nil
	if not cohorts or next(cohorts) == nil then
		addKeyValueBlock(selectedExpId, {
			"No players enrolled in this experiment on this server yet.",
			"Each player enrolls in 2 non-conflicting experiments (1 from EXP-01/02/03/07 + 1 from EXP-04/05/06). Check another EXP chip above!",
		}, 3)
		return
	end

	local order = 3
	local variantKeys: { string } = {}
	for k in pairs(cohorts) do
		table.insert(variantKeys, k)
	end
	table.sort(variantKeys)

	for _, variant in ipairs(variantKeys) do
		local c = cohorts[variant]
		local tut = c.tutorial or {}
		local pads = c.pads or {}
		local floors = c.floors or {}
		local merges = c.merges or {}
		local acts = c.activities or {}

		local coreLines = {
			string.format("Players: %d  |  Median Session: %.2f min  |  Retention: 5m=%.0f%%  15m=%.0f%%  30m=%.0f%%", c.players or 0, c.median_session_min or 0, c.retention_5m_pct or 0, c.retention_15m_pct or 0, c.retention_30m_pct or 0),
			string.format("Kitchen Stall: %.1f%% (%.1fs avg)  |  Gamepass Conv: %.1f%%  |  ARPDAU: %.1f R$", c.supply_idle_downtime_pct or 0, c.avg_kitchen_stall_sec or 0, c.gamepass_conversion_pct or 0, c.arpdau_robux or 0),
			string.format("Tutorial: Completed %.1f%%  |  Skipped %.1f%%  |  Median Duration: %.1fs", tut.completion_pct or 0, tut.skip_pct or 0, tut.median_completion_sec or 0),
		}
		-- Tutorial step reach %
		local stepParts: { string } = {}
		local stepMap = tut.step_reach_pct or {}
		for sIdx = 1, 8 do
			local val = stepMap["step_" .. tostring(sIdx)]
			if val ~= nil then
				table.insert(stepParts, string.format("S%d:%.0f%%", sIdx, val))
			end
		end
		if #stepParts > 0 then
			table.insert(coreLines, "Tutorial Step Funnel: " .. table.concat(stepParts, "  →  "))
		end

		-- Floor unlock %
		local floorParts = formatSortedMapLines(floors.unlock_pct, function(k, pct)
			local tMin = if floors.median_time_to_unlock_min then (floors.median_time_to_unlock_min[k] or 0) else 0
			return string.format("%s: %.0f%% (%.1fm)", k, pct, tMin)
		end, 10)
		table.insert(coreLines, "Floor/Zone Unlocks: " .. (if #floorParts > 0 then table.concat(floorParts, "  |  ") else "None yet"))

		-- Merge stats
		local supTiers = formatSortedMapLines(merges.supplier_merges_by_tier, function(k, cnt)
			return string.format("%s=%d", k, cnt)
		end, 13)
		local staffRoles = formatSortedMapLines(merges.staff_merges_by_role, function(k, cnt)
			return string.format("%s=%d", k, cnt)
		end, 4)
		table.insert(coreLines, string.format(
			"Merges: %d total (%.2f/player, %d cascades, %.2f/min)  |  Suppliers: %s  |  Staff: %s",
			merges.total_merges or 0,
			merges.avg_merges_per_player or 0,
			merges.cascade_merges_total or 0,
			c.avg_merges_per_min or 0,
			if #supTiers > 0 then table.concat(supTiers, ", ") else "None",
			if #staffRoles > 0 then table.concat(staffRoles, ", ") else "None"
		))

		-- Activities
		local actLines = formatSortedMapLines(acts.participation_pct, function(k, pct)
			local cnt = if acts.event_counts then (acts.event_counts[k] or 0) else 0
			return string.format("%s: %.0f%% (%d)", k, pct, cnt)
		end, 12)
		table.insert(coreLines, "Active Gameplay: " .. (if #actLines > 0 then table.concat(actLines, "  |  ") else "None yet"))

		-- Per-button pad purchase %
		local padLines = formatSortedMapLines(pads.purchase_pct_by_pad, function(padId, pct)
			local cnt = if pads.purchase_count_by_pad then (pads.purchase_count_by_pad[padId] or 0) else 0
			return string.format("  • %s — %.0f%% of players (%d total buys)", padId, pct, cnt)
		end, 62)
		table.insert(coreLines, string.format("Upgrade Buttons Bought (Avg %.1f unique pads/player):", pads.avg_unique_pads_unlocked or 0))
		if #padLines == 0 then
			table.insert(coreLines, "  (No buttons purchased in this cohort yet)")
		else
			for _, pl in ipairs(padLines) do
				table.insert(coreLines, pl)
			end
		end

		addKeyValueBlock(string.format("%s  —  COHORT %s", selectedExpId, variant), coreLines, order)
		order += 1
	end
end

local function renderInspectorTab()
	-- Search bar card
	local searchCard = addCard("SearchCard", 72, 1, C.CardIvory)
	local box = Instance.new("TextBox")
	box.Name = "QueryBox"
	box.Size = UDim2.new(1, -138, 0, 48)
	box.Position = UDim2.fromOffset(12, 12)
	box.BackgroundColor3 = C.WarmCream
	box.TextColor3 = C.Charcoal
	box.PlaceholderColor3 = C.DisabledShade
	box.PlaceholderText = "Enter Roblox UserId or Username (online OR offline)..."
	box.Text = lastSearchQuery
	box.FontFace = UITheme.FontBody
	box.TextSize = 15
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.ClearTextOnFocus = false
	box.ZIndex = 4
	box.Parent = searchCard
	UITheme.Corner(box, 10)
	UITheme.Stroke(box, 2, C.Charcoal)

	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = box

	local goBtn = UITheme.Button(searchCard, {
		Name = "LookupBtn",
		Size = UDim2.fromOffset(108, 52),
		Position = UDim2.new(1, -12, 0.5, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.Green,
		LipColor = C.DeepGreen,
		Text = "Lookup",
		TextColor = C.Charcoal,
		TextSize = 16,
		ZIndex = 5,
	})
	goBtn.Button.Activated:Connect(function()
		inspectUser(box.Text)
	end)
	box.FocusLost:Connect(function(enterPressed: boolean)
		if enterPressed and box.Text ~= "" then
			inspectUser(box.Text)
		end
	end)

	-- Quick-pick online player chips
	if lastOverview and lastOverview.LivePlayers and #lastOverview.LivePlayers > 0 then
		local qWrap = UITheme.Frame(contentScroll, "QuickPick", UDim2.new(1, 0, 0, 0), nil, nil, 3)
		qWrap.AutomaticSize = Enum.AutomaticSize.Y
		qWrap.LayoutOrder = 2
		local qGrid = Instance.new("UIGridLayout")
		qGrid.CellSize = UDim2.fromOffset(145, 38)
		qGrid.CellPadding = UDim2.fromOffset(6, 6)
		qGrid.SortOrder = Enum.SortOrder.LayoutOrder
		qGrid.Parent = qWrap

		for idx, p in ipairs(lastOverview.LivePlayers) do
			local btn = UITheme.Button(qWrap, {
				Name = "QP_" .. tostring(p.UserId),
				Size = UDim2.fromOffset(145, 38),
				Color = C.LacquerRed,
				LipColor = C.DeepRed,
				Text = "@" .. tostring(p.Username),
				TextColor = C.WarmCream,
				TextSize = 13,
				LayoutOrder = idx,
				ZIndex = 4,
			})
			local uid = p.UserId
			btn.Button.Activated:Connect(function()
				inspectUser(uid)
			end)
		end
	end

	if not lastInspected then
		addKeyValueBlock("ANY-USER DATASTORE INSPECTOR (READ-ONLY)", {
			"Search any Roblox UserId or Username above, or click a live player chip to inspect their complete DataStore record.",
			"Works for BOTH online players and offline players (reads User_{UserId} without touching session locks!).",
		}, 3)
		return
	end

	if not lastInspected.Ok or not lastInspected.Data then
		addKeyValueBlock("LOOKUP RESULT", { tostring(lastInspected.Error or "No DataStore record found.") }, 3)
		return
	end

	local d = lastInspected.Data
	addSectionHeader(string.format("%s (@%s • ID %d) — [%s]", d.DisplayName, d.Username, d.UserId, d.Status), 3)

	addMetricGrid({
		{ Label = "CASH ON HAND", Value = EconomyConfig.FormatCash(d.Cash or 0), Accent = C.GoldShadow },
		{ Label = "LIFETIME EARNED", Value = EconomyConfig.FormatCash(d.LifetimeCashEarned or 0), Accent = C.DeepGreen },
		{ Label = "ROLLING $/MIN", Value = EconomyConfig.FormatCash(d.RollingCashPerMin or 0) .. "/m", Accent = C.DeepGreen },
		{ Label = "TOTAL PLAYTIME", Value = formatDuration(d.TotalPlaytimeSec), Accent = C.LacquerRed },
		{ Label = "TODAY PLAYTIME", Value = formatDuration(d.PlaytimeTodaySec), Accent = C.Charcoal },
		{ Label = "SESSIONS", Value = tostring(d.SessionsCount or 0), Accent = C.Charcoal },
		{ Label = "CUSTOMERS SERVED", Value = EconomyConfig.FormatNumber(d.TotalCustomersServed or 0), Accent = C.LacquerRed },
		{ Label = "DISHES SERVED", Value = EconomyConfig.FormatNumber(d.TotalDishesServed or 0), Accent = C.Charcoal },
		{ Label = "STAR RATING", Value = string.format("★%.1f (%d rev)", d.StarRating or 3.0, d.ReviewCount or 0), Accent = C.GoldShadow },
		{ Label = "PADS UNLOCKED", Value = string.format("%d / %d (F%d)", d.UniquePadsUnlocked or 0, d.TotalPadsAvailable or 46, d.HighestFloor or 1), Accent = C.DeepGreen },
		{ Label = "TOTAL MERGES", Value = EconomyConfig.FormatNumber(d.TotalMerges or 0), Accent = C.GoldShadow },
		{ Label = "POTS / SPICE", Value = string.format("%d/5 Pots • %d🔥", d.PotsDiscovered or 1, d.SpiceBestStreak or 0), Accent = C.LacquerRed },
	}, 4)

	addKeyValueBlock("ACCOUNT, TUTORIAL, GAMEPASSES & A/B COHORTS", {
		string.format("Status: %s  |  Plot: %s  |  Session Time: %s", d.Status, tostring(d.PlotIndex or "Offline"), formatDuration(d.SessionSec)),
		string.format("First Join: %s  |  Last Save: %s", formatUnixDate(d.FirstJoinUnix), formatUnixDate(d.LastLogoutUnix)),
		string.format("Cashier Pending: %s  |  Kitchen Supplies: %s  |  Star XP: %d", EconomyConfig.FormatCash(d.PendingCashAtCashier or 0), EconomyConfig.FormatNumber(d.SuppliesInKitchen or 0), d.StarXP or 0),
		string.format("Tutorial: %s (Step %d)  |  Gamepasses: %s", if d.TutorialCompleted then "Completed" else "In Progress", d.TutorialStep or 1, if #(d.GamepassesOwned or {}) > 0 then table.concat(d.GamepassesOwned, ", ") else "None"),
		"Experiments: " .. table.concat(formatSortedMapLines(d.Experiments, function(k, v)
			return string.format("%s=%s", k, tostring(v))
		end, 12), "  |  "),
	}, 5)

	-- Fleet & Staff
	local fleetLines: { string } = {}
	local supParts: { string } = {}
	for _, s in ipairs(d.Suppliers or {}) do
		table.insert(supParts, string.format("Lv%d %s ×%d", s.Tier, s.Name, s.Count))
	end
	table.insert(fleetLines, "Suppliers (Max Lv" .. tostring(d.HighestSupplierTier or 1) .. "): " .. (if #supParts > 0 then table.concat(supParts, ", ") else "None"))
	for _, role in ipairs({ "Cook", "Server", "Manager", "Performer" }) do
		local st = d.Staff and d.Staff[role]
		if st then
			table.insert(fleetLines, string.format("Staff %s (Max Lv%d, %d units): %s", role, st.HighestTier or 0, st.TotalUnits or 0, st.Breakdown or "None"))
		end
	end
	addKeyValueBlock("SUPPLIER FLEET & STAFF ROSTER", fleetLines, 6)

	-- Activities & Top Dishes
	local actLines = formatSortedMapLines(d.ActivityCounts, function(k, cnt)
		return string.format("%s: %d", k, cnt)
	end, 15)
	local dishParts: { string } = {}
	for _, dish in ipairs(d.TopDishes or {}) do
		table.insert(dishParts, string.format("%s (%d)", dish.DishName, dish.Servings))
	end
	addKeyValueBlock("LIFETIME ACTIVITIES & TOP DISHES SERVED", {
		"Activities: " .. (if #actLines > 0 then table.concat(actLines, "  |  ") else "None recorded yet"),
		"Top Dishes: " .. (if #dishParts > 0 then table.concat(dishParts, ", ") else "None served yet"),
	}, 7)

	-- Unlocked Pads & Spawner Buys
	local spawnerParts: { string } = {}
	for _, sp in ipairs(d.SpawnerBuys or {}) do
		table.insert(spawnerParts, string.format("%s ×%d", sp.Name, sp.Count))
	end
	local padLines: { string } = {
		"Spawner Hires: " .. (if #spawnerParts > 0 then table.concat(spawnerParts, ", ") else "None"),
		string.format("Unlocked Pads (%d / 46):", #(d.UnlockedPadsList or {})),
	}
	for _, item in ipairs(d.UnlockedPadsList or {}) do
		table.insert(padLines, "  ✓ " .. item)
	end
	addKeyValueBlock("PURCHASED UPGRADES & SPAWNERS", padLines, 8)
end

renderActiveTab = function()
	clearContent()
	if activeTab == "Overview" then
		renderOverviewTab()
	elseif activeTab == "Players" then
		renderPlayersTab()
	elseif activeTab == "Funnels" then
		renderFunnelsTab()
	elseif activeTab == "Inspector" then
		renderInspectorTab()
	end
end

local function refreshCurrentTab()
	if activeTab == "Funnels" then
		fetchFunnels()
	elseif activeTab == "Inspector" and lastSearchQuery ~= "" then
		inspectUser(lastSearchQuery)
	else
		fetchOverview()
	end
end

local function openPanel()
	if not authorized then
		return
	end
	modal.Open()
	updateTabStyles()
	if activeTab == "Funnels" then
		fetchFunnels()
	else
		fetchOverview()
	end
end

function AdminPanelController.Init(rootGui: ScreenGui)
	rootGuiRef = rootGui

	-- Hidden until server confirms IsAdmin == true
	openButton = UITheme.Button(rootGui, {
		Name = "AdminPanelButton",
		Size = UDim2.fromOffset(112, 54),
		Position = UDim2.new(1, -16, 0, 72),
		Anchor = Vector2.new(1, 0),
		Color = C.Charcoal,
		LipColor = C.SlateShade,
		GoldTrim = true,
		Text = "🛡 ADMIN",
		TextColor = C.ImperialGold,
		TextSize = 15,
		ZIndex = 12,
	})
	openButton.Holder.Visible = false
	openButton.Button.Activated:Connect(function()
		if modal.IsOpen() then
			modal.Close()
		else
			openPanel()
		end
	end)

	modal = UITheme.CreateModal(rootGui, "AdminAnalyticsModal", Vector2.new(780, 560), 30)
	local panel = modal.Panel

	-- Header bar (64px tall so Refresh & Close buttons meet >= 62 design px / >= 52 real px mobile touch rule!)
	local header = UITheme.Frame(panel, "Header", UDim2.new(1, -24, 0, 64), UDim2.fromOffset(12, 10), C.LacquerRed, 3)
	UITheme.Corner(header, 12)
	UITheme.Stroke(header, 2, C.Charcoal)

	UITheme.Text(header, {
		Name = "Title",
		Text = "🛡 OWNER ANALYTICS & DATASTORE INSPECTOR",
		Size = UDim2.new(1, -200, 1, 0),
		Position = UDim2.fromOffset(14, 0),
		Display = true,
		Color = C.ImperialGold,
		XAlign = Enum.TextXAlignment.Left,
		TextSize = 18,
		Scaled = true,
		Outline = 2,
		ZIndex = 4,
	})

	local refreshBtn = UITheme.Button(header, {
		Name = "Refresh",
		Size = UDim2.fromOffset(102, 56),
		Position = UDim2.new(1, -76, 0.5, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.Green,
		LipColor = C.DeepGreen,
		Text = "↻ Refresh",
		TextColor = C.Charcoal,
		TextSize = 14,
		ZIndex = 5,
	})
	refreshBtn.Button.Activated:Connect(refreshCurrentTab)

	local closeBtn = UITheme.Button(header, {
		Name = "Close",
		Size = UDim2.fromOffset(62, 56),
		Position = UDim2.new(1, -6, 0.5, 0),
		Anchor = Vector2.new(1, 0.5),
		Color = C.ImperialGold,
		LipColor = C.GoldShadow,
		Text = "✕",
		TextColor = C.Charcoal,
		TextSize = 20,
		ZIndex = 5,
	})
	closeBtn.Button.Activated:Connect(function()
		modal.Close()
	end)

	-- Tab bar
	local tabBar = UITheme.Frame(panel, "TabBar", UDim2.new(1, -24, 0, 52), UDim2.fromOffset(12, 82), nil, 3)
	local tabLayout = Instance.new("UIListLayout")
	tabLayout.FillDirection = Enum.FillDirection.Horizontal
	tabLayout.SortOrder = Enum.SortOrder.LayoutOrder
	tabLayout.Padding = UDim.new(0, 8)
	tabLayout.Parent = tabBar

	for i, tab in ipairs(TABS) do
		local btn = UITheme.Button(tabBar, {
			Name = "Tab_" .. tab.Id,
			Size = UDim2.new(0.24, -4, 1, 0),
			Color = C.LacquerRed,
			LipColor = C.DeepRed,
			Text = tab.Label,
			TextColor = C.WarmCream,
			TextSize = 14,
			LayoutOrder = i,
			ZIndex = 4,
		})
		tabButtons[tab.Id] = btn
		local tabId = tab.Id
		btn.Button.Activated:Connect(function()
			fetchToken += 1 -- Cancel any stale in-flight render from a previous tab
			activeTab = tabId
			updateTabStyles()
			if tabId == "Funnels" and not lastFunnels then
				fetchFunnels()
			elseif (tabId == "Overview" or tabId == "Players") and not lastOverview then
				fetchOverview()
			else
				renderActiveTab()
			end
		end)
	end

	-- Live status bar
	statusLabel = UITheme.Text(panel, {
		Name = "Status",
		Text = "Ready • Press F8 anytime to toggle Admin Panel",
		Size = UDim2.new(1, -28, 0, 20),
		Position = UDim2.fromOffset(14, 138),
		Display = false,
		Color = C.LockedSlate,
		XAlign = Enum.TextXAlignment.Left,
		TextSize = 12,
		Scaled = true,
		ZIndex = 3,
	})

	-- Main scrolling body
	contentScroll = Instance.new("ScrollingFrame")
	contentScroll.Name = "ContentScroll"
	contentScroll.Size = UDim2.new(1, -24, 1, -174)
	contentScroll.Position = UDim2.fromOffset(12, 162)
	contentScroll.BackgroundTransparency = 1
	contentScroll.BorderSizePixel = 0
	contentScroll.ScrollBarThickness = 6
	contentScroll.ScrollBarImageColor3 = C.LacquerRed
	contentScroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	contentScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	contentScroll.ZIndex = 3
	contentScroll.Parent = panel

	local cPad = Instance.new("UIPadding")
	cPad.PaddingTop = UDim.new(0, 4)
	cPad.PaddingBottom = UDim.new(0, 12)
	cPad.PaddingRight = UDim.new(0, 8)
	cPad.Parent = contentScroll

	local cList = Instance.new("UIListLayout")
	cList.SortOrder = Enum.SortOrder.LayoutOrder
	cList.Padding = UDim.new(0, 10)
	cList.Parent = contentScroll

	UITheme.OnLayoutChanged(rootGui, function(layout: UITheme.Layout)
		modal.SetSize(Vector2.new(math.min(780, layout.Width - 24), math.min(560, layout.Height - 28)))
		-- Low Fix: On narrow portrait phones, tuck ADMIN button cleanly below both top-right pills (Stars + Guests)!
		openButton.Holder.Position = if layout.Narrow
			then UDim2.new(1, -12, 0, 122)
			else UDim2.new(1, -16, 0, 72)
	end)

	-- PC Hotkey: F8 toggles Admin Panel (admins only)
	UserInputService.InputBegan:Connect(function(input: InputObject, gp: boolean)
		if gp or not authorized then
			return
		end
		if input.KeyCode == Enum.KeyCode.F8 then
			if modal.IsOpen() then
				modal.Close()
			else
				openPanel()
			end
		end
	end)
end

function AdminPanelController.SetAuthorized(isAdmin: boolean)
	authorized = isAdmin == true
	if openButton then
		openButton.Holder.Visible = authorized
	end
	if not authorized and modal and modal.IsOpen() then
		modal.Close()
	end
end

return AdminPanelController
