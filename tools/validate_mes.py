"""Validate translated .mes message files against the originals using the game's parser rules
(Ghidra: FUN_0013da10 / FUN_0024ac50):
  - leading/trailing spaces and tabs are trimmed
  - '#' starts a comment anywhere on a line
  - a line whose first character is [0-9A-Za-z] starts a new label (the label is that line)
  - other non-empty lines are appended to the current label's body
  - ASCII ',' in a body is a page break

Checks, per file: identical label list (names and order), every label that has text in Japanese
has text in English, same number of pages, no leftover kana/kanji, body <= 960 bytes.

usage: validate_mes.py            (all .mes under build/mod)
"""
import os, re, sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, "extracted", "DATA")
MOD = os.path.join(W, "build", "mod")
JP = re.compile(r"[぀-ヿ一-鿿]")
LABEL = re.compile(r"^[0-9A-Za-z]")


def parse(raw):
    labels, cur = [], None
    for line in raw.split("\r\n"):
        line = line.split("#")[0].strip(" \t")
        if not line:
            continue
        if LABEL.match(line):
            cur = [line, ""]
            labels.append(cur)
        elif cur is not None:
            cur[1] += line
    return labels


def check(rel):
    a = parse(open(os.path.join(SRC, rel), "rb").read().decode("cp932"))
    b = parse(open(os.path.join(MOD, rel), "rb").read().decode("cp932"))
    probs = []
    na, nb = [x[0] for x in a], [x[0] for x in b]
    if na != nb:
        missing = [x for x in na if x not in nb]
        extra = [x for x in nb if x not in na]
        probs.append(f"labels differ: missing {missing[:8]} extra {[e[:40] for e in extra[:8]]}")
        return probs
    for (lab, ja), (_, en) in zip(a, b):
        if ja and not en:
            probs.append(f"{lab}: empty in English")
        elif ja.count(",") != en.count(","):
            probs.append(f"{lab}: pages {ja.count(',') + 1} -> {en.count(',') + 1}")
        if JP.search(en):
            probs.append(f"{lab}: Japanese left: {en[:60]}")
        if len(en.encode("cp932")) > 960:
            probs.append(f"{lab}: body {len(en.encode('cp932'))} bytes")
    return probs


def main():
    n, bad = 0, 0
    for r, d, fs in os.walk(MOD):
        for f in fs:
            if not f.endswith(".mes"):
                continue
            rel = os.path.relpath(os.path.join(r, f), MOD)
            n += 1
            for p in check(rel):
                bad += 1
                print(f"{rel}: {p}")
    print(f"{n} .mes files checked, {bad} problems")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
