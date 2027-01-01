# WWII Mod — Current Status

Last updated: 2027-01-01

## Goal
Research and modify the first-generation Android game **Strategy & Tactics: World War II** (HeroCraft, package `com.herocraft.game.ww2`, version 1.2.38 / versionCode 10238).

Primary goals:
1. Unlock all campaigns.
2. Investigate a manually operated floating overlay for changing in-game resources.

Work only on copies. Preserve the original APK and backups. Do not claim a modification works until it has been built and tested.

## Environment
- Device: Redmi Note 13 Pro, HyperOS, Android 16, ARM64.
- Work directory: `~/WWII_Mod` in Termux.
- Original APK: `/sdcard/Download/Strategy and tactics_ World War II_1.2.38.apk`
- Working APK copy: `~/WWII_Mod/original/strategy_tactics_1.2.38.apk`
- Original APK SHA-256: `256fa4f307aedf69c2836c9e4becb0c207f59c6eac2b35c18996eabc215187d6`

## Verified baseline
- Original APK and working copy were byte-identical when checked; `unzip -t` passed.
- Package: `com.herocraft.game.ww2`; version 1.2.38; versionCode 10238.
- The game uses the Marmalade / s3e framework; game logic is not implemented in the tiny Java `Main` class.
- JADX output is available at `analysis/jadx/`; prior run reported 162 errors but produced substantial usable source. Do not rerun without a reason.
- Apktool output is at `analysis/apktool/`.
- A verified backup snapshot exists under `游戏修改器/`; its SHA-256 manifest check previously produced no failures. Recalculate the manifest after modifying snapshot contents.

## Important payload discovery
Source file:
`analysis/apktool/assets/WWII_aarch64.s3e`

Extracted to:
`analysis/s3e_extract/WWII_aarch64`

- 7-Zip extraction succeeded.
- Extracted payload is about 9.9 MiB and begins with magic bytes `XE3U`.
- `file` identifies it only as `data`; it has **not** been established as an ELF shared library.
- Strings index: `analysis/s3e_extract/WWII_aarch64.strings.txt` (8,775 lines in the latest user run).

### Verified strings / symbols
- Local secure-storage API strings: `s3eSecureStoragePut`, `s3eSecureStorageGet`.
- Server-save check log string: `GGUISettingsScreen::isServerSaveExistsResult`.
- Profile-related symbols: `LocalProfileImpl`, `YCProfile`, `Profile`.
- Social-network progress actions: `submitProgress`, `getProgress`, `deleteProgress`.
- Campaign / level symbols: `CampaignInfo`, `LevelLoader`, `LevelTaskProgress`, `ScenarioMapManager`, `WinLevelBattleGoal`.
- Resource-related symbols: `ResourceManager`, `OpenResources`, `PutByResourcesTask`, `TAChangeResourceAmount`, `TCMinResourcesQuantity`.
- Additional game UI symbols include `GGUIcampaignInfoScreen`, `GGUIcampaignScreen`, `GGUIbuyResourcesDlg`.

These strings establish that relevant APIs/classes are present in the payload. They do **not** yet prove which storage backend is actually used for campaign progression or resource balances, nor that these values can be changed locally.

## Current assessment
- **VERIFIED:** The payload contains profile, progress-sync, campaign, level, and resource-management symbols.
- **VERIFIED:** The payload includes secure-storage API names and server-save-check text.
- **UNKNOWN:** Whether campaign unlock state is stored locally, remotely, or both.
- **UNKNOWN:** Whether resource balances use secure storage, ordinary files, a database, or server state.
- **UNKNOWN:** Whether an overlay can safely and legitimately affect the game's private data without root.
- **NOT DONE:** No APK modification, campaign unlock patch, resource editor, or overlay has been implemented or verified.

## Safety / workflow constraints
- Never overwrite the original APK or raw extracted inputs.
- Work on derived copies and preserve backups.
- Distinguish VERIFIED / HYPOTHESIS / UNKNOWN.
- Do not mistake generic Marmalade APIs for confirmed game-specific save routines.
- Android overlay permission does not by itself grant access to another app's private files or process memory.
