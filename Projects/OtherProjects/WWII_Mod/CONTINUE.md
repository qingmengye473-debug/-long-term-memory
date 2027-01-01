# Continue — WWII Mod

Read `CURRENT_STATUS.md` first.

## Immediate next task
Continue static analysis of the extracted `XE3U` payload without modifying it.

Working directory:
`cd ~/WWII_Mod`

Strings index:
`analysis/s3e_extract/WWII_aarch64.strings.txt`

1. Inspect the context around:
   - `s3eSecureStoragePut` / `s3eSecureStorageGet`
   - `LocalProfileImpl` / `YCProfile`
   - `submitProgress` / `getProgress` / `deleteProgress`
   - `isServerSaveExistsResult`
2. Investigate whether the payload contains a symbol table, embedded ELF, section table, or identifiable internal records. Do not assume `XE3U` is ELF.
3. Separate the two objectives:
   - Campaign unlock: trace profile / campaign / level progression.
   - Resource editing: trace ResourceManager / OpenResources / PutByResourcesTask.
4. Establish actual data flow before proposing a patch.

## Last user-run command results
- Strings index line count: 8,775.
- Profile/progress grep found secure-storage API names, server-save-check text, LocalProfileImpl, YCProfile, YCProfilePropertiesManager, and social-network submit/get/delete progress actions.
- Campaign/level grep found CampaignInfo, LevelLoader, LevelTaskProgress, ScenarioMapManager, and WinLevelBattleGoal.
- Resource grep found OpenResources, PutByResourcesTask, ResourceManager, TAChangeResourceAmount, and TCMinResourcesQuantity.

Do not repeat these completed greps unless the underlying strings index changes.
