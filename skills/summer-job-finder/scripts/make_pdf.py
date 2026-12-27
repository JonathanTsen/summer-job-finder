#!/usr/bin/env python3
"""Turn a simple Markdown CV or letter into a clean PDF, with nothing to install.

  make_pdf.py cv.md Ana_Silva_CV.pdf

Supports: "# Name", a contact line under it, "## Section", "### Role | dates", "- bullets", **bold**, links, paragraphs.
Western European letters only. Other alphabets: use a word processor or the browser's "Save as PDF".
"""
import os
import re
import sys
import unicodedata
import zlib

W, H, MARGIN = 595.28, 841.89, 54  # A4
# Helvetica widths, characters 32 to 126
REG = [int(x) for x in ("278 278 355 556 556 889 667 191 333 333 389 584 278 333 278 278 556 556 556 556 556 556 556 556 "
       "556 556 278 278 584 584 584 556 1015 667 667 722 722 667 611 778 722 278 500 667 556 833 722 778 667 778 722 667 "
       "611 722 667 944 667 667 611 278 278 278 469 556 333 556 556 500 556 556 278 556 556 222 222 500 222 833 556 556 "
       "556 556 333 500 278 556 500 722 500 500 500 334 260 334 584").split()]
BOLD = [int(x) for x in ("278 333 474 556 556 889 722 238 333 333 389 584 278 333 278 278 556 556 556 556 556 556 556 556 "
        "556 556 333 333 584 584 584 611 975 722 722 722 722 667 611 778 722 278 556 722 611 833 722 778 667 778 722 667 "
        "611 722 667 944 667 667 611 333 278 333 584 556 333 556 611 556 611 556 333 611 611 278 278 556 278 889 611 611 "
        "611 611 389 556 333 611 556 778 556 556 500 389 280 389 584").split()]
OTHER = {"•": 350, "–": 556, "—": 1000, "“": 400, "”": 400, "‘": 250, "’": 250, "·": 278, "…": 1000}


def width(text, bold, size):
    table = BOLD if bold else REG
    total = 0
    for ch in text:
        base = unicodedata.normalize("NFD", ch)[0]
        total += OTHER.get(ch) or (table[ord(base) - 32] if 32 <= ord(base) < 127 else 600)
    return total * size / 1000


def words(text, bold=False):
    """[(word, bold)] from inline Markdown."""
    text = re.sub(r"\[([^\]]+)\]\((?:mailto:)?([^)]+)\)",
                  lambda m: m[1] if m[1] in m[2] else f"{m[1]} ({m[2]})", text)
    out = []
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        out += [(w, bold or i % 2 == 1) for w in part.replace("`", "").split()]
    return out


class Page:
    def __init__(self):
        self.pages, self.y = [[]], H - MARGIN

    def room(self, need):
        if self.y - need < MARGIN:
            self.pages.append([])
            self.y = H - MARGIN

    def put(self, x, text, bold, size, grey=0.0):
        raw = text.encode("cp1252").replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
        self.pages[-1].append(b"BT %.2f g /F%d %.1f Tf %.2f %.2f Td (" % (grey, 2 if bold else 1, size, x, self.y)
                              + raw + b") Tj ET")

    def flow(self, items, size, x=MARGIN, lead=1.38, center=False, grey=0.0, right=0.0):
        """Write words with wrapping."""
        limit = W - MARGIN - x - right
        lines, cur, used = [], [], 0.0
        for w, b in items:
            wide = width(w, b, size)
            gap = width(" ", b, size) if cur else 0
            if cur and used + gap + wide > limit:
                lines.append((cur, used))
                cur, used, gap = [], 0.0, 0
            cur.append((w, b, used + gap))
            used += gap + wide
        if cur:
            lines.append((cur, used))
        for line, total in lines:
            self.room(size * lead)
            self.y -= size * lead
            start = (W - total) / 2 if center else x
            for w, b, dx in line:
                self.put(start + dx, w, b, size, grey)

    def rule(self):
        self.pages[-1].append(b"0.6 G 0.6 w %.2f %.2f m %.2f %.2f l S" % (MARGIN, self.y - 4, W - MARGIN, self.y - 4))
        self.y -= 6


def render(md):
    p = Page()
    # A line break inside a paragraph is only a wrap; blocks are split by blank lines, headings and bullets.
    blocks, title_next = [], False
    for line in md.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if not s or re.fullmatch(r"-{3,}", s):
            blocks.append(None)
        elif s.startswith(("#", "- ", "* ")) or not blocks or blocks[-1] is None or blocks[-1].startswith("#"):
            blocks.append(s)
        else:
            keep = line.endswith("  ") or blocks[-1].endswith("\0")
            blocks[-1] = blocks[-1].rstrip("\0") + ("\n" if keep else " ") + s
        if line.endswith("  ") and s and blocks[-1]:
            blocks[-1] += "\0"
    for b in [b.rstrip("\0") for b in blocks if b]:
        if b.startswith("# "):
            p.flow(words(b[2:], True), 20, center=True)
            title_next = True
            continue
        if b.startswith("## "):
            p.room(50)
            p.y -= 9
            p.flow(words(b[3:], True), 11.5)
            p.rule()
        elif b.startswith("### "):
            left, _, right = b[4:].partition(" | ")
            p.room(34)
            p.y -= 4
            space = width(right, False, 9.5) + 10 if right else 0
            top = p.y
            p.flow(words(left, True), 10.5, right=space)
            if right:
                end, p.y = p.y, top - 10.5 * 1.38
                p.put(W - MARGIN - width(right, False, 9.5), right, False, 9.5, 0.3)
                p.y = end
        elif b.startswith(("- ", "* ")):
            p.room(14)
            before = p.y
            pages = len(p.pages)
            p.flow(words(b[2:]), 10, x=MARGIN + 13)
            end, p.y = p.y, before - 13.8
            if pages == len(p.pages):
                p.put(MARGIN + 3, "•", False, 10)
            p.y = end - 1.5
        else:
            for part in b.split("\n"):
                p.flow(words(part), 9.5 if title_next else 10.5, center=title_next, grey=0.25 if title_next else 0.0)
            p.y -= 6
        title_next = False
    return p.pages


def pdf(pages):
    objs = [b"<</Type/Catalog/Pages 2 0 R>>",
            b"<</Type/Pages/Count %d/Kids[%s]>>" % (len(pages), b" ".join(b"%d 0 R" % (5 + 2 * i) for i in range(len(pages)))),
            b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>",
            b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold/Encoding/WinAnsiEncoding>>"]
    for i, ops in enumerate(pages):
        data = zlib.compress(b"\n".join(ops))
        objs.append(b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 %.2f %.2f]/Contents %d 0 R/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>>>"
                    % (W, H, 6 + 2 * i))
        objs.append(b"<</Length %d/Filter/FlateDecode>>stream\n" % len(data) + data + b"\nendstream")
    out, places = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        places.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % n for n in places)
    return out + b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    target = sys.argv[2]
    if not target.lower().endswith(".pdf"):
        sys.exit("The result must be a .pdf file")
    if os.path.exists(target):
        with open(target, "rb") as f:
            if f.read(5) != b"%PDF-":
                sys.exit(f"{target} exists and is not a PDF. It was left as it is.")
    with open(sys.argv[1], encoding="utf-8") as f:
        md = unicodedata.normalize("NFC", f.read())
    gaps = re.findall(r"\[[^\]\n]*\](?!\()", md)
    if gaps:
        sys.exit("Not created, these gaps are still open: " + ", ".join(gaps))
    try:
        pages = render(md)
    except UnicodeEncodeError as e:
        sys.exit(f"Not created: the letter {e.object[e.start]!r} is not supported here. Use a word processor for the PDF.")
    with open(sys.argv[2], "wb") as f:
        f.write(pdf(pages))
    print(f"{sys.argv[2]}: {len(pages)} page(s)")


if __name__ == "__main__":
    main()
