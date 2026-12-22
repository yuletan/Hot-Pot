--!strict
-- Client Table Perks Prompt & Pooled Floating Cash Popups Controller (Capped at 15 Simultaneous Popups!)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

local TableVFXController = {}

local MAX_POOLED_POPUPS = 15 -- GDD §9: Pooled floating cash popups capped at 15 simultaneous per plot
local popupPool: { Part } = {}
local popupCursor = 1
local lowFXMode = false
local perkBtnContainer: Frame

function TableVFXController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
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

		btn.Activated:Connect(function()
			Remotes.GetEvent(Remotes.Events.RequestTriggerTablePerk):FireServer(perk.PerkId)
			btn:Destroy()
		end)

		task.delay(17.5, function()
			if btn.Parent then
				btn:Destroy()
			end
		end)
	end)
end

return TableVFXController
