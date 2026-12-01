"""Verify the shipped downloads against every current mission, including the reserves."""
import hashlib
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "scratchjr/resurse"
COURSE = "stafeta muzeu autobuz spectacol curier atelier fabrica submarin reciclare gradinar".split()


class TabletResources(unittest.TestCase):
    def test_png_downloads_match_the_lesson_art(self):
        for n in range(5, 11):
            with self.subTest(lesson=n):
                self.check_png_pack(n)

    def check_png_pack(self, n):
        folder = DOWNLOADS / f"lectia-{n:02}-png"
        with ZipFile(DOWNLOADS / f"lectia-{n:02}.zip") as lesson, ZipFile(folder.with_suffix(".zip")) as pngs:
            svg_names = {Path(p).with_suffix(".png").as_posix() for p in lesson.namelist() if p.endswith(".svg")}
            self.assertEqual(svg_names, {p for p in pngs.namelist() if p.endswith(".png")})
            self.assertEqual({Path(p).name for p in svg_names}, {p.name for p in folder.glob("*.png")})
            for name in svg_names:
                download = folder / Path(name).name
                self.assertEqual(download.read_bytes(), pngs.read(name))
                self.assertEqual(download.read_bytes(), lesson.read("PNG/" + name))
                with Image.open(download) as image:
                    self.assertEqual(image.format, "PNG")
                    if name.startswith("Personaje/"):
                        self.assertEqual(image.getchannel("A").getextrema(), (0, 255))
                    else:
                        self.assertEqual(image.size, (480, 360))

    def test_asset_coverage_and_runnable_examples(self):
        with ZipFile(DOWNLOADS / "biblioteca.sjr") as library, ZipFile(DOWNLOADS / "toate-resursele.zip") as full:
            data = json.loads(library.read("project/data.json"))["json"]
            custom = set()
            registered = {s["md5"] for page in data["pages"] for key in data[page]["sprites"]
                          if (s := data[page][key])["type"] == "sprite"}
            for n, slug in enumerate(COURSE, 1):
                lesson = ROOT / f"materiale/Lectia_{n:02}_ScratchJr"
                manifest = json.loads((lesson / f"{slug}.json").read_bytes())
                with ZipFile(DOWNLOADS / f"lectia-{n:02}.zip") as pack:
                    paths = pack.namelist()
                    self.assertFalse(any(name.endswith(".sjr") for name in paths))
                    drawings = {hashlib.md5(pack.read(p)).hexdigest() + ".svg" for p in paths if p.endswith(".svg")}
                    for name in paths:
                        self.assertEqual(full.read(f"Lectia-{n:02}-{slug}/{name}"), pack.read(name))
                    for project in manifest["projects"]:
                        for page in project["pages"]:
                            expected = [("backgrounds", page["background"])] + [
                                ("characters", s["asset"]) for s in page["sprites"]]
                            for kind, asset in expected:
                                if n <= 4:
                                    folder = "Decoruri" if kind == "backgrounds" else "Personaje"
                                    self.assertIn(f"{folder}/{asset}", paths)
                                else:
                                    custom.add(f"project/{kind}/{asset}")
                                    self.assertIn(asset, drawings)
                                    self.assertEqual(hashlib.md5(library.read(f"project/{kind}/{asset}")).hexdigest(), asset[:-4])
                                    self.assertIn(f"project/thumbnails/{asset[:-4]}.png", library.namelist())
                                    if kind == "characters":
                                        self.assertIn(asset, registered)
                            if '"playsnd"' in json.dumps(page):
                                self.assertIn("Sunete/pop.mp3", paths)
                example = next(p for p in manifest["projects"] if p["key"] == ("m4" if n == 6 else "m3"))
                solution = lesson / f"solutii_{slug}" / example["file"]
                with ZipFile(solution) as sjr:
                    native = json.loads(sjr.read("project/data.json"))["json"]
                    self.assertTrue(any(sprite.get("scripts") for page in native["pages"]
                                        for sprite in (native[page][key] for key in native[page]["sprites"])))
                site = (DOWNLOADS / "index.html").read_text(encoding="utf-8")
                self.assertIn("../../" + solution.relative_to(ROOT).as_posix(), site)
            self.assertEqual(custom, {k for k in library.namelist() if k.endswith(".svg")})


if __name__ == "__main__":
    unittest.main()
