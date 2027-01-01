# Experiment Log — WWII Mod

## 2027-01-01 — Extracted payload strings investigation

### Actions
- Saved strings index from `analysis/s3e_extract/WWII_aarch64` to `analysis/s3e_extract/WWII_aarch64.strings.txt`.
- Ran focused searches for save/profile/progress, campaign/level, and resource/economy terms.
- Inspected first 128 bytes of extracted payload.
- Extracted candidate C++-style symbol strings with grep.

### Results (VERIFIED from user-provided terminal output)
- Strings index contains 8,775 lines.
- Payload begins:
  `58 45 33 55` = ASCII `XE3U`.
- Save/profile/progress matches:
  - `s3eSecureStoragePut`
  - `s3eSecureStorageGet`
  - `GGUISettingsScreen::isServerSaveExistsResult`
  - `LocalProfileImpl`
  - `YCProfile`
  - social-network `submitProgress`, `getProgress`, `deleteProgress` action symbols
- Campaign/level matches:
  - `CampaignInfo`
  - `LevelLoader`
  - `LevelTaskProgress`
  - `ScenarioMapManager`
  - `WinLevelBattleGoal`
- Resource matches:
  - `OpenResources`
  - `PutByResourcesTask`
  - `ResourceManager`
  - `TAChangeResourceAmount`
  - `TCMinResourcesQuantity`

### Interpretation (not yet verified)
These names suggest relevant game systems and storage/sync APIs exist in the payload. They do not identify the actual save format, storage location, or runtime call paths.

### Outcome
Useful static-analysis leads found. No game files modified. No APK patch or runtime behavior verified.
