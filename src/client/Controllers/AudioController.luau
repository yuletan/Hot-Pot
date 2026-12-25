--!strict
-- Centralized Music & SFX Controller (Routes through SoundService.MusicGroup & SFXGroup)
-- * Paste uploaded Roblox audio IDs ("rbxassetid://..." or bare digits) into AudioController.SoundIds.
-- * Empty IDs no-op silently with zero errors so the game always runs cleanly pre-upload.
-- * Supports seamless Day/Night BGM crossfading synced with DayNightController, plus automatic SFX
--   triggers for UI clicks, cash collect, pad unlocks, 5->1 merges, Cook/Pour/Clear/Noodle/Sauce,
--   Bian Lian stage show, Playtime Rewards, and Customer Mode dips.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)
local DayNightController = require(script.Parent.DayNightController)

local AudioController = {}

-- Paste uploaded WAV asset IDs here (matching the exact filenames in prompts/AUDIO_AND_THEME_SONG_WAV_PROMPT.md)
AudioController.SoundIds = {
	-- BGM Loops (MusicGroup)
	bgm_imperial_hotpot_theme = "", -- Hero original theme song (~90-120s seamless loop)
	bgm_night_market_lanterns = "", -- Cozy evening/night-market variant (~60s seamless loop; optional)

	-- UI SFX (SFXGroup)
	sfx_ui_click = "",
	sfx_ui_modal_open = "",
	sfx_ui_modal_close = "",

	-- Core Tycoon SFX (SFXGroup)
	sfx_cash_collect = "",
	sfx_pad_unlock = "",
	sfx_auto_merge_5to1 = "",

	-- Active Kitchen & Table Service SFX (SFXGroup)
	sfx_cook_wok_sizzle = "",
	sfx_cook_perfect = "",
	sfx_soup_pour = "",
	sfx_table_clear = "",

	-- Perks, Stage & Social SFX (SFXGroup)
	sfx_perk_chime = "",
	sfx_bian_lian_gong = "",
	sfx_noodle_dance = "",
	sfx_sauce_mix = "",
	sfx_reward_claim = "",
	sfx_customer_dip = "",
} :: { [string]: string }

local musicGroupRef: SoundGroup? = nil
local sfxGroupRef: SoundGroup? = nil
local sfxCache: { [string]: Sound } = {}
local bgmDay: Sound? = nil
local bgmNight: Sound? = nil
local lastPlayedAt: { [string]: number } = {}
local initialized = false
local myPlotIndex: number? = nil

local prevPadCount: number? = nil
local prevRewardCount: number? = nil
local prevCustomerStreak = 0

local function normalizeAssetId(raw: string?): string
	if not raw or raw == "" then
		return ""
	end
	if string.match(raw, "^%d+$") then
		return "rbxassetid://" .. raw
	end
	return raw
end

local function makeSound(name: string, assetId: string, group: SoundGroup?, looped: boolean, volume: number): Sound
	local s = Instance.new("Sound")
	s.Name = name
	s.SoundId = assetId
	s.Looped = looped
	s.Volume = volume
	if group then
		s.SoundGroup = group
		s.Parent = group
	end
	return s
end

function AudioController.PlaySFX(key: string, volume: number?, pitchJitter: number?)
	local assetId = normalizeAssetId(AudioController.SoundIds[key])
	if assetId == "" or not sfxGroupRef then
		return
	end
	local now = os.clock()
	if (now - (lastPlayedAt[key] or 0)) < 0.06 then
		return
	end
	lastPlayedAt[key] = now

	local sound = sfxCache[key]
	if not sound or not sound.Parent then
		sound = makeSound("SFX_" .. key, assetId, sfxGroupRef, false, volume or 0.75)
		sfxCache[key] = sound
	end
	sound.Volume = volume or 0.75
	local jitter = pitchJitter or 0.04
	sound.PlaybackSpeed = if jitter > 0 then (1 + (math.random() * 2 - 1) * jitter) else 1
	sound:Play()
end

function AudioController.SetMyPlotIndex(plotIdx: number?)
	myPlotIndex = plotIdx
end

function AudioController.OnProfileUpdated(profile: any)
	if type(profile) ~= "table" then
		return
	end
	-- Detect newly unlocked pads & newly claimed playtime rewards without duplicating client calls
	if type(profile.UnlockedPads) == "table" then
		local count = 0
		for _, v in pairs(profile.UnlockedPads) do
			if v == true then
				count += 1
			end
		end
		if prevPadCount ~= nil and count > prevPadCount then
			AudioController.PlaySFX("sfx_pad_unlock", 0.85, 0.03)
		end
		prevPadCount = count
	end

	if type(profile.ClaimedPlaytimeRewards) == "table" then
		local count = 0
		for _, v in pairs(profile.ClaimedPlaytimeRewards) do
			if v == true then
				count += 1
			end
		end
		if prevRewardCount ~= nil and count > prevRewardCount then
			AudioController.PlaySFX("sfx_reward_claim", 0.90, 0.02)
		end
		prevRewardCount = count
	end
end

local function hookUIElement(inst: Instance)
	if inst:IsA("GuiButton") and inst.Name ~= "Scrim" and inst.Name ~= "InputSink" then
		inst.Activated:Connect(function()
			AudioController.PlaySFX("sfx_ui_click", 0.45, 0.05)
		end)
	elseif inst:IsA("Frame") and inst:FindFirstChild("Scrim") then
		inst:GetPropertyChangedSignal("Visible"):Connect(function()
			if inst.Visible then
				AudioController.PlaySFX("sfx_ui_modal_open", 0.65, 0.03)
			else
				AudioController.PlaySFX("sfx_ui_modal_close", 0.55, 0.03)
			end
		end)
	end
end

local function startMusicLoop()
	local dayId = normalizeAssetId(AudioController.SoundIds.bgm_imperial_hotpot_theme)
	local nightId = normalizeAssetId(AudioController.SoundIds.bgm_night_market_lanterns)

	if dayId ~= "" and musicGroupRef then
		local s = makeSound("BGM_ImperialTheme", dayId, musicGroupRef, true, 0.65)
		bgmDay = s
		s:Play()
	end
	if nightId ~= "" and musicGroupRef then
		local s = makeSound("BGM_NightMarket", nightId, musicGroupRef, true, 0.0)
		bgmNight = s
		s:Play()
	end

	-- Crossfade smoothly between Day Theme & Night Market Ambience if both tracks are loaded
	if bgmDay and bgmNight then
		local accum = 0
		RunService.Heartbeat:Connect(function(dt: number)
			accum += dt
			if accum < 0.5 then
				return
			end
			accum = 0
			local nf = DayNightController.GetNightFactor()
			if bgmDay then
				bgmDay.Volume = 0.65 * (1 - nf * 0.65) -- Keep theme audible, softer under night lanterns
			end
			if bgmNight then
				bgmNight.Volume = 0.55 * nf
			end
		end)
	end
end

function AudioController.Init(musicGroup: SoundGroup, sfxGroup: SoundGroup, rootGui: ScreenGui?)
	if initialized then
		return
	end
	initialized = true
	musicGroupRef = musicGroup
	sfxGroupRef = sfxGroup

	startMusicLoop()

	-- Auto-wire crisp UI button click + modal open/close SFX across all existing & newly created UI elements
	if rootGui then
		for _, desc in ipairs(rootGui:GetDescendants()) do
			hookUIElement(desc)
		end
		rootGui.DescendantAdded:Connect(hookUIElement)
	end

	-- Core gameplay sound hooks
	Remotes.GetEvent(Remotes.Events.AutoMergeToast).OnClientEvent:Connect(function()
		AudioController.PlaySFX("sfx_auto_merge_5to1", 0.90, 0.02)
	end)

	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(payload: any)
		local lp = Players.LocalPlayer
		if type(payload) == "table" and (payload.OwnerUserId == (if lp then lp.UserId else nil) or payload.PlotIndex == myPlotIndex) then
			AudioController.PlaySFX("sfx_bian_lian_gong", 0.95, 0.0)
		end
	end)

	Remotes.GetEvent(Remotes.Events.TablePerkSpawned).OnClientEvent:Connect(function()
		AudioController.PlaySFX("sfx_perk_chime", 0.65, 0.04)
	end)

	Remotes.GetEvent(Remotes.Events.FloatingCashPopup).OnClientEvent:Connect(function()
		AudioController.PlaySFX("sfx_cash_collect", 0.55, 0.06)
	end)

	Remotes.GetEvent(Remotes.Events.CustomerModeState).OnClientEvent:Connect(function(st: any)
		if type(st) ~= "table" or st.Active ~= true then
			prevCustomerStreak = 0
			return
		end
		local streak = st.CurrentStreak or 0
		if streak > prevCustomerStreak then
			AudioController.PlaySFX("sfx_customer_dip", 0.80, 0.03)
		end
		prevCustomerStreak = streak
	end)

	task.spawn(function()
		local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15)
		local vfxEv = if folder then folder:WaitForChild(Remotes.Events.TableActivityVFX, 15) else nil
		if vfxEv and vfxEv:IsA("RemoteEvent") then
			vfxEv.OnClientEvent:Connect(function(ev: any)
				if type(ev) ~= "table" or (myPlotIndex ~= nil and ev.PlotIndex ~= myPlotIndex) then
					return
				end
				local kind = ev.Kind
				if kind == "KitchenCook" then
					local q = if type(ev.Quality) == "number" then ev.Quality else 0.5
					if q >= 0.95 then
						AudioController.PlaySFX("sfx_cook_perfect", 0.90, 0.02)
					else
						AudioController.PlaySFX("sfx_cook_wok_sizzle", 0.80, 0.04)
					end
				elseif kind == "PourSoup" then
					AudioController.PlaySFX("sfx_soup_pour", 0.78, 0.04)
				elseif kind == "ClearTable" then
					AudioController.PlaySFX("sfx_table_clear", 0.72, 0.05)
				elseif kind == "SauceMix" then
					AudioController.PlaySFX("sfx_sauce_mix", 0.75, 0.04)
				elseif kind == "NoodleQTE" then
					AudioController.PlaySFX("sfx_noodle_dance", 0.85, 0.02)
				elseif kind == "PerkSuccess" then
					AudioController.PlaySFX("sfx_perk_chime", 0.85, 0.03)
				end
			end)
		end
	end)
end

return AudioController
