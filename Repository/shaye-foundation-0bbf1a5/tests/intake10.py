"""Private photo candidates, disposable synthetic inputs only."""
import json
import sys
import tempfile
from pathlib import Path
from PIL import Image, UnidentifiedImageError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from intake import intake, need, identity

with tempfile.TemporaryDirectory() as tmp:
    local = Path(tmp).resolve()
    src = local / "inbox" / "demo"
    src.mkdir(parents=True)
    photos = []
    for i in range(300):
        name = f"bild-{i}.png"
        exif = Image.Exif()
        exif[270] = "private metadata"
        Image.new("RGB", (512 if i == 0 else 32, 24), (i % 256, i // 256, 42)).save(src / name, exif=exif)
        photos.append(dict(file=name, selected=True, caption=str(i), alt=f"Test {i}", rightsBasis="fixture"))
    spec = dict(id="testfotos", title="Test", summary="Demo", photos=photos + [photos[0]])

    def run(previous=""):
        (src / "series.json").write_text(json.dumps(spec))
        return intake("demo", True, previous, test_root=local)

    first = run()
    need(first["selected"] == 300 and first["release"] == "HOLD", "dedup")
    folder = local / ("intake-" + first["key"])
    again = run()
    need(again["key"] == first["key"] and again["cacheHits"] == 301, "repeat")
    db = json.loads((folder / "catalog.json").read_bytes())
    page = db["pages"][-1]
    need(len(page["images"]) == len(page["alt"]) == 300, "selection")
    media = db["media"][page["images"][0]]
    need([s["width"] for s in media["sizes"]] == [480, 512], "widths")
    for size in media["sizes"]:
        with Image.open(folder / "public" / size["url"][1:]) as im:
            need(not im.getexif() and "icc_profile" not in im.info, "metadata")
    spec.update(id="folge", photos=[photos[1], dict(photos[2], selected=False)])
    second = run(first["key"])
    need(second["selected"] == 1 and identity(folder) == first["key"], "additive")
    (src / "bad.png").write_bytes(b"broken")
    spec["photos"] = [dict(photos[0], file="bad.png")]
    try:
        run()
    except UnidentifiedImageError:
        pass
    else:
        raise RuntimeError("broken image accepted")
    (folder / "selection.html").write_text("changed")
    try:
        run(first["key"])
    except ValueError as exc:
        need(str(exc) == "previous intake changed", "wrong refusal")
    else:
        raise RuntimeError("tampered source accepted")
    print("PASS 300 photos, duplicate, cache, widths, metadata, selection, additive batch, corrupt image, changed basis")
