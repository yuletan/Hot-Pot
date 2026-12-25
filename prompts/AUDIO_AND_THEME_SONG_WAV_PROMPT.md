# Imperial Hot Pot Tycoon (Roblox v2.2) — Procedural Audio & Theme Song Generation Prompt (WAV from Code)

> **Role:** Lead Game Audio Composer, DSP Synthesis Engineer, and Sound Designer.
> **Your Mission:** Write clean, self-contained **Python DSP synthesis code** (using `numpy`, `scipy`, and `wave` — zero external copyrighted samples or MP3s!) to generate **all 18 original, studio-clean `.wav` audio files** for *Imperial Hot Pot Tycoon* on Roblox:
> - **1 Catchy Original Theme Song** (seamless loop)
> - **1 Cozy Night-Market Evening BGM Variant** (same key & tempo for smooth Day/Night crossfading!)
> - **16 Crisp, Juicy Game & UI Sound Effects**
>
> Run your Python script, verify every `.wav` mathematically (zero clipping, exact sample rate, seamless zero-crossing loops, loudness targets), and package all 18 `.wav` files + your synthesis script into a single ZIP named **`ImperialHotPot_Audio_WAVs.zip`**.

---

## 1. Game Identity & Musical Direction
- **Game:** *Imperial Hot Pot Tycoon* — a warm, lively, bustling traditional Chinese Yu Garden / Sichuan hot pot restaurant tycoon on Roblox (PC & Mobile).
- **Visual Mood:** Lacquer Red lanterns, Imperial Gold eaves, simmering mala & bone broth pots, lively street food promenade, cozy daytime sunshine transitioning into golden sunset, glowing lantern-lit night market, and soft peach sunrise.
- **Musical Personality:** Think **Nintendo / Overcooked / Studio Ghibli meets Yu Garden Night Market** — joyful, warm, cozy, melodic, hummable, and **never fatiguing or harsh** when looped for 30+ minutes!
- **Key & Tempo Lock (CRITICAL for Day/Night Crossfade):**
  - Both BGM tracks MUST share the **EXACT same key (`D Major Pentatonic`: `D, E, F#, A, B`)** and **EXACT same tempo (`108 BPM`, `4/4` time)** so Roblox's `AudioController` can smoothly crossfade between Day Theme and Night Market Lanterns at sunset/sunrise with **zero dissonance or beat clash**!

---

## 2. Technical Audio Specifications (Roblox-Ready WAV)
Every single generated `.wav` file MUST follow these strict specs:
1. **Format:** Uncompressed **16-bit signed PCM `.wav`**, **44,100 Hz** sample rate (`Stereo` for the 2 BGM tracks; `Mono` or `Stereo` for the 16 SFX).
2. **Roblox Limits:** Every file strictly `< 7 minutes` and `< 20 MB` (16-bit 44.1 kHz stereo 90s ≈ 15.8 MB; keep Theme Song ~**71.1–88.9 seconds** = **32 or 40 bars at 108 BPM** so it stays comfortably under `16 MB`!).
3. **Zero Clipping & Loudness:**
   - True peak normalized cleanly to **`-1.0 dBFS`** (`max |sample| <= 0.891`).
   - Apply a gentle soft-clip / brickwall limiter + subtle warm room reverb (short algorithmic Schroeder/FDN reverb) so sounds feel **acoustic and organic**, NEVER like raw beeping square/sine waves!
   - Keep BGM cozy around **`-15 to -14 dB RMS`** and SFX punchy around **`-11 to -9 dB RMS`**.
4. **Seamless Looping (BGM Tracks ONLY):**
   - Wrap reverb/decay tails from the final bar cleanly back into bar 1 (circular overlap-add!) so there is **ZERO silence gap, ZERO click, and ZERO energy drop** when Roblox loops `Sound.Looped = true`!
5. **Clean Start & Fade-Out (SFX ONLY):**
   - Zero DC offset, zero leading silence (`< 5 ms` attack latency for instant button/action feedback!), and smooth `10–25 ms` cosine tail fade to exact `0.0` so there is never an end click.

---

## 3. Exact 18 Deliverables (Filenames MUST Match `AudioController.SoundIds` Verbatim!)

### A. Background Music Tracks (`2` Seamless Loops — `D Major Pentatonic`, `108 BPM`)

| # | Exact Filename | Length | Musical Arrangement & Synthesis Recipe |
| :-: | :--- | :--- | :--- |
| **1** | `bgm_imperial_hotpot_theme.wav` | **32 bars (`~71.11s`)** or **36 bars (`~80.00s`)** at `108 BPM` | **THE HERO THEME SONG ("Feast of the Golden Lantern"):** Catchy, upbeat, super hummable A–B–A'–C form! **Instruments (all synthesized physically/additively in Python):** <br>• **Guzheng (plucked zither):** Karplus-Strong plucked string with gentle pitch-bend grace notes & glissando sweeps on phrase turnarounds.<br>• **Dizi (bamboo flute) lead melody:** Warm breathy filtered sine+odd harmonics + subtle `5.2 Hz` expressive vibrato + soft breath-noise transient playing a memorable, joyful pentatonic hook.<br>• **Yangqin (hammered dulcimer):** Bright bell-like percussive chime arpeggios shimmering on off-beats.<br>• **Warm Plucked Bass / Pizzicato:** Grounded `D2–A2–B2–G2` / `D–Bm–G–A` harmonic progression.<br>• **Festive Light Percussion:** Crisp wooden temple block (*muyu*), soft shaker/brush groove, and gentle celebratory frame-drum pulse (warm & bouncy, never loud EDM drums). |
| **2** | `bgm_night_market_lanterns.wav` | **16 bars (`~35.56s`)** or **32 bars (`~71.11s`)** at `108 BPM` | **COZY NIGHT MARKET LANTERNS VARIANT (Crossfade Companion):** Exact same `D Major Pentatonic` key and `108 BPM` grid, softer & dreamier! Slow shimmering **Guzheng** harp-like chords, warm nostalgic **Erhu** (bowed saw+formant-filtered string with gentle slide/vibrato) counter-melody, delicate pentatonic wind-chime sparkles, and ultra-soft temple-block heartbeat — creates magic when `DayNightController` transitions into dusk & glowing lanterns! |

### B. Crisp Game & UI Sound Effects (`16` Files — Juicy, Warm, Ceramic/Wood/Gold Acoustic Palette)

| # | Exact Filename | Target Duration | Sound Design Spec (Acoustic Cartoon Polish — NO Harsh Beeps!) |
| :-: | :--- | :---: | :--- |
| **3** | `sfx_ui_click.wav` | `0.08–0.12s` | Crisp warm wooden tile / mahjong clack + tiny bright marimba tap (snappy, pleasant on repeated taps). |
| **4** | `sfx_ui_modal_open.wav` | `0.22–0.30s` | Soft silky paper-fan whoosh + ascending 2-note pentatonic bell pop (`A5 → D6`). |
| **5** | `sfx_ui_modal_close.wav` | `0.18–0.24s` | Soft descending wooden/paper tuck (`D6 → A5`) with gentle air swoop. |
| **6** | `sfx_cash_collect.wav` | `0.35–0.50s` | Classic juicy tycoon **cash register + cascading golden coins** chime (`D6–F#6–A6–D7` metallic shimmer) — super rewarding! |
| **7** | `sfx_pad_unlock.wav` | `0.65–0.85s` | Satisfying wooden construction thump + triumphant ascending **Guzheng glissando** into a warm golden gong sparkle! |
| **8** | `sfx_auto_merge_5to1.wav` | `1.10–1.40s` | Magical **5→1 fusion fanfare**: rising whoosh swirl → 5 rapid ascending pentatonic chimes accelerating into a resonant golden bell + chord burst! |
| **9** | `sfx_cook_wok_sizzle.wav` | `0.65–0.90s` | Realistic sizzling hot wok hiss (band-passed filtered noise bursts + crackling high-freq transients) + crisp metallic wok toss clang! |
| **10** | `sfx_cook_perfect.wav` | `0.85–1.10s` | Dramatic wok flame *WHOOSH* + bright sizzling burst + triumphant 4-note **"Chef's Special!"** pentatonic chime arpeggio (`D5–F#5–A5–D6`). |
| **11** | `sfx_soup_pour.wav` | `0.65–0.85s` | Warm bubbling liquid broth pour (pitch-rising resonant filtered noise bubbles + soft ceramic pot resonance + pleasant sparkle finish). |
| **12** | `sfx_table_clear.wav` | `0.45–0.65s` | Neat porcelain bowl stack clink + brisk clean-cloth swoosh + crisp high sparkle chime (`A6 → D7`). |
| **13** | `sfx_perk_chime.wav` | `0.40–0.55s` | Friendly warm temple-bell / jade wind-chime double ping (`F#6 → A6`) that grabs attention gently without annoying the player. |
| **14** | `sfx_bian_lian_gong.wav` | `1.80–2.40s` | Theatrical **Sichuan Opera Bian Lian** opening sting: snappy wooden clapper (*ban*) roll + bright brass opera crash gong (*luo*) with classic pitch-bend bloom + festive cymbal shimmer! |
| **15** | `sfx_noodle_dance.wav` | `0.75–1.00s` | Playful silky ribbon whoosh (`3` rhythmic swoops) + cheerful ascending flute trill & chime flourish! |
| **16** | `sfx_sauce_mix.wav` | `0.55–0.75s` | Ceramic spoon clinking against a spice bowl (`3` quick cheerful taps) + gentle liquid swirl & upbeat ping. |
| **17** | `sfx_reward_claim.wav` | `0.90–1.20s` | Festive gift-box pop + sparkling cascading golden coin shower + joyful major-pentatonic fanfare chord! |
| **18** | `sfx_customer_dip.wav` | `0.35–0.50s` | Crisp boiling-broth dip *plop* + quick happy upward chime (`A5 → D6`) for landing a "7-Up, 8-Down" Perfect dip! |

---

## 4. Synthesis Quality Tips (Make It Sound Like a Real Game, NOT Chiptune!)
- **Physical Modeling & Articulation:**
  - Use **Karplus-Strong** (noise burst excited delay line with low-pass damping filter) for Guzheng & Yangqin — it sounds remarkably authentic!
  - Use **filtered breath noise + resonant bandpass formants + pitch vibrato + gentle portamento** for Dizi flute and Erhu.
  - Use **inharmonic metallic modal synthesis** (sum of detuned partials with exponential decays + subtle downward pitch sag on strike) for Chinese opera gongs (*luo*), coins, and jade bells!
  - Use **overlapping randomized resonant bubble-sine pops** (`f(t)` rising from `300→900 Hz` over `15–40 ms`) layered over bandpass-filtered noise for realistic boiling soup & pouring broth!
  - Add a **light stereo Schroeder reverb** (4 parallel comb filters + 2 all-pass diffusers, `15–22%` wet on BGM, `8–12%` wet on SFX) so every instrument sits in a warm wooden courtyard space.
- **Loop Seam Verification (MANDATORY):**
  - After generating `bgm_imperial_hotpot_theme.wav` and `bgm_night_market_lanterns.wav`, compute the boundary discontinuity `abs(samples[-1] - samples[0])` and verify it is `< 0.005` (seamless loop!), and verify `max(abs(samples)) <= 0.90` on all 18 files.

---

## 5. Deliverable Format
Package all generated files into a single ZIP named **`ImperialHotPot_Audio_WAVs.zip`**:
```text
wav/
  bgm_imperial_hotpot_theme.wav
  bgm_night_market_lanterns.wav
  sfx_ui_click.wav
  sfx_ui_modal_open.wav
  sfx_ui_modal_close.wav
  sfx_cash_collect.wav
  sfx_pad_unlock.wav
  sfx_auto_merge_5to1.wav
  sfx_cook_wok_sizzle.wav
  sfx_cook_perfect.wav
  sfx_soup_pour.wav
  sfx_table_clear.wav
  sfx_perk_chime.wav
  sfx_bian_lian_gong.wav
  sfx_noodle_dance.wav
  sfx_sauce_mix.wav
  sfx_reward_claim.wav
  sfx_customer_dip.wav
generate_audio.py       # Reproducible Python synthesis script
AUDIO_MANIFEST.md       # Exact durations, RMS/peak dBFS, loop-seam audit, and Roblox upload guide
```

Once uploaded in Roblox Studio Asset Manager, the user simply pastes the 18 `"rbxassetid://..."` IDs directly into `src/client/Controllers/AudioController.luau` (`AudioController.SoundIds`), where every single key already matches these exact filenames!
