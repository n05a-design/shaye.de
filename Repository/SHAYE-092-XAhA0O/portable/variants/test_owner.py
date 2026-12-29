"""Private E regression checks for the owner review."""
from bs4 import BeautifulSoup
from build import trim_gallery


def check_gallery(upper, lower, expected):
    main = BeautifulSoup("""
        <main><div class="project-story"><section class="lead"></section></div>
        <section id="strecke"><div class="gallery-widget">
        <span data-single-status></span><dialog></dialog>
        </div></section></main>
    """, "html.parser")
    main.section["id"] = "strategie"
    for asset in upper:
        main.section.append(main.new_tag("img", src=f"/media/{asset}-480.webp"))
    widget = main.select_one(".gallery-widget")
    for i, asset in enumerate(lower, 1):
        figure = main.new_tag("figure", id=f"tafel-{i}", attrs={"data-asset": asset})
        figure.append(main.new_tag("img", src=f"/media/{asset}-1800.webp"))
        widget.append(figure)
    trim_gallery(main)
    actual = [f["data-asset"] for f in main.select("figure")]
    if actual != expected or bool(main.dialog) != bool(expected):
        raise ValueError((upper, lower, actual))
    if expected and main.select_one("[data-single-status]").text != f"1 / {len(expected)}":
        raise ValueError("Gallery count")
    for name in ["strategie", "strecke", *(f"tafel-{i+1}" for i in range(len(lower)))]:
        if len(main.select("#" + name)) != 1:
            raise ValueError(f"Missing or duplicate fragment: {name}")
    if len(main.select("#strecke")) != 1:
        raise ValueError("Broken project anchor")


if __name__ == "__main__":
    check_gallery(["m-one"], ["m-one"], [])
    check_gallery(["m-one"], ["m-one", "m-two"], ["m-two"])
    check_gallery(["m-one"], ["m-two"], ["m-two"])
    check_gallery(["m-one"], [], [])
    empty = BeautifulSoup('<main><section id="strecke"></section></main>', "html.parser")
    trim_gallery(empty)
    if not empty.select_one("#strecke") or empty.section:
        raise ValueError("Empty gallery without target")
    print("PASS: five gallery cases, preserved IDs and different renditions")
