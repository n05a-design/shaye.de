"""Measure shaped runs with HarfBuzz and original SE Rift outlines with FontTools."""

import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw


class MaskPen(BasePen):
    """Sample quadratic contours at two pixels per design unit for pair collisions."""

    def __init__(self, gs, offset, width):
        super().__init__(gs)
        self.mask = Image.new("1", (width, 2200))
        self.stroke = Image.new("1", self.mask.size)
        self.offset = offset

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _qCurveToOne(self, p1, p2):
        p0 = self.points[-1]
        for j in range(1, 25):
            t = j / 24
            self.points.append(
                tuple(
                    (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
                    for a, b, c in zip(p0, p1, p2, strict=True)
                )
            )

    def _closePath(self):
        points = [(2 * (x + self.offset), 2 * (800 - y)) for x, y in self.points]
        # .020em stroke, centered on the outline at two samples per font unit.
        ImageDraw.Draw(self.stroke).line(points + points[:1], fill=1, width=41, joint="curve")
        layer = Image.new("1", self.mask.size)
        ImageDraw.Draw(layer).polygon(points, fill=1)
        self.mask = ImageChops.logical_xor(self.mask, layer)


if not __debug__:
    raise RuntimeError("Run without -O for assertion coverage")

source = Path(sys.argv[1]) / "media/f-0a37f7b438c7484c5d35.woff2"
font = TTFont(source)
assert source.read_bytes() == (Path(".local/public/media") / source.name).read_bytes()
assert font["head"].unitsPerEm == 1000
runs = [
    ("header", "SHAYE", {"wght": 450}, "wdth", 50, 10),
    ("landing", "SHAYE", {"wght": 450, "rift": 100}, "wdth", 50, 0),
    ("showcase", "Schrift.", {"wght": 360, "wdth": 0, "rift": 100}, "futr", 100, 0),
    ("signature", "Tim von Trostorff", {"wght": 450}, "wdth", 90, 12),
    ("footer", "Kontakt", {"wght": 450, "rift": 85}, "mono", 100, 5),
    ("mail", "mailme@shaye.de", {"wght": 450}, "mono", 100, 0),
]
report = {"sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "runs": {}}
with tempfile.TemporaryDirectory() as tmp:
    # hb-shape expects SFNT. Decompress only into the ephemeral QA directory.
    path = Path(tmp) / "rift.ttf"
    font.flavor = None
    font.save(path)
    for role, text, fixed, axis, end, tracking in runs:
        samples = []
        for value in range(end + 1):
            axes = fixed | {axis: value}
            assert axes["wght"] <= 450 or not axes.get("wdth")
            gs = font.getGlyphSet(location=axes)
            shape = json.loads(
                subprocess.check_output(
                    [
                        "hb-shape",
                        str(path),
                        text,
                        "--no-glyph-names",
                        "--output-format=json",
                        "--variations=" + ",".join(f"{k}={v}" for k, v in axes.items()),
                    ]
                )
            )
            x = 0
            bounds = []
            previous = None
            for item in shape:
                assert item["g"] and item["ax"] > 0
                glyph = gs[font.getGlyphName(item["g"])]
                pen = BoundsPen(gs)
                glyph.draw(pen)
                if pen.bounds:
                    l, b, r, t = pen.bounds
                    assert -300 <= b < t <= 900 and l < r, (role, value, pen.bounds)
                    bounds.append(
                        [
                            round(x + item["dx"] + l, 2),
                            round(b, 2),
                            round(x + item["dx"] + r, 2),
                            round(t, 2),
                        ]
                    )
                    offset = x + item["dx"]
                    margin = 20 if role == "landing" else 0
                    if previous and bounds[-1][0] <= bounds[-2][2] + margin:
                        left, start = previous
                        width = int(2 * (bounds[-1][2] - start + 150))
                        a, bpen = (
                            MaskPen(gs, 100, width),
                            MaskPen(gs, 100 + offset - start, width),
                        )
                        left.draw(a)
                        glyph.draw(bpen)
                        if margin:
                            for shape_pen in (a, bpen):
                                shape_pen.mask = ImageChops.logical_or(shape_pen.mask, shape_pen.stroke)
                        assert not ImageChops.logical_and(
                            a.mask, bpen.mask
                        ).getbbox(), (role, value, item)
                    previous = glyph, offset
                else:
                    previous = None
                x += item["ax"] + tracking
            gap = min(n[0] - p[2] for p, n in itertools.pairwise(bounds))
            if text == "SHAYE":
                assert len(bounds) == 5 and max(row[3] for row in bounds) <= 681
                assert bounds[0][0] >= 0 and bounds[-1][2] <= x, (role, value, bounds)
                assert not samples or samples[-1]["advance"] < x
            samples.append(
                {
                    "value": value,
                    "advance": x,
                    "minBoxGap": round(gap, 2),
                    "bounds": bounds,
                }
            )
        report["runs"][role] = {
            "text": text,
            "axis": axis,
            "fixed": fixed,
            "strokeEm": .020 if role == "landing" else 0,
            "samples": samples,
        }
k = font.getGlyphSet(location={"wght": 600, "wdth": 50})
pen = BoundsPen(k)
k[font.getBestCmap()[ord("K")]].draw(pen)
report["K_negative_control"] = pen.bounds
assert pen.bounds[3] > 700
print(json.dumps(report))
