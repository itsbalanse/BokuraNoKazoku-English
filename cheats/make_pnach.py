"""Build the PCSX2 cheat file for Bokura no Kazoku (Japan) SCPS-15088 (CRC 42D29198).

Addresses (found by reverse engineering, see README in this folder):
  0x008770BB  coins / Total Savings (32-bit, packed save-data block, unaligned)
  0x004358D8  buttons held (game's own bit layout: L3 = 0x0200, R3 = 0x0400)
  0x002A5A48  slot machine reel strips, 3 reels x 20 stops (int32 symbol ids: 0 = "7")
  0x000FFFF0  free byte used as a 'was pressed' flag
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COINS, PAD, FLAG, STRIPS = 0x008770BB, 0x004358D8, 0x000FFFF0, 0x002A5A48
COMBO = 0x0600   # L3 + R3


def ext(a, v):
    return f"patch=1,EE,{a:08X},extended,{v:08X}"


def coins_plus_500():
    return [
        f"// press L3+R3 (click both sticks) once: +500 coins",
        ext(0xE0040000 | COMBO, PAD),          # if buttons == L3+R3: run next 4 lines
        ext(0xE0030000, FLAG),                 #   if flag == 0: run next 3 lines
        ext(0x30400000, COINS),                #     32-bit increment of coins ...
        ext(500, 0),                           #     ... by 500
        ext(FLAG, 1),                          #     flag = 1
        ext(0xE0010000 | COMBO, 0x10000000 | PAD),  # if buttons != L3+R3: run next line
        ext(FLAG, 0),                          #   flag = 0
    ]


def coins_max():
    # byte writes: the coin field is not 4-byte aligned (real hardware faults on unaligned words)
    v = 9999
    return ["// coins stay at 9999"] + [f"patch=1,EE,{COINS + k:08X},byte,{(v >> 8 * k) & 0xFF:02X}" for k in range(4)]


def slots_777():
    lines = ["// every reel stop is a 7: each spin pays the 777 jackpot on all 5 lines"]
    for i in range(60):
        lines.append(f"patch=1,EE,{STRIPS + 4 * i:08X},word,00000000")
    return lines


CHEATS = [
    ("Coins +500 (press L3+R3)", "Each press of L3+R3 (click both analog sticks) adds 500 coins.", coins_plus_500()),
    ("Slots: always 777", "The Spin the Slots minigame lands on 7-7-7 every time.", slots_777()),
    ("Coins: always 9999", "Keeps your coins at 9,999. Use only one coin cheat at a time.", coins_max()),
]


def build(extra=None):
    out = ["gametitle=Bokura no Kazoku: My Family Growing Up in the 21st Century (Japan) [SCPS-15088]",
           "comment=English translation project cheats - github.com/itsbalanse/BokuraNoKazoku-English", ""]
    for name, desc, lines in CHEATS + (extra or []):
        out += [f"[{name}]", "author=BokuraNoKazoku-English", f"description={desc}"] + lines + [""]
    return "\n".join(out)


def raw_codes():
    """Unencrypted (raw) codes for CodeBreaker-compatible devices / PS2RD / OPL cheat files."""
    out = ["Bokura no Kazoku (Japan) SCPS-15088 - RAW codes (unencrypted)", "",
           "Slots: always 777"]
    out += [f"2{STRIPS + 4 * i:07X} 00000000" for i in range(60)]
    out += ["", "Coins: always 9999"]
    out += [f"0{COINS + k:07X} 000000{(9999 >> 8 * k) & 0xFF:02X}" for k in range(4)]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "SCPS-15088_42D29198.pnach")
    test = "--test" in sys.argv
    extra = []
    if test:  # testing only: choosing "Go to the Burger Joint" (action 11) starts the slot machine
        extra = [("TEST burger opens slots", "test only", ["patch=1,EE,0015B59C,word,2402000B"])]
    open(dst, "w", encoding="utf-8", newline="\r\n").write(build(extra))
    open(os.path.join(HERE, "raw_codes.txt"), "w", encoding="utf-8", newline="\r\n").write(raw_codes())
    print("wrote", dst)
