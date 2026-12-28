"""The README shows pictures and leads to other pages. All of them have to be there."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def anchors(page):
    """The places GitHub makes of a page's headings."""
    return {re.sub(r"[^\w\- ]", "", line.lstrip("# ").strip().lower()).replace(" ", "-")
            for line in page.read_text(encoding="utf-8").splitlines() if line.startswith("#")}


class ReadmeTests(unittest.TestCase):
    def test_every_picture_is_there(self):
        named = re.findall(r'(?:src|srcset)="(docs/[^"]+)"', README)
        self.assertGreater(len(named), 5)
        self.assertEqual([], [name for name in named if not (ROOT / name).is_file()])

    def test_moving_pictures_play_for_everybody(self):
        # On a PC for music many turn the animations of Windows off. A still picture would hide from them what Third Hand does.
        self.assertNotIn("prefers-reduced-motion", README)

    def test_every_link_into_the_project_leads_somewhere(self):
        for page, place in re.findall(r"\]\((?!https?:)([^)#]+)#?([^)]*)\)", README):
            with self.subTest(page=page, place=place):
                self.assertTrue((ROOT / page).is_file())
                if place:
                    self.assertIn(place, anchors(ROOT / page))


if __name__ == "__main__":
    unittest.main()
