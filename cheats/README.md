# Cheats: Bokura no Kazoku (SCPS-15088)

Optional cheats for the game's coins and the slot machine minigame. They work with the English patch and with the original Japanese game.

| Cheat | What it does |
|---|---|
| **Coins +500 (press L3+R3)** | Each press of L3 + R3 (click both analog sticks in at the same time) adds 500 coins. Hold both and release; it adds once per press. |
| **Slots: always 777** | In the *Spin the Slots* minigame every reel shows 7s, so every spin pays the 777 jackpot. |
| **Coins: always 9999** | Keeps your coins at 9,999. |

Coins also unlock events. For example, **Remodel the House** is offered in autumn of year 34 if you have 999 or more coins.

Use only **one** of the two coin cheats at a time.

## PCSX2 (recommended)

1. Copy `SCPS-15088_42D29198.pnach` into PCSX2's `cheats` folder. With the Launcher Kit that's `PCSX2\cheats\`; otherwise use *Tools → Open Data Directory → cheats*.
2. In PCSX2, right-click the game → **Properties → Cheats**, then tick the cheats you want.
   (Alternatively, in *Settings → Emulation*, enable **Enable Cheats**.)
3. Restart the game.

**Keyboard players:** L3 and R3 aren't bound to keys by default. Bind them in *Settings → Controllers*, for example L3 = 7 and R3 = 9.

## Real hardware / other cheat devices

`raw_codes.txt` has the **Slots: always 777** and **Coins: always 9999** codes as raw, unencrypted codes for PS2RD, OPL cheat files or CodeBreaker versions that accept raw codes. The +500 button cheat needs PCSX2's conditional patch format, so it is PCSX2-only.

## Technical notes

| Address | Meaning |
|---|---|
| `0x008770BB` | Coins / total savings, 32-bit, in the save-data block (not 4-byte aligned) |
| `0x004358D8` | Buttons held, in the game's own layout (byte-swapped PS2 order: L3 = `0x0200`, R3 = `0x0400`, Circle = `0x0020`) |
| `0x002A5A48` | Slot machine reel strips: 3 reels × 20 stops, int32 symbol ids (0 = 7, 1 = BAR, 2 = Star, 3 = Clover, 4 = blank) |
| `0x000FFFF0` | Unused byte, used by the +500 cheat to fire once per press |

The payouts come from `MINIG6.XAP/layout.txt`: 7 = 100, BAR = 50, Star = 25, Clover = 15 per line, and there are 5 lines. That's why an all-7s board shows **WIN!! +500**.

The cheats are regenerated with `make_pnach.py`.
