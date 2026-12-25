--!strict
-- Dynamic Daytime -> Sunset -> Night Market -> Sunrise Lighting Controller
-- * Smooth 8-minute continuous 24h cycle starting at warm Golden Sunset (17.4h) so players
--   experience the iconic Yu Garden transition into lantern-lit night, sunrise, and bright day.
-- * Drives Lighting, Atmosphere, Bloom, ColorCorrection, and warm street/lantern PointLights.
-- * Strictly LowFXMode-safe: disables Bloom/GlobalShadows and throttles updates on low-end phones.

local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

type LightingKeyframe = {
	Hour: number,
	Brightness: number,
	Ambient: Color3,
	OutdoorAmbient: Color3,
	TopShift: Color3,
	BottomShift: Color3,
	AtmDensity: number,
	AtmOffset: number,
	AtmColor: Color3,
	AtmDecay: Color3,
	AtmGlare: number,
	AtmHaze: number,
	BloomIntensity: number,
	NightFactor: number, -- 0 = bright day (lanterns off), 1 = dusk/night (lanterns warm glow)
}

local DayNightController = {}

local CYCLE_DURATION_SEC = 480 -- 8 minutes per full Day -> Sunset -> Night -> Sunrise loop
local START_HOUR = 17.4 -- Start at warm golden hour transitioning into lantern-lit night

-- Keyframes cover 0..24h with matching 0h and 24h endpoints for seamless wrap-around.
local KEYFRAMES: { LightingKeyframe } = {
	{
		Hour = 0.0, -- Midnight Night Market (warm hazy indigo-gold, never flat cyan void)
		Brightness = 1.15,
		Ambient = Color3.fromRGB(68, 52, 48),
		OutdoorAmbient = Color3.fromRGB(54, 48, 66),
		TopShift = Color3.fromRGB(48, 42, 74),
		BottomShift = Color3.fromRGB(82, 50, 38),
		AtmDensity = 0.36,
		AtmOffset = 0.15,
		AtmColor = Color3.fromRGB(68, 54, 72),
		AtmDecay = Color3.fromRGB(32, 24, 42),
		AtmGlare = 0.10,
		AtmHaze = 2.4,
		BloomIntensity = 0.50,
		NightFactor = 1.0,
	},
	{
		Hour = 4.6, -- Pre-dawn quiet night
		Brightness = 1.20,
		Ambient = Color3.fromRGB(72, 58, 56),
		OutdoorAmbient = Color3.fromRGB(66, 58, 82),
		TopShift = Color3.fromRGB(64, 54, 88),
		BottomShift = Color3.fromRGB(96, 62, 54),
		AtmDensity = 0.35,
		AtmOffset = 0.20,
		AtmColor = Color3.fromRGB(92, 72, 92),
		AtmDecay = Color3.fromRGB(48, 36, 58),
		AtmGlare = 0.15,
		AtmHaze = 2.2,
		BloomIntensity = 0.42,
		NightFactor = 0.90,
	},
	{
		Hour = 6.2, -- Soft Peach & Rose-Gold Sunrise
		Brightness = 1.85,
		Ambient = Color3.fromRGB(110, 86, 74),
		OutdoorAmbient = Color3.fromRGB(178, 126, 102),
		TopShift = Color3.fromRGB(255, 190, 146),
		BottomShift = Color3.fromRGB(165, 110, 96),
		AtmDensity = 0.32,
		AtmOffset = 0.32,
		AtmColor = Color3.fromRGB(246, 178, 138),
		AtmDecay = Color3.fromRGB(164, 96, 78),
		AtmGlare = 0.45,
		AtmHaze = 1.6,
		BloomIntensity = 0.28,
		NightFactor = 0.35,
	},
	{
		Hour = 8.5, -- Crisp Morning Opening
		Brightness = 2.40,
		Ambient = Color3.fromRGB(112, 102, 94),
		OutdoorAmbient = Color3.fromRGB(142, 152, 164),
		TopShift = Color3.fromRGB(255, 242, 222),
		BottomShift = Color3.fromRGB(172, 166, 158),
		AtmDensity = 0.26,
		AtmOffset = 0.45,
		AtmColor = Color3.fromRGB(218, 228, 238),
		AtmDecay = Color3.fromRGB(128, 152, 180),
		AtmGlare = 0.25,
		AtmHaze = 0.9,
		BloomIntensity = 0.14,
		NightFactor = 0.0,
	},
	{
		Hour = 13.0, -- Warm Midday Daytime
		Brightness = 2.65,
		Ambient = Color3.fromRGB(118, 110, 102),
		OutdoorAmbient = Color3.fromRGB(148, 160, 174),
		TopShift = Color3.fromRGB(255, 248, 236),
		BottomShift = Color3.fromRGB(182, 176, 168),
		AtmDensity = 0.24,
		AtmOffset = 0.50,
		AtmColor = Color3.fromRGB(214, 228, 242),
		AtmDecay = Color3.fromRGB(118, 148, 184),
		AtmGlare = 0.20,
		AtmHaze = 0.75,
		BloomIntensity = 0.12,
		NightFactor = 0.0,
	},
	{
		Hour = 16.5, -- Late Afternoon Warm Gold
		Brightness = 2.25,
		Ambient = Color3.fromRGB(116, 94, 78),
		OutdoorAmbient = Color3.fromRGB(168, 134, 108),
		TopShift = Color3.fromRGB(255, 214, 162),
		BottomShift = Color3.fromRGB(168, 124, 96),
		AtmDensity = 0.30,
		AtmOffset = 0.35,
		AtmColor = Color3.fromRGB(244, 194, 146),
		AtmDecay = Color3.fromRGB(166, 108, 76),
		AtmGlare = 0.45,
		AtmHaze = 1.3,
		BloomIntensity = 0.24,
		NightFactor = 0.20,
	},
	{
		Hour = 18.2, -- Imperial Vermilion Sunset (Lanterns Ignite!)
		Brightness = 1.65,
		Ambient = Color3.fromRGB(102, 72, 60),
		OutdoorAmbient = Color3.fromRGB(162, 92, 66),
		TopShift = Color3.fromRGB(255, 138, 84),
		BottomShift = Color3.fromRGB(134, 68, 56),
		AtmDensity = 0.36,
		AtmOffset = 0.24,
		AtmColor = Color3.fromRGB(238, 132, 86),
		AtmDecay = Color3.fromRGB(122, 52, 48),
		AtmGlare = 0.55,
		AtmHaze = 2.0,
		BloomIntensity = 0.42,
		NightFactor = 0.75,
	},
	{
		Hour = 20.0, -- Early Night Market Bustle
		Brightness = 1.22,
		Ambient = Color3.fromRGB(74, 56, 50),
		OutdoorAmbient = Color3.fromRGB(62, 52, 70),
		TopShift = Color3.fromRGB(58, 46, 80),
		BottomShift = Color3.fromRGB(92, 54, 40),
		AtmDensity = 0.36,
		AtmOffset = 0.16,
		AtmColor = Color3.fromRGB(78, 58, 76),
		AtmDecay = Color3.fromRGB(38, 26, 46),
		AtmGlare = 0.14,
		AtmHaze = 2.3,
		BloomIntensity = 0.48,
		NightFactor = 1.0,
	},
	{
		Hour = 24.0, -- Wrap seamlessly back to 0.0
		Brightness = 1.15,
		Ambient = Color3.fromRGB(68, 52, 48),
		OutdoorAmbient = Color3.fromRGB(54, 48, 66),
		TopShift = Color3.fromRGB(48, 42, 74),
		BottomShift = Color3.fromRGB(82, 50, 38),
		AtmDensity = 0.36,
		AtmOffset = 0.15,
		AtmColor = Color3.fromRGB(68, 54, 72),
		AtmDecay = Color3.fromRGB(32, 24, 42),
		AtmGlare = 0.10,
		AtmHaze = 2.4,
		BloomIntensity = 0.50,
		NightFactor = 1.0,
	},
}

local atmosphere: Atmosphere? = nil
local bloom: BloomEffect? = nil
local colorCorrection: ColorCorrectionEffect? = nil
local streetLights: { PointLight } = {}
local lowFXMode = false
local currentHour = START_HOUR
local currentNightFactor = 0.55
local initialized = false

local function lerpNum(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function ensureLightingEffects()
	local existingAtm = Lighting:FindFirstChildOfClass("Atmosphere")
	if existingAtm then
		atmosphere = existingAtm
	else
		local atm = Instance.new("Atmosphere")
		atm.Name = "ImperialAtmosphere"
		atm.Parent = Lighting
		atmosphere = atm
	end

	local existingBloom = Lighting:FindFirstChild("ImperialBloom")
	if existingBloom and existingBloom:IsA("BloomEffect") then
		bloom = existingBloom
	else
		local b = Instance.new("BloomEffect")
		b.Name = "ImperialBloom"
		b.Threshold = 1.05
		b.Size = 20
		b.Intensity = 0.35
		b.Parent = Lighting
		bloom = b
	end

	local existingCC = Lighting:FindFirstChild("ImperialColorGrade")
	if existingCC and existingCC:IsA("ColorCorrectionEffect") then
		colorCorrection = existingCC
	else
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "ImperialColorGrade"
		cc.Saturation = 0.08
		cc.Contrast = 0.05
		cc.TintColor = Color3.fromRGB(255, 248, 240)
		cc.Parent = Lighting
		colorCorrection = cc
	end

	Lighting.GeographicLatitude = 31.2 -- Shanghai / Yu Garden warm sun angle
	Lighting.EnvironmentDiffuseScale = 0.55
	Lighting.EnvironmentSpecularScale = 0.50
	Lighting.GlobalShadows = not lowFXMode
end

-- Lightweight warm lantern PointLights along the shared Yu Garden avenue (client-only, zero physics)
local function ensureStreetLanternGlow()
	local folder = Workspace:FindFirstChild("ClientStreetLanternLights")
	if folder then
		folder:Destroy()
	end
	table.clear(streetLights)

	local f = Instance.new("Folder")
	f.Name = "ClientStreetLanternLights"
	f.Parent = Workspace

	-- 6 warm lantern glow pools flanking the 6 storefronts along X = ±16, Z = -72 / 0 / +72
	for _, xSide in ipairs({ -16, 16 }) do
		for _, zPos in ipairs({ -72, 0, 72 }) do
			local anchor = Instance.new("Part")
			anchor.Name = string.format("LanternGlow_%d_%d", xSide, zPos)
			anchor.Size = Vector3.new(0.5, 0.5, 0.5)
			anchor.Position = Vector3.new(xSide, 12.2, zPos)
			anchor.Anchored = true
			anchor.CanCollide = false
			anchor.CanQuery = false
			anchor.CanTouch = false
			anchor.Transparency = 1
			anchor.Parent = f

			local light = Instance.new("PointLight")
			light.Color = Color3.fromRGB(255, 186, 98)
			light.Range = 34
			light.Brightness = 0
			light.Shadows = false
			light.Parent = anchor
			table.insert(streetLights, light)
		end
	end
end

local function sampleKeyframes(hour: number): (LightingKeyframe, LightingKeyframe, number)
	local h = hour % 24
	for i = 1, #KEYFRAMES - 1 do
		local a = KEYFRAMES[i]
		local b = KEYFRAMES[i + 1]
		if h >= a.Hour and h <= b.Hour then
			local span = math.max(0.001, b.Hour - a.Hour)
			local t = (h - a.Hour) / span
			-- Smoothstep for buttery sunset & sunrise transitions
			local smoothT = t * t * (3 - 2 * t)
			return a, b, smoothT
		end
	end
	return KEYFRAMES[1], KEYFRAMES[2], 0
end

local function applyHour(hour: number)
	local a, b, t = sampleKeyframes(hour)
	currentHour = hour % 24
	currentNightFactor = lerpNum(a.NightFactor, b.NightFactor, t)

	Lighting.ClockTime = currentHour
	Lighting.Brightness = lerpNum(a.Brightness, b.Brightness, t)
	Lighting.Ambient = a.Ambient:Lerp(b.Ambient, t)
	Lighting.OutdoorAmbient = a.OutdoorAmbient:Lerp(b.OutdoorAmbient, t)
	Lighting.ColorShift_Top = a.TopShift:Lerp(b.TopShift, t)
	Lighting.ColorShift_Bottom = a.BottomShift:Lerp(b.BottomShift, t)

	if atmosphere then
		atmosphere.Density = lerpNum(a.AtmDensity, b.AtmDensity, t)
		atmosphere.Offset = lerpNum(a.AtmOffset, b.AtmOffset, t)
		atmosphere.Color = a.AtmColor:Lerp(b.AtmColor, t)
		atmosphere.Decay = a.AtmDecay:Lerp(b.AtmDecay, t)
		atmosphere.Glare = lerpNum(a.AtmGlare, b.AtmGlare, t)
		atmosphere.Haze = lerpNum(a.AtmHaze, b.AtmHaze, t)
	end

	if bloom then
		bloom.Enabled = not lowFXMode
		bloom.Intensity = lerpNum(a.BloomIntensity, b.BloomIntensity, t)
	end

	local targetLightBrightness = if lowFXMode then 0 else currentNightFactor * 1.45
	for _, light in ipairs(streetLights) do
		light.Enabled = (not lowFXMode) and currentNightFactor > 0.05
		light.Brightness = targetLightBrightness
	end
end

function DayNightController.GetNightFactor(): number
	return currentNightFactor
end

function DayNightController.GetClockHour(): number
	return currentHour
end

function DayNightController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
	Lighting.GlobalShadows = not enabled
	if bloom then
		bloom.Enabled = not enabled
	end
	if colorCorrection then
		colorCorrection.Enabled = not enabled
	end
	applyHour(currentHour)
end

function DayNightController.Init()
	if initialized then
		return
	end
	initialized = true
	ensureLightingEffects()
	ensureStreetLanternGlow()

	-- Sync roughly across players in the same server using Workspace:GetServerTimeNow()
	local function computeSyncedHour(): number
		local ok, serverTime = pcall(function()
			return Workspace:GetServerTimeNow()
		end)
		local t = if ok and type(serverTime) == "number" then serverTime else os.clock()
		return (START_HOUR + (t / CYCLE_DURATION_SEC) * 24) % 24
	end

	applyHour(computeSyncedHour())

	local accum = 0
	RunService.Heartbeat:Connect(function(dt: number)
		accum += dt
		local step = if lowFXMode then 0.25 else 0.06
		if accum < step then
			return
		end
		accum = 0
		applyHour(computeSyncedHour())
	end)
end

return DayNightController
