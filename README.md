# Infinity Engine EE Co-op Achievements

In multiplayer Baldur's Gate: Enhanced Edition, Siege of Dragonspear and Baldur's Gate II:
Enhanced Edition, story achievements unlock only for the host. This mod makes them unlock
for every connected player. It covers the Baldur's Gate games so far.

Only the host needs it.

## Why joined players miss out

Every achievement is a game variable (`ACH_...`) listed in `ACHIEVEM.2DA`. Story scripts,
mostly `ACHIEVEM.BCS`, set it to 1 with `SetGlobal`. The engine
(`CMessageSetVariable::Run`) sends that change to every player's game. Each game then
unlocks the achievement, but only if it already has that variable:

- The host's game creates the variable before sending the change, so the host unlocks.
- A joined player's game doesn't have the variable yet. It creates it without unlocking.

Setting the same variable a second time reaches games that now have it, so they unlock.
The one exception in the unmodded game is BG2's Twisted Victory. It's set inside a
cutscene, and every player's game runs the cutscene and sets the variable itself.

## What the mod does

For each of the 209 achievement variables in the three games, it adds one block to the
top of `ACHIEVEM.BCS`:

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

After an achievement fires for the host, the mod sets the variable twice more, a moment
later. That unlocks it in every connected game. The `CAF_` marker stops it from repeating.
None of the game's own blocks are changed. This also covers achievements set in dialogs
(The Written…, The Nether, To the…, Glint, Use Your…).

## Install

Download the zip for your game from the
[latest release](https://github.com/Rhiyo/infinity-engine-ee-coop-achievements/releases/latest):

| Game | Zip |
|---|---|
| Baldur's Gate: EE with Siege of Dragonspear | `coopach-bgee-sod-<version>.zip` |
| Baldur's Gate: EE without SoD | `coopach-bgee-<version>.zip` |
| Baldur's Gate II: EE | `coopach-bg2ee-<version>.zip` |
| Any of the above, or already modded | `coopach-weidu-<version>.zip` |

**Ready-made zips:** extract into the game folder, so `ACHIEVEM.BCS` ends up in
`override` inside the game folder. To uninstall, delete that file.

**WeiDU:** copy `coopach_bg/` and a WeiDU executable renamed to
`setup-coopach_bg` into the game folder and run it. WeiDU adds the blocks to whatever
`ACHIEVEM.BCS` your game has, including SoD and other mods' changes. It can also uninstall.

The ready-made files (also in `prebuilt/`) are the game's own script (v2.6) with the
blocks added. Don't use them if another mod has already changed `ACHIEVEM.BCS`; use
WeiDU instead. The game folder is the one Steam opens from **Manage → Browse local
files**; it's the same for the Windows and Linux versions.

## Notes

- **Existing saves:** loading a save with the mod sets every achievement that save has
  already earned again, once. So joined players also get achievements for progress made
  before the mod was installed, a few seconds apart, as long as they're connected when
  the save loads.
- **Late joiners:** a player who joins after an achievement was re-announced doesn't get
  it later.
- **Testing so far:** in single-player BG2:EE, setting an achievement variable from the
  debug console made its new block run and set its marker, so the script loads and runs.
  A joined player actually unlocking hasn't been seen yet; that part comes from the BG2:EE
  engine code (BG:EE's engine has the same unlock logic). Reports welcome.

## Building

```
python3 tools/gen.py baf tools/achievements.txt coopach_bg/achievem_top.baf
python3 tools/gen.py bcs tools/achievements.txt <original ACHIEVEM.BCS> <output>
python3 tools/check_bcs.py <file.bcs>...
```

`tools/achievements.txt` is every `ACHIEVEM.2DA` row from BG:EE, SoD and BG2:EE.
