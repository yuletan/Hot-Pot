--!strict
-- Client Table Perks Prompt, 4-LOD Perk Props (Companion Bear Plushie & Birthday Cake) & Pooled Floating Cash Popups

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)
local UITheme = require(script.Parent.UITheme)

local C = UITheme.Colors

local TableVFXController = {}

local MAX_POOLED_POPUPS = 15 -- GDD §9: Pooled floating cash popups capped at 15 simultaneous per plot
local popupPool: { Part } = {}
local popupCursor = 1
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local perkBtnContainer: Frame
local perkCount = 0
local maxPerks = 3
local perkOrder = 0
local perkPropsFolder: Folder
local activePlotIndex: number? = nil

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

local PERK_DISPLAY: { [string]: { Name: string, Icon: string, Glyph: string } } = {
	FoamSkim = { Name = "Foam Skim!", Icon = "perk_foam_skim", Glyph = "🥄" },
	BrothRefill = { Name = "Broth Refill!", Icon = "perk_broth_refill", Glyph = "🫖" },
	BoilOverSave = { Name = "Boil-Over Save!", Icon = "perk_boil_over", Glyph = "♨️" },
	CompanionBear = { Name = "Companion Bear!", Icon = "perk_bear_plushie", Glyph = "🧸" },
	BirthdaySwarm = { Name = "Birthday Swarm!", Icon = "perk_birthday_swarm", Glyph = "🎂" },
}

-- Maps active optional table perk types to canonical Batch C 3D prop models
local PERK_PROP_ASSET: { [string]: string } = {
	CompanionBear = "Prop_CompanionBearPlushie",
	BirthdaySwarm = "Prop_BirthdayCake",
}

function TableVFXController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
	UITheme.SetLowFX(enabled)
end

function TableVFXController.SetMyPlotIndex(plotIdx: number?)
	activePlotIndex = plotIdx
end

local function spawnTablePerkProp(perkId: string, perkType: string, tableId: string?): Instance?
	local assetId = PERK_PROP_ASSET[perkType]
	if not assetId or not activePlotIndex or not tableId then
		return nil
	end
	local info = PLOT_LAYOUT[activePlotIndex]
	local pad = PadConfig.ById[tableId]
	if not info or not pad then
		return nil
	end

	local yaw = if info.Side == 1 then 0 else math.pi
	local origin = CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)
	local anchor = PadConfig.GetTableAnchor(pad)
	local tableTopY = if pad.RoomType == "Presidential" then 4.61 elseif pad.RoomType == "Banquet" then 3.41 elseif pad.RoomType == "VIP" then 3.11 else 3.01
	local propCF = origin * CFrame.new(anchor[1] - 1.8, anchor[2] + tableTopY, anchor[3] - 1.6)

	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local lod = AssetCatalog.GetPreferredLOD(lowFXMode, isTouchOnly)
	local template = AssetCatalog.FindTemplate(assetFolder, assetId, lod :: any)
	if template and template:IsA("Model") then
		local clone = template:Clone()
		clone.Name = "PerkProp_" .. perkId
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
			end
		end
		clone:PivotTo(propCF)
		clone.Parent = perkPropsFolder
		return clone
	end

	local entry = AssetCatalog.Get(assetId)
	local sz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(2.5, 3.2, 2.5)
	local p = Instance.new("Part")
	p.Name = "PerkProp_" .. perkId
	p.Size = sz
	p.CFrame = propCF * CFrame.new(0, sz.Y * 0.5, 0)
	p.Anchored = true
	p.CanCollide = false
	p.Color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("F5B841")
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = perkPropsFolder
	return p
end

local function spawnCashPopup(worldPos: Vector3, label: string)
	if lowFXMode then
		return
	end
	local anchor = popupPool[popupCursor]
	popupCursor = (popupCursor % MAX_POOLED_POPUPS) + 1

	local bb = anchor:FindFirstChildOfClass("BillboardGui")
	local txt = if bb then bb:FindFirstChildOfClass("TextLabel") else nil
	if not bb or not txt then
		return
	end

	anchor.CFrame = CFrame.new(worldPos)
	txt.Text = label
	txt.TextTransparency = 0
	bb.Enabled = true

	local rise = TweenService:Create(anchor, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		CFrame = CFrame.new(worldPos + Vector3.new(0, 4.2, 0)),
	})
	local fade = TweenService:Create(txt, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		TextTransparency = 1,
	})
	rise:Play()
	fade:Play()
	fade.Completed:Once(function(state: Enum.PlaybackState)
		-- A reused pooled popup cancels the old tween; only a finished one hides it.
		if state == Enum.PlaybackState.Completed then
			bb.Enabled = false
		end
	end)
end

function TableVFXController.Init(rootGui: ScreenGui)
	-- Pre-allocate 15 pooled floating cash popup anchors (zero runtime GC churn!)
	local poolFolder = Instance.new("Folder")
	poolFolder.Name = "ClientPopupPool"
	poolFolder.Parent = Workspace

	perkPropsFolder = Instance.new("Folder")
	perkPropsFolder.Name = "ClientPerkProps"
	perkPropsFolder.Parent = Workspace

	for i = 1, MAX_POOLED_POPUPS do
		local p = Instance.new("Part")
		p.Name = "CashPopup_" .. tostring(i)
		p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.Parent = poolFolder

		local bb = Instance.new("BillboardGui")
		bb.Size = UDim2.fromOffset(140, 38)
		bb.AlwaysOnTop = true
		bb.Enabled = false
		bb.Parent = p

		local txt = Instance.new("TextLabel")
		txt.Size = UDim2.fromScale(1, 1)
		txt.BackgroundTransparency = 1
		txt.FontFace = UITheme.FontDisplay
		txt.TextColor3 = C.Green
		txt.TextStrokeColor3 = C.Charcoal
		txt.TextStrokeTransparency = 0
		txt.TextScaled = true
		txt.Parent = bb

		popupPool[i] = p
	end

	-- Right-thumb arc contextual stack for 100% Optional Active Hot Pot Perks (never blocks AFK!)
	perkBtnContainer = UITheme.Frame(rootGui, "OptionalPerkArc", UDim2.fromOffset(214, 222), nil, nil, 6)
	perkBtnContainer.AnchorPoint = Vector2.new(1, 1)

	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = perkBtnContainer

	UITheme.OnLayoutChanged(rootGui, function(screen: UITheme.Layout)
		maxPerks = screen.MaxPerks
		perkBtnContainer.Size = UDim2.fromOffset(214, maxPerks * 66 + (maxPerks - 1) * 6)
		perkBtnContainer.Position = UDim2.new(1, -screen.PerkOffset.X, 1, -screen.PerkOffset.Y)
	end)

	Remotes.GetEvent(Remotes.Events.FloatingCashPopup).OnClientEvent:Connect(function(payload: any)
		if type(payload) == "table" and typeof(payload.WorldPos) == "Vector3" then
			spawnCashPopup(payload.WorldPos, tostring(payload.Label or "+$"))
		end
	end)

	Remotes.GetEvent(Remotes.Events.TablePerkSpawned).OnClientEvent:Connect(function(perk: any)
		if type(perk) ~= "table" or type(perk.PerkId) ~= "string" then
			return
		end
		-- Cap simultaneous optional perk cards so the screen stays open
		if perkCount >= maxPerks then
			return
		end
		perkCount += 1
		perkOrder += 1

		local perkType = tostring(perk.PerkType or "")
		local propInst = spawnTablePerkProp(perk.PerkId, perkType, perk.TableId)
		local display = PERK_DISPLAY[perkType] or { Name = perkType, Icon = "", Glyph = "✨" }

		local slot = UITheme.Frame(perkBtnContainer, perk.PerkId, UDim2.fromOffset(214, 66))
		slot.LayoutOrder = perkOrder

		local card = UITheme.Button(slot, {
			Name = "PerkCard",
			Size = UDim2.fromScale(1, 1),
			Position = UDim2.fromOffset(60, 0),
			Color = C.ImperialGold,
			LipColor = C.GoldShadow,
		})
		UITheme.IconSlot(card.Face, UITheme.ResolveIcon(display.Icon), display.Glyph, 40, UDim2.new(0, 10, 0.5, 0), Vector2.new(0, 0.5))
		card.Label.Text = display.Name
		card.Label.TextColor3 = C.Charcoal
		card.Label.TextXAlignment = Enum.TextXAlignment.Left
		card.Label.Size = UDim2.new(1, -66, 0, 30)
		card.Label.Position = UDim2.fromOffset(58, 3)
		UITheme.Text(card.Face, {
			Size = UDim2.new(1, -66, 0, 22),
			Position = UDim2.fromOffset(58, 33),
			XAlign = Enum.TextXAlignment.Left,
			Display = true,
			Color = C.DeepGreen,
			TextSize = 16,
			Text = string.format("+%d%% Tip", math.floor((perk.TipBonusMult or 0.5) * 100 + 0.5)),
		})
		UITheme.Tween(card.Holder, 0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = UDim2.new() })

		local done = false
		local function cleanup()
			if done then
				return
			end
			done = true
			perkCount -= 1
			slot:Destroy()
			if propInst and propInst.Parent then
				propInst:Destroy()
			end
		end

		card.Button.Activated:Connect(function()
			if done then
				return
			end
			Remotes.GetEvent(Remotes.Events.RequestTriggerTablePerk):FireServer(perk.PerkId)
			cleanup()
		end)

		task.delay(17.5, cleanup)
	end)
end

return TableVFXController
