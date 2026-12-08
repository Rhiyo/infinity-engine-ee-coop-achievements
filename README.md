# Infinity Engine EE Co-op Achievements

In multiplayer **Baldur's Gate: Enhanced Edition**, **Siege of Dragonspear**, **Baldur's Gate II: Enhanced
Edition** and **Icewind Dale: Enhanced Edition**, story achievements normally unlock only for the host. This mod makes
them unlock for every connected player.

- **Only the host needs it.** Joined players don't install anything.
- Works with new and existing saves. Achievements a save earned before the mod was installed can be sent to everyone
  with [one console command](#re-announcing-achievements-a-save-already-has).
- Doesn't change gameplay or dialogue. The game's own script blocks are left alone, except that in Icewind Dale the
  four game-completion achievements are [set three times instead of once](#what-the-mod-does).

## Official downloads

The mod is only published here and on these Nexus Mods pages:

- **GitHub:** [latest release](https://github.com/Rhiyo/infinity-engine-ee-coop-achievements/releases/latest) (every game)
- **Nexus Mods:** [Baldur's Gate: Enhanced Edition](https://www.nexusmods.com/baldursgateenhancededition/mods/37) ·
  [Baldur's Gate II: Enhanced Edition](https://www.nexusmods.com/baldursgate2ee/mods/181) ·
  [Icewind Dale: Enhanced Edition](https://www.nexusmods.com/icewinddaleenhancededition/mods/12)

## Install

Pick **one** zip:

| Your game | Zip | Install type |
|---|---|---|
| Baldur's Gate: EE with Siege of Dragonspear | `coopach-bgee-sod-<version>.zip` | Simple |
| Baldur's Gate: EE without SoD | `coopach-bgee-<version>.zip` | Simple |
| Baldur's Gate II: EE | `coopach-bg2ee-<version>.zip` | Simple |
| Icewind Dale: EE (with or without Heart of Winter) | `coopach-iwdee-<version>.zip` | Simple |
| Any of these, EET, or a game that already has mods | `coopach-weidu-<version>.zip` | WeiDU |

To find the game folder on Steam, right-click the game, then **Manage → Browse local files**. On GOG Galaxy, use
**Manage installation → Show folder**.

### Simple install (unmodded game)

1. Extract the zip into the game folder, so the file ends up at `override/ACHIEVEM.BCS` (Icewind Dale also has
   `override/AR1105.BCS`). The zip creates the `override` folder if there isn't one.
2. Start the game and host as usual.

Don't use the simple install if either file already exists in `override` before you extract: another mod has changed
it, and this would replace that mod's version. Use the WeiDU install instead. (If it's there because you installed
this mod's 0.0.1 with the simple install, it's fine to overwrite.)

### WeiDU install (modded games, EET, or for a clean uninstall)

1. Extract `coopach-weidu-<version>.zip` into the game folder. You get a `coopach_bg` folder.
2. Download [WeiDU](https://github.com/WeiDUorg/weidu/releases), put it in the game folder and rename it to
   `setup-coopach_bg.exe` (just `setup-coopach_bg` on Linux and macOS).
3. Run it and choose **Install**.

**Project Infinity:** extract the WeiDU zip into your Project Infinity mods folder; it shows up as *Co-op
Achievements for Every Player*. The simple zips don't work with mod managers.

WeiDU adds the mod's blocks to whatever `ACHIEVEM.BCS` your game currently has, so it works alongside Siege of
Dragonspear, EET and other mods. It detects which game it's in and adds that game's blocks. Install it after any mod
that replaces `ACHIEVEM.BCS` (or, in Icewind Dale, `AR1105.BCS`).

The folder and installer are still called `coopach_bg` in every game, so that installs of 0.0.1 can be upgraded and
uninstalled by the same WeiDU entry.

### Upgrading from 0.0.1

- **Simple install:** extract the new zip over the old files.
- **WeiDU install:** replace the `coopach_bg` folder with the new one, run `setup-coopach_bg` and choose
  **Reinstall**.

Saves started with 0.0.1 keep working.

## Uninstall

- **Simple install:** delete `override/ACHIEVEM.BCS` from the game folder (in Icewind Dale also
  `override/AR1105.BCS`). The game goes back to its built-in copies.
- **WeiDU install:** run `setup-coopach_bg` again and choose **Uninstall**. WeiDU puts back the previous
  `ACHIEVEM.BCS`, including other mods' changes.

Saves stay compatible either way. Saves made with the mod keep its `CAF_...` variables, which nothing else reads.

## Re-announcing achievements a save already has

The mod sends new achievements to everyone automatically. Achievements a save had already earned before the mod was
installed aren't sent on their own; the host sends them with one console command:

1. Load the save and wait until everyone who should get them is connected.
2. On the **host**, open the console with **Ctrl+Space**, type the command below and press Enter:

   ```
   C:SetGlobal("CAF_REANNOUNCE","GLOBAL",1)
   ```

3. Within a few seconds, every achievement the save has earned unlocks for every connected player. The command resets
   itself, so it can be used again, for example for someone who joins later.

If Ctrl+Space doesn't open the console, it needs enabling first: close the game, open `Baldur.lua` (in your user
folder, e.g. `Documents/Baldur's Gate II - Enhanced Edition/`; in Icewind Dale `Documents/Icewind Dale - Enhanced
Edition/`), add the line `SetPrivateProfileString('Program Options','Debug Mode','1')`, save and start the game.
The engine doesn't block achievements for using the console.

## How it works

### Why joined players miss out

Every achievement is a game variable (`ACH_...`) listed in `ACHIEVEM.2DA`. Story scripts, mostly `ACHIEVEM.BCS`, set
it to 1 with `SetGlobal`. In multiplayer, the engine (`CMessageSetVariable::Run`) sends that change to every
player's game, and each game unlocks the achievement. But a game only unlocks it if it **already has the variable**:

- The host's game creates the variable before sending the change, so the host unlocks.
- A joined player's game doesn't have the variable yet. It creates it from the message **without** unlocking.

Setting the same variable a second time reaches games that now have it, so they unlock. In the unmodded game that
almost never happens. The one exception is BG2's *Twisted Victory*, which is set inside a cutscene that every
player's game runs itself.

### What the mod does

Icewind Dale works the same way; its achievement variables are named `BD_ACH_001` to `BD_ACH_050`.

For each achievement variable (209 across the Baldur's Gate games, 50 in Icewind Dale), the mod adds one block to the
top of `ACHIEVEM.BCS`:

```
IF
  Global("CAF_INIT","GLOBAL",1)
  Global("ACH_X","GLOBAL",1)
  !Global("CAF_X","GLOBAL",1)
THEN
  RESPONSE #100
    SetGlobal("CAF_X","GLOBAL",1)
    SetGlobal("ACH_X","GLOBAL",1)
    SetGlobal("ACH_X","GLOBAL",1)
END
```

When an achievement fires for the host, the block sets the variable twice more a moment later. By then every
connected game has the variable, so each one unlocks the achievement. The `CAF_` marker (`CAF_BD_001` and so on in
Icewind Dale) makes each block run only once.

Two more groups of blocks sit above those:

- **First load:** the first time a save runs with the mod (`CAF_INIT` is 0), the achievements it already has are
  marked as done without being re-announced, then `CAF_INIT` is set to 1. Re-announcing those is left to the
  [console command](#re-announcing-achievements-a-save-already-has).
- **Console command:** while `CAF_REANNOUNCE` is 1, every earned achievement is set twice more, then `CAF_REANNOUNCE`
  is set back to 0.

Both groups use `Continue()`, so each runs in a single script pass.

**Icewind Dale's ending:** the game-completion achievements (`BD_ACH_002`, `003`, `004` and `044`) are set in
`AR1105.BCS` in the same script pass that starts the final cutscene. So that joined players get them even if everyone
quits during the credits, the mod also repeats each of those `SetGlobal`s three times where the game sets them. The
first message creates the variable in each joined game and the next one unlocks it. Nothing else in that script
changes.

None of the game's own blocks are changed. The mod reacts to the variable, not to how it was set, so it also covers
achievements granted in dialogue (*The Written…*, *The Nether*, *To the…*, *Glint*, *Use Your…*).

## Notes

- **Existing saves:** achievements earned before the mod was installed are only sent when the host uses the
  [console command](#re-announcing-achievements-a-save-already-has).
- **Late joiners:** a player who joins after an achievement was re-announced doesn't get that one automatically. They
  do get every achievement earned after they join, and the console command sends them the rest.
- **Single-player:** nothing changes; you already unlock achievements normally.
- **Icewind Dale's engine** was checked for the same unlock logic as Baldur's Gate II (`CMessageSetVariable::Run` only
  unlocks for a variable the game already has), and the WeiDU install was tested on it.
- **Status:** the scripts load and run in single-player BG2:EE. A joined player unlocking hasn't been confirmed in a
  live multiplayer game yet. Reports, working or not, are welcome in
  [Issues](https://github.com/Rhiyo/infinity-engine-ee-coop-achievements/issues).

## What's in this repository

| Path | What it is |
|---|---|
| `coopach_bg/coopach_bg.tp2` | The WeiDU installer. It adds the right `.baf` for the game to the top of `ACHIEVEM.BCS`, and in Icewind Dale patches `AR1105.BCS`. |
| `coopach_bg/coopach_bg.ini` | Name, description and links for [Project Infinity](https://github.com/ALIENQuake/ProjectInfinity), which also uses the GitHub releases to check for updates. |
| `coopach_bg/achievem_top.baf` | The blocks for the Baldur's Gate games, as script source. |
| `coopach_bg/achievem_top_iwd.baf` | The blocks for Icewind Dale. |
| `prebuilt/<game>/override/ACHIEVEM.BCS` | The game's own compiled script (v2.6) with the blocks added, for the simple install. |
| `prebuilt/iwd/override/AR1105.BCS` | Icewind Dale's ending-area script with the completion achievements repeated. |
| `tools/achievements_bg.txt` | Every achievement variable from `ACHIEVEM.2DA` in BG:EE, SoD and BG2:EE. |
| `tools/achievements_iwd.txt` | Every achievement variable from Icewind Dale: EE's `ACHIEVEM.2DA`. |
| `tools/gen.py` | Generates the `.baf` files and the prebuilt `.bcs` files from those lists. |
| `tools/package.py` | Builds the release zips: `python3 tools/package.py <version> <out folder>`. |
| `tools/check_bcs.py` | Checks a compiled `.bcs` file parses and prints its block, trigger and action counts. |

### Rebuilding

Needs Python 3. The original `ACHIEVEM.BCS` comes from each game's own files (extract it with Near Infinity or
WeiDU).

```
python3 tools/gen.py baf tools/achievements_bg.txt coopach_bg/achievem_top.baf
python3 tools/gen.py baf tools/achievements_iwd.txt coopach_bg/achievem_top_iwd.baf
python3 tools/gen.py bcs tools/achievements_bg.txt <original ACHIEVEM.BCS> prebuilt/<bg1|sod|bg2>/override/ACHIEVEM.BCS
python3 tools/gen.py bcs tools/achievements_iwd.txt <original ACHIEVEM.BCS> prebuilt/iwd/override/ACHIEVEM.BCS
python3 tools/gen.py repeat tools/achievements_iwd.txt <original AR1105.BCS> prebuilt/iwd/override/AR1105.BCS
python3 tools/check_bcs.py prebuilt/*/override/*.BCS
```

## Troubleshooting

- **Achievements from before the mod didn't unlock:** that's expected; use the
  [console command](#re-announcing-achievements-a-save-already-has).
- **Nothing unlocks for joined players:**
  - Check that the host installed the mod; joined players' installs do nothing.
  - Simple install: check the file is at `<game folder>/override/ACHIEVEM.BCS`, not inside an extra folder from the
    zip.
  - WeiDU install: check that `WeiDU.log` in the game folder lists `coopach_bg`.
- **Another mod's achievement changes stopped working:** the simple install probably replaced that mod's
  `ACHIEVEM.BCS`. Delete `override/ACHIEVEM.BCS`, reinstall the other mod, then use the WeiDU install.
