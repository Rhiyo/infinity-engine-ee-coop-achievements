# Infinity Engine EE Co-op Achievements

In multiplayer **Baldur's Gate: Enhanced Edition**, **Siege of Dragonspear** and **Baldur's Gate II: Enhanced
Edition**, story achievements normally unlock only for the host. This mod makes them unlock for every connected
player.

- **Only the host needs it.** Joined players don't install anything.
- Works with new and existing saves.
- Doesn't change gameplay, dialogue or any of the game's own script blocks.

Download from the [latest release](https://github.com/Rhiyo/infinity-engine-ee-coop-achievements/releases/latest).

## Install

Pick **one** zip:

| Your game | Zip | Install type |
|---|---|---|
| Baldur's Gate: EE with Siege of Dragonspear | `coopach-bgee-sod-<version>.zip` | Simple |
| Baldur's Gate: EE without SoD | `coopach-bgee-<version>.zip` | Simple |
| Baldur's Gate II: EE | `coopach-bg2ee-<version>.zip` | Simple |
| Any of these, EET, or a game that already has mods | `coopach-weidu-<version>.zip` | WeiDU |

To find the game folder on Steam, right-click the game, then **Manage → Browse local files**. On GOG Galaxy, use
**Manage installation → Show folder**.

### Simple install (unmodded game)

1. Extract the zip into the game folder, so the file ends up at `override/ACHIEVEM.BCS`. The zip creates the
   `override` folder if there isn't one.
2. Start the game and host as usual.

Don't use the simple install if `override/ACHIEVEM.BCS` already exists before you extract: another mod has changed it,
and this would replace that mod's version. Use the WeiDU install instead.

### WeiDU install (modded games, EET, or for a clean uninstall)

1. Extract `coopach-weidu-<version>.zip` into the game folder. You get a `coopach_bg` folder.
2. Download [WeiDU](https://github.com/WeiDUorg/weidu/releases), put it in the game folder and rename it to
   `setup-coopach_bg.exe` (just `setup-coopach_bg` on Linux and macOS).
3. Run it and choose **Install**.

WeiDU adds the mod's blocks to whatever `ACHIEVEM.BCS` your game currently has, so it works alongside Siege of
Dragonspear, EET and other mods. Install it after any mod that replaces `ACHIEVEM.BCS`.

## Uninstall

- **Simple install:** delete `override/ACHIEVEM.BCS` from the game folder. The game goes back to its built-in copy.
- **WeiDU install:** run `setup-coopach_bg` again and choose **Uninstall**. WeiDU puts back the previous
  `ACHIEVEM.BCS`, including other mods' changes.

Saves stay compatible either way. Saves made with the mod keep its `CAF_...` marker variables, which nothing else
reads.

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

For each of the 209 achievement variables across the three games, the mod adds one block to the top of
`ACHIEVEM.BCS`:

```
IF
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
connected game has the variable, so each one unlocks the achievement. The `CAF_` marker makes each block run only
once.

None of the game's own blocks are changed. The mod reacts to the variable, not to how it was set, so it also covers
achievements granted in dialogue (*The Written…*, *The Nether*, *To the…*, *Glint*, *Use Your…*).

## Notes

- **Existing saves:** the first time a save loads with the mod, it re-announces every achievement that save has
  already earned, once. Players connected at that moment get achievements for progress made before the mod was
  installed, a few seconds apart.
- **Late joiners:** a player who joins after an achievement was re-announced doesn't get that one later. They do get
  every achievement earned after they join.
- **Single-player:** nothing changes; you already unlock achievements normally.
- **Status:** the scripts load and run in single-player BG2:EE. A joined player unlocking hasn't been confirmed in a
  live multiplayer game yet. Reports, working or not, are welcome in
  [Issues](https://github.com/Rhiyo/infinity-engine-ee-coop-achievements/issues).

## What's in this repository

| Path | What it is |
|---|---|
| `coopach_bg/coopach_bg.tp2` | The WeiDU installer. It adds `achievem_top.baf` to the top of the game's `ACHIEVEM.BCS`. |
| `coopach_bg/achievem_top.baf` | The 209 re-announce blocks, one per achievement, as script source. |
| `prebuilt/<game>/override/ACHIEVEM.BCS` | The game's own compiled script (v2.6) with the blocks added, for the simple install. |
| `tools/achievements.txt` | Every achievement variable from `ACHIEVEM.2DA` in BG:EE, SoD and BG2:EE. |
| `tools/gen.py` | Generates `achievem_top.baf` and the prebuilt `.bcs` files from that list. |
| `tools/check_bcs.py` | Checks a compiled `.bcs` file parses and prints its block, trigger and action counts. |

### Rebuilding

Needs Python 3. The original `ACHIEVEM.BCS` comes from each game's own files (extract it with Near Infinity or
WeiDU).

```
python3 tools/gen.py baf tools/achievements.txt coopach_bg/achievem_top.baf
python3 tools/gen.py bcs tools/achievements.txt <original ACHIEVEM.BCS> prebuilt/<game>/override/ACHIEVEM.BCS
python3 tools/check_bcs.py prebuilt/*/override/ACHIEVEM.BCS
```

## Troubleshooting

- **Nothing unlocks for joined players:**
  - Check that the host installed the mod; joined players' installs do nothing.
  - Simple install: check the file is at `<game folder>/override/ACHIEVEM.BCS`, not inside an extra folder from the
    zip.
  - WeiDU install: check that `WeiDU.log` in the game folder lists `coopach_bg`.
- **Another mod's achievement changes stopped working:** the simple install probably replaced that mod's
  `ACHIEVEM.BCS`. Delete `override/ACHIEVEM.BCS`, reinstall the other mod, then use the WeiDU install.
