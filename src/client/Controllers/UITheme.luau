--!strict
-- UITheme: shared palette, fonts, 3D pills/cards/buttons, modal spring and layout rules.
-- Every controller builds its UI through this module so depth and motion stay consistent.

local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = {}

UITheme.Colors = {
	LacquerRed = Color3.fromHex("8B1E14"),
	DeepRed = Color3.fromHex("56100A"),
	WarmCream = Color3.fromHex("FFF8EE"),
	CardIvory = Color3.fromHex("FFFDF8"),
	CreamShade = Color3.fromHex("D9C3A0"),
	ImperialGold = Color3.fromHex("F5B841"),
	GoldShadow = Color3.fromHex("B87D14"),
	Green = Color3.fromHex("4EE44E"),
	DeepGreen = Color3.fromHex("1F8A2E"),
	Charcoal = Color3.fromHex("1E1514"),
	LockedSlate = Color3.fromHex("3B302F"),
	SlateShade = Color3.fromHex("221B1A"),
	Disabled = Color3.fromHex("B4ADA7"),
	DisabledShade = Color3.fromHex("857D77"),
}
local C = UITheme.Colors

UITheme.FontDisplay = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)
UITheme.FontBody = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.SemiBold)

-- The root ScreenGui can scale down to 0.85, so 62 design px is still >= 52 real px.
UITheme.MIN_TOUCH = 62
UITheme.SCRIM_TRANSPARENCY = 0.45

local LIP = 5

-- Paste uploaded Gate A image ids here, keyed by the ids in assets/icons/manifest.json,
-- e.g. nav_index = "rbxassetid://123456". A missing or empty id shows the glyph fallback.
UITheme.Icons = {} :: { [string]: string }

function UITheme.ResolveIcon(key: string): string
	return UITheme.Icons[key] or ""
end

---------------------------------------------------------------------------
-- LowFX
---------------------------------------------------------------------------
local lowFX = false
local lowFXListeners: { (boolean) -> () } = {}

function UITheme.IsLowFX(): boolean
	return lowFX
end

function UITheme.SetLowFX(enabled: boolean)
	if lowFX == enabled then
		return
	end
	lowFX = enabled
	for _, listener in lowFXListeners do
		task.spawn(listener, enabled)
	end
end

-- Register once per controller (not per card): listeners live for the whole session.
function UITheme.OnLowFXChanged(listener: (boolean) -> ())
	table.insert(lowFXListeners, listener)
end

---------------------------------------------------------------------------
-- Primitives
---------------------------------------------------------------------------
function UITheme.Tween(inst: Instance, seconds: number, style: Enum.EasingStyle, dir: Enum.EasingDirection, goal: { [string]: any }): Tween
	local tween = TweenService:Create(inst, TweenInfo.new(seconds, style, dir), goal)
	tween:Play()
	return tween
end

function UITheme.Corner(inst: Instance, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = if radius < 0 then UDim.new(0.5, 0) else UDim.new(0, radius)
	corner.Parent = inst
end

function UITheme.Stroke(inst: Instance, thickness: number?, color: Color3?): UIStroke
	local stroke = Instance.new("UIStroke")
	stroke.Color = color or C.Charcoal
	stroke.Thickness = thickness or 2.5
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Parent = inst
	return stroke
end

function UITheme.Frame(parent: Instance, name: string, size: UDim2, position: UDim2?, color: Color3?, zindex: number?): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.Size = size
	frame.Position = position or UDim2.new()
	frame.BorderSizePixel = 0
	if color then
		frame.BackgroundColor3 = color
	else
		frame.BackgroundTransparency = 1
	end
	frame.ZIndex = zindex or 1
	frame.Parent = parent
	return frame
end

export type TextProps = {
	Name: string?,
	Text: string?,
	Size: UDim2?,
	Position: UDim2?,
	Anchor: Vector2?,
	Color: Color3?,
	TextSize: number?,
	Display: boolean?, -- true = Montserrat ExtraBold, otherwise BuilderSans SemiBold
	XAlign: Enum.TextXAlignment?,
	Wrapped: boolean?,
	Scaled: boolean?, -- shrink to fit, capped at TextSize
	Outline: number?, -- text outline thickness
	ZIndex: number?,
}

function UITheme.Text(parent: Instance, props: TextProps): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = props.Name or "Text"
	label.BackgroundTransparency = 1
	label.Size = props.Size or UDim2.fromScale(1, 1)
	label.Position = props.Position or UDim2.new()
	label.AnchorPoint = props.Anchor or Vector2.zero
	label.FontFace = if props.Display then UITheme.FontDisplay else UITheme.FontBody
	label.TextColor3 = props.Color or C.Charcoal
	label.TextSize = props.TextSize or 15
	label.TextXAlignment = props.XAlign or Enum.TextXAlignment.Center
	label.TextWrapped = props.Wrapped == true
	label.Text = props.Text or ""
	label.ZIndex = props.ZIndex or 3
	if props.Scaled then
		label.TextScaled = true
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = props.TextSize or 15
		limit.MinTextSize = 8
		limit.Parent = label
	end
	if props.Outline then
		local stroke = Instance.new("UIStroke")
		stroke.Color = C.Charcoal
		stroke.Thickness = props.Outline
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
		stroke.Parent = label
	end
	label.Parent = parent
	return label
end

-- Image slot with a glyph fallback while the asset id is empty.
function UITheme.IconSlot(parent: Instance, assetId: string, glyph: string, size: number, position: UDim2, anchor: Vector2?): Frame
	local slot = UITheme.Frame(parent, "IconSlot", UDim2.fromOffset(size, size), position, nil, 3)
	slot.AnchorPoint = anchor or Vector2.zero

	local image = Instance.new("ImageLabel")
	image.Name = "Icon"
	image.Size = UDim2.fromScale(1, 1)
	image.BackgroundTransparency = 1
	image.ScaleType = Enum.ScaleType.Fit
	image.Parent = slot

	local fallback = UITheme.Text(slot, { Name = "Fallback", Display = true, Color = C.Charcoal, TextSize = size, Scaled = true })

	if assetId ~= "" then
		image.Image = if string.match(assetId, "^%d+$") then "rbxassetid://" .. assetId else assetId
		fallback.Visible = false
	else
		image.Visible = false
		fallback.Text = glyph
	end
	return slot
end

local function addGloss(face: Frame, radius: number)
	local gloss = UITheme.Frame(face, "Gloss", UDim2.new(1, -6, 0.55, 0), UDim2.fromOffset(3, 2), Color3.fromHex("FFF1CF"), 1)
	UITheme.Corner(gloss, if radius < 0 then radius else math.max(2, radius - 3))
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Transparency = NumberSequence.new(0.68, 1)
	gradient.Parent = gloss
end

-- Returns a function that plays one diagonal white sweep across `face`.
function UITheme.CreateSheen(face: GuiObject, radius: number): () -> ()
	local sheen = UITheme.Frame(face, "Sheen", UDim2.fromScale(1, 1), nil, Color3.new(1, 1, 1), 2)
	sheen.Visible = false
	UITheme.Corner(sheen, radius)
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 20
	gradient.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.38, 1),
		NumberSequenceKeypoint.new(0.5, 0.45),
		NumberSequenceKeypoint.new(0.62, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	gradient.Parent = sheen

	return function()
		if lowFX then
			return
		end
		sheen.Visible = true
		gradient.Offset = Vector2.new(-1, 0)
		local tween = UITheme.Tween(gradient, 0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Offset = Vector2.new(1, 0) })
		tween.Completed:Once(function(state: Enum.PlaybackState)
			if state == Enum.PlaybackState.Completed then
				sheen.Visible = false
			end
		end)
	end
end

---------------------------------------------------------------------------
-- 3D panels and buttons
---------------------------------------------------------------------------
export type PanelProps = {
	Name: string,
	Size: UDim2,
	Position: UDim2?,
	Anchor: Vector2?,
	Color: Color3?,
	LipColor: Color3?,
	Radius: number?, -- negative = pill / circle
	GoldTrim: boolean?,
	LayoutOrder: number?,
	ZIndex: number?,
}

-- Builds shadow + bevel lip + face inside `holder`. The holder's size includes the lip.
local function build3D(holder: GuiObject, props: PanelProps): (Frame, Frame)
	local radius = props.Radius or 14
	local color = props.Color or C.LacquerRed
	local bodySize = UDim2.new(1, 0, 1, -LIP)

	local shadow = UITheme.Frame(holder, "Shadow", bodySize, UDim2.fromOffset(0, LIP + 4), C.Charcoal, 0)
	shadow.BackgroundTransparency = 0.72
	UITheme.Corner(shadow, radius)

	local lip = UITheme.Frame(holder, "Lip", bodySize, UDim2.fromOffset(0, LIP), props.LipColor or color:Lerp(Color3.new(), 0.4), 1)
	UITheme.Corner(lip, radius)
	UITheme.Stroke(lip)

	local face = UITheme.Frame(holder, "Face", bodySize, UDim2.new(), color, 2)
	UITheme.Corner(face, radius)
	UITheme.Stroke(face)
	addGloss(face, radius)

	if props.GoldTrim then
		local trim = UITheme.Frame(face, "GoldTrim", UDim2.new(1, -8, 1, -8), UDim2.fromOffset(4, 4), nil, 2)
		UITheme.Corner(trim, if radius < 0 then radius else math.max(2, radius - 4))
		UITheme.Stroke(trim, 1.5, C.ImperialGold)
	end
	return face, lip
end

-- Static 3D pill / card. Parent content to the returned face.
function UITheme.Panel(parent: Instance, props: PanelProps): (Frame, Frame, Frame)
	local holder = UITheme.Frame(parent, props.Name, props.Size, props.Position, nil, props.ZIndex)
	holder.AnchorPoint = props.Anchor or Vector2.zero
	holder.LayoutOrder = props.LayoutOrder or 0
	local face, lip = build3D(holder, props)
	return holder, face, lip
end

export type BindOptions = {
	HoverScale: number?,
	PressScale: number?,
	Sheen: boolean?,
	Radius: number?,
	Enabled: (() -> boolean)?, -- return false to freeze the animation (claimed, owned, ...)
}

local releasePressed: (() -> ())? = nil

-- One global listener covers fingers that drag off a button, without per-button connections.
UserInputService.InputEnded:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		if releasePressed then
			releasePressed()
		end
	end
end)

-- Tactile hover / press. `btn` should be centre-anchored so it scales from the middle.
function UITheme.BindInteractiveButton(btn: GuiButton, faceFrame: GuiObject, options: BindOptions?)
	local opts: BindOptions = options or {}
	local hoverScale = opts.HoverScale or 1.04
	local pressScale = opts.PressScale or 0.95
	local rest = faceFrame.Position
	local hovered = false
	local pressed = false

	local scale = Instance.new("UIScale")
	scale.Parent = btn

	local playSheen = if opts.Sheen == false then nil else UITheme.CreateSheen(faceFrame, opts.Radius or 14)

	local function enabled(): boolean
		local check = opts.Enabled
		return if check then check() else true
	end

	local function pose(seconds: number, style: Enum.EasingStyle)
		local target = if pressed then pressScale elseif hovered then hoverScale else 1
		local lift = if pressed then 3 elseif hovered then -2 else 0
		UITheme.Tween(scale, seconds, style, Enum.EasingDirection.Out, { Scale = target })
		UITheme.Tween(faceFrame, seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Position = rest + UDim2.fromOffset(0, lift) })
	end

	local function release()
		if releasePressed == release then
			releasePressed = nil
		end
		if pressed then
			pressed = false
			pose(0.16, Enum.EasingStyle.Back)
		end
	end

	btn.MouseEnter:Connect(function()
		-- Hover is PC polish only; touch would leave buttons stuck in the lifted pose.
		if not enabled() or UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			return
		end
		hovered = true
		pose(0.14, Enum.EasingStyle.Back)
		if playSheen then
			playSheen()
		end
	end)
	btn.MouseLeave:Connect(function()
		hovered = false
		pressed = false
		pose(0.14, Enum.EasingStyle.Quad)
	end)
	btn.MouseButton1Down:Connect(function()
		if not enabled() then
			return
		end
		pressed = true
		releasePressed = release
		pose(0.08, Enum.EasingStyle.Quad)
	end)
	btn.MouseButton1Up:Connect(release)
end

export type ButtonProps = {
	Name: string,
	Size: UDim2,
	Position: UDim2?,
	Anchor: Vector2?,
	Color: Color3?,
	LipColor: Color3?,
	Radius: number?,
	GoldTrim: boolean?,
	LayoutOrder: number?,
	ZIndex: number?,
	Text: string?,
	TextColor: Color3?,
	TextSize: number?,
	Outline: number?,
	Enabled: (() -> boolean)?,
}

export type Button3D = {
	Holder: Frame, -- position / size this one
	Button: TextButton, -- connect Activated here
	Face: Frame,
	Lip: Frame,
	Label: TextLabel,
}

function UITheme.Button(parent: Instance, props: ButtonProps): Button3D
	local holder = UITheme.Frame(parent, props.Name, props.Size, props.Position, nil, props.ZIndex)
	holder.AnchorPoint = props.Anchor or Vector2.zero
	holder.LayoutOrder = props.LayoutOrder or 0

	local button = Instance.new("TextButton")
	button.Name = "Hit"
	button.Size = UDim2.fromScale(1, 1)
	button.Position = UDim2.fromScale(0.5, 0.5)
	button.AnchorPoint = Vector2.new(0.5, 0.5)
	button.BackgroundTransparency = 1
	button.AutoButtonColor = false
	button.Text = ""
	button.ZIndex = 1
	button.Parent = holder

	local face, lip = build3D(button, {
		Name = props.Name,
		Size = props.Size,
		Color = props.Color,
		LipColor = props.LipColor,
		Radius = props.Radius,
		GoldTrim = props.GoldTrim,
	})
	local label = UITheme.Text(face, {
		Name = "Label",
		Text = props.Text,
		Size = UDim2.new(1, -10, 1, -6),
		Position = UDim2.fromOffset(5, 3),
		Display = true,
		Color = props.TextColor or C.WarmCream,
		TextSize = props.TextSize or 17,
		Outline = props.Outline,
		Scaled = true,
	})
	UITheme.BindInteractiveButton(button, face, { Radius = props.Radius, Enabled = props.Enabled })
	return { Holder = holder, Button = button, Face = face, Lip = lip, Label = label }
end

function UITheme.Recolor(face: Frame, lip: Frame, color: Color3, lipColor: Color3)
	face.BackgroundColor3 = color
	lip.BackgroundColor3 = lipColor
end

---------------------------------------------------------------------------
-- Modal with scrim + spring
---------------------------------------------------------------------------
export type Modal = {
	Panel: Frame, -- parent content here
	SetSize: (Vector2) -> (),
	Open: () -> (),
	Close: () -> (),
	IsOpen: () -> boolean,
}

function UITheme.CreateModal(parent: Instance, name: string, size: Vector2, zindex: number, onScrimTap: (() -> ())?): Modal
	local PAD = 14 -- room inside the CanvasGroup for the stroke and shadow
	local root = UITheme.Frame(parent, name, UDim2.fromScale(1, 1), nil, nil, zindex)
	root.Visible = false

	-- Oversized so it still covers the screen when the root UIScale is below 1.
	local scrim = Instance.new("TextButton")
	scrim.Name = "Scrim"
	scrim.Size = UDim2.fromScale(2, 2)
	scrim.Position = UDim2.fromScale(0.5, 0.5)
	scrim.AnchorPoint = Vector2.new(0.5, 0.5)
	scrim.BackgroundColor3 = C.Charcoal
	scrim.BackgroundTransparency = 1
	scrim.BorderSizePixel = 0
	scrim.AutoButtonColor = false
	scrim.Text = ""
	scrim.ZIndex = 1
	scrim.Parent = root

	local group = Instance.new("CanvasGroup")
	group.Name = "PopGroup"
	group.BackgroundTransparency = 1
	group.Position = UDim2.fromScale(0.5, 0.5)
	group.AnchorPoint = Vector2.new(0.5, 0.5)
	group.ZIndex = 2
	group.Parent = root

	local scale = Instance.new("UIScale")
	scale.Parent = group

	-- Swallows taps on the panel background so they do not reach the scrim.
	local sink = Instance.new("TextButton")
	sink.Name = "InputSink"
	sink.Position = UDim2.fromOffset(PAD, PAD)
	sink.Size = UDim2.new(1, -PAD * 2, 1, -PAD * 2)
	sink.BackgroundTransparency = 1
	sink.AutoButtonColor = false
	sink.Text = ""
	sink.ZIndex = 1
	sink.Parent = group

	local _, panel = UITheme.Panel(group, {
		Name = "Panel",
		Size = UDim2.new(1, -PAD * 2, 1, -PAD * 2),
		Position = UDim2.fromOffset(PAD, PAD),
		Color = C.WarmCream,
		LipColor = C.CreamShade,
		Radius = 18,
		ZIndex = 2,
	})

	local open = false
	local token = 0

	local function setSize(newSize: Vector2)
		group.Size = UDim2.fromOffset(newSize.X + PAD * 2, newSize.Y + PAD * 2)
	end
	setSize(size)

	if onScrimTap then
		scrim.Activated:Connect(onScrimTap)
	end

	return {
		Panel = panel,
		SetSize = setSize,
		IsOpen = function(): boolean
			return open
		end,
		Open = function()
			if open then
				return
			end
			open = true
			token += 1
			root.Visible = true
			scale.Scale = 0.88
			group.GroupTransparency = 1
			UITheme.Tween(scrim, 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { BackgroundTransparency = UITheme.SCRIM_TRANSPARENCY })
			UITheme.Tween(group, 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { GroupTransparency = 0 })
			UITheme.Tween(scale, 0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
		end,
		Close = function()
			if not open then
				return
			end
			open = false
			token += 1
			local closing = token
			UITheme.Tween(scrim, 0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { BackgroundTransparency = 1 })
			UITheme.Tween(group, 0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { GroupTransparency = 1 })
			UITheme.Tween(scale, 0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { Scale = 0.92 })
			task.delay(0.15, function()
				if closing == token then
					root.Visible = false
				end
			end)
		end,
	}
end

---------------------------------------------------------------------------
-- Responsive layout (single source of truth for the bottom-right arc)
---------------------------------------------------------------------------
export type Layout = {
	Width: number, -- usable size in design px (after the root UIScale)
	Height: number,
	Compact: boolean, -- short screen (phone landscape)
	Narrow: boolean, -- phone portrait
	BianLianSize: number,
	BianLianOffset: Vector2, -- distance from the right / bottom edges
	PerkOffset: Vector2,
	MaxPerks: number,
}

function UITheme.GetLayout(rootGui: ScreenGui): Layout
	local rootScale = rootGui:FindFirstChildOfClass("UIScale")
	local factor = if rootScale then rootScale.Scale else 1
	local size = rootGui.AbsoluteSize
	local width = if size.X > 0 then size.X / factor else 1280
	local height = if size.Y > 0 then size.Y / factor else 720
	local compact = height < 480
	local narrow = width < 640
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

	local bianSize = if compact then 86 else 104
	-- Offsets keep clear of Roblox's mobile jump button.
	local bianOffset = Vector2.new(26, 24)
	local perkOffset = Vector2.new(18, 24 + bianSize + 28)
	if touch then
		local phone = compact or narrow
		bianOffset = if phone then Vector2.new(126, 14) else Vector2.new(190, 112) -- above the tutorial banner
		perkOffset = if phone then Vector2.new(100, if narrow then 210 else 116) else Vector2.new(100, 240)
	end

	return {
		Width = width,
		Height = height,
		Compact = compact,
		Narrow = narrow,
		BianLianSize = bianSize,
		BianLianOffset = bianOffset,
		PerkOffset = perkOffset,
		MaxPerks = if compact then 2 else 3,
	}
end

function UITheme.OnLayoutChanged(rootGui: ScreenGui, callback: (Layout) -> ())
	local function run()
		callback(UITheme.GetLayout(rootGui))
	end
	rootGui:GetPropertyChangedSignal("AbsoluteSize"):Connect(run)
	local rootScale = rootGui:FindFirstChildOfClass("UIScale")
	if rootScale then
		rootScale:GetPropertyChangedSignal("Scale"):Connect(run)
	end
	run()
end

return UITheme
