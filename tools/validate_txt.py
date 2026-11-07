"""Structural check of translated .txt data/layout files against the originals.

For every translated .txt under build/mod, outside comments:
  - the same [SECTION] headers in the same order
  - message files (lines 'NNN<TAB>text'): the same set of message numbers
  - every other non-blank line: same number of ASCII commas and double quotes as some line
    in the original block (catches a stray ',' or '"' splitting a field)
  - lines must not be lost: same number of non-blank, non-comment lines per section, unless
    the file joins multi-line entries on purpose (menumes)
  - no kana/kanji left
"""
import os, re, sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, "extracted", "DATA")
MOD = os.path.join(W, "build", "mod")
JP = re.compile(r"[぀-ヿ一-鿿]")
MSG = re.compile(r"^(\d{3})\t")


def body(line):
    return line.split("#")[0].rstrip()


def sections(lines):
    out, cur = [], ["(top)", []]
    out.append(cur)
    for l in lines:
        b = body(l)
        if re.match(r"^\s*\[[^\]]+\]\s*$", b):
            cur = [b.strip(), []]
            out.append(cur)
        elif b.strip():
            cur[1].append(b)
    return out


def check(rel):
    a = open(os.path.join(SRC, rel), "rb").read().decode("cp932").split("\r\n")
    b = open(os.path.join(MOD, rel), "rb").read().decode("cp932").split("\r\n")
    probs = []
    for i, l in enumerate(b, 1):
        if JP.search(body(l)) and not l.lstrip().startswith("#"):
            if body(l).strip() != "243\t・":
                probs.append(f"line {i}: Japanese left: {body(l).strip()[:60]}")
    ma = {m.group(1) for l in a if (m := MSG.match(l.strip()))}
    if ma:
        mb = {m.group(1) for l in b if (m := MSG.match(l.strip()))}
        if ma != mb:
            probs.append(f"message numbers missing {sorted(ma - mb)[:10]} extra {sorted(mb - ma)[:10]}")
        return probs
    sa, sb = sections(a), sections(b)
    if [s[0] for s in sa] != [s[0] for s in sb]:
        probs.append("section headers differ")
        return probs
    for (name, la), (_, lb) in zip(sa, sb):
        if len(la) != len(lb):
            probs.append(f"{name}: {len(la)} lines -> {len(lb)}")
            continue
        for x, y in zip(la, lb):
            if x.count(",") != y.count(",") or x.count('"') != y.count('"'):
                probs.append(f"{name}: field/quote count changed: {y.strip()[:90]}")
    return probs


def main():
    n = bad = 0
    for r, d, fs in os.walk(MOD):
        for f in fs:
            if f.endswith(".txt"):
                rel = os.path.relpath(os.path.join(r, f), MOD)
                n += 1
                for p in check(rel):
                    bad += 1
                    print(f"{rel}: {p}")
    print(f"{n} .txt files checked, {bad} problems")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
