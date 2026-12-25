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

local TableVFXController = {}

local MAX_POOLED_POPUPS = 15 -- GDD §9: Pooled floating cash popups capped at 15 simultaneous per plot
local popupPool: { Part } = {}
local popupCursor = 1
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local perkBtnContainer: Frame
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

-- Maps active optional table perk types to canonical Batch C 3D prop models
local PERK_PROP_ASSET: { [string]: string } = {
	CompanionBear = "Prop_CompanionBearPlushie",
	BirthdaySwarm = "Prop_BirthdayCake",
}

function TableVFXController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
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
	local template = AssetCatalog.FindTemplate(assetFolder, assetId, lod)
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
	fade.Completed:Once(function()
		bb.Enabled = false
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
		txt.Font = Enum.Font.GothamBlack
		txt.TextColor3 = Color3.fromHex("4EE44E")
		txt.TextStrokeColor3 = Color3.fromHex("1E1514")
		txt.TextStrokeTransparency = 0
		txt.TextScaled = true
		txt.Parent = bb

		popupPool[i] = p
	end

	-- Right-thumb arc contextual stack for 100% Optional Active Hot Pot Perks (never blocks AFK!)
	perkBtnContainer = Instance.new("Frame")
	perkBtnContainer.Name = "OptionalPerkArc"
	perkBtnContainer.Size = UDim2.fromOffset(210, 190)
	perkBtnContainer.Position = UDim2.new(1, -18, 0.50, 0)
	perkBtnContainer.AnchorPoint = Vector2.new(1, 0.5)
	perkBtnContainer.BackgroundTransparency = 1
	perkBtnContainer.Parent = rootGui

	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 8)
	layout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	layout.Parent = perkBtnContainer

	Remotes.GetEvent(Remotes.Events.FloatingCashPopup).OnClientEvent:Connect(function(payload: any)
		if type(payload) == "table" and typeof(payload.WorldPos) == "Vector3" then
			spawnCashPopup(payload.WorldPos, tostring(payload.Label or "+$"))
		end
	end)

	Remotes.GetEvent(Remotes.Events.TablePerkSpawned).OnClientEvent:Connect(function(perk: any)
		if type(perk) ~= "table" or type(perk.PerkId) ~= "string" then
			return
		end
		-- Cap simultaneous optional perk buttons to 3 so screen stays 85%+ open!
		if #perkBtnContainer:GetChildren() > 4 then
			return
		end

		local propInst = spawnTablePerkProp(perk.PerkId, tostring(perk.PerkType or ""), perk.TableId)

		local btn = Instance.new("TextButton")
		btn.Name = perk.PerkId
		btn.Size = UDim2.fromOffset(204, 54) -- >= 52px mobile touch target
		btn.BackgroundColor3 = Color3.fromHex("F5B841")
		btn.Font = Enum.Font.GothamBlack
		btn.TextColor3 = Color3.fromHex("1E1514")
		btn.TextSize = 14
		btn.Text = string.format("%s! (+%d%% Tip)", tostring(perk.PerkType), math.floor((perk.TipBonusMult or 0.5) * 100))
		btn.Parent = perkBtnContainer

		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0, 14)
		c.Parent = btn
		local s = Instance.new("UIStroke")
		s.Color = Color3.fromHex("1E1514")
		s.Thickness = 3
		s.Parent = btn

		local function cleanup()
			if btn.Parent then
				btn:Destroy()
			end
			if propInst and propInst.Parent then
				propInst:Destroy()
			end
		end

		btn.Activated:Connect(function()
			Remotes.GetEvent(Remotes.Events.RequestTriggerTablePerk):FireServer(perk.PerkId)
			cleanup()
		end)

		task.delay(17.5, cleanup)
	end)
end

return TableVFXController
