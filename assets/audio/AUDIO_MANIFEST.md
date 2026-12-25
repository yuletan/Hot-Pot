# Imperial Hot Pot Tycoon: audio manifest

44,100 Hz, 16-bit PCM WAV. Original procedural synthesis, no samples.
Values below are measured from the written files.

## Music loops (stereo, D, 108 BPM, 32 bars, identical length)

| File | Seconds | MB | Peak dBFS | RMS dBFS | Seam step | Checks |
|---|---|---|---|---|---|---|
| bgm_imperial_hotpot_theme.wav | 71.111 | 12.5 | -1.01 | -14.50 | 0.0020 | pass |
| bgm_night_market_lanterns.wav | 71.111 | 12.5 | -1.01 | -14.50 | 0.0020 | pass |

## Sound effects (mono)

Loudness = highest RMS over a 400 ms window (the whole file if shorter). Whole-file RMS is lower on sounds with long decays.

| File | Seconds | Peak dBFS | Loudness dB | File RMS dB | Lead-in ms | Checks |
|---|---|---|---|---|---|---|
| sfx_ui_click.wav | 0.110 | -1.01 | -10.02 | -10.02 | 0.14 | pass |
| sfx_ui_modal_open.wav | 0.280 | -1.01 | -10.01 | -10.01 | 0.20 | pass |
| sfx_ui_modal_close.wav | 0.220 | -1.01 | -10.00 | -10.00 | 0.23 | pass |
| sfx_cash_collect.wav | 0.460 | -1.01 | -10.00 | -10.60 | 0.16 | pass |
| sfx_pad_unlock.wav | 0.820 | -1.01 | -10.00 | -10.58 | 0.25 | pass |
| sfx_auto_merge_5to1.wav | 1.300 | -1.01 | -10.00 | -12.84 | 1.68 | pass |
| sfx_cook_wok_sizzle.wav | 0.780 | -1.01 | -10.00 | -11.48 | 0.29 | pass |
| sfx_cook_perfect.wav | 1.000 | -1.01 | -10.00 | -13.23 | 0.25 | pass |
| sfx_soup_pour.wav | 0.760 | -1.01 | -10.00 | -11.15 | 0.66 | pass |
| sfx_table_clear.wav | 0.560 | -1.01 | -10.00 | -10.95 | 0.29 | pass |
| sfx_perk_chime.wav | 0.500 | -1.01 | -10.00 | -10.91 | 0.36 | pass |
| sfx_bian_lian_gong.wav | 2.200 | -1.01 | -10.00 | -15.54 | 0.25 | pass |
| sfx_noodle_dance.wav | 0.900 | -1.01 | -10.00 | -11.81 | 0.29 | pass |
| sfx_sauce_mix.wav | 0.660 | -1.01 | -10.00 | -11.47 | 0.14 | pass |
| sfx_reward_claim.wav | 1.100 | -1.01 | -10.00 | -10.98 | 0.18 | pass |
| sfx_customer_dip.wav | 0.450 | -1.01 | -10.00 | -10.49 | 0.48 | pass |

## Pitch and harmony

Melodies, chords, chimes and bass are in D E F# A B, with one exception: the G chord has a G bass note (the requested D-Bm-G-A progression needs it). The A chord is voiced A-B-E, so there is no C#. Some SFX clinks, gong partials and percussion are unpitched or inharmonic.

Form (both tracks, same chord under every bar): bars 1-8 A, 9-16 B, 17-24 A', 25-32 C.

## Upload and use in Roblox

1. Upload each file through the Creator Hub or the Studio Asset Manager, then wait for moderation.
2. Put each asset ID in `AudioController.SoundIds` under its filename key, as `rbxassetid://ID`.
3. Set `Looped = true` on the two BGM sounds only.
4. Start both BGMs together and crossfade with `Volume`, so they stay on the same bar.
5. Listen to each loop point in game: Roblox re-encodes uploads.
