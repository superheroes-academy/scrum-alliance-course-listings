"""Keep hosted course descriptions compatible with Scrum Alliance embeds."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHILD = re.compile(
    r"^https://cdnjs\.cloudflare\.com/ajax/libs/iframe-resizer/4\.\d+\.\d+/"
    r"iframeResizer\.contentWindow\.min\.js$"
)


class PageContract(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.scripts = []
        self.redirects = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"])
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirects.append(attrs.get("content", ""))


class CourseEmbedTests(unittest.TestCase):
    def test_every_brock_course_page_supports_parent_height_updates(self):
        courses = sorted(ROOT.glob("*-brock.html"))
        self.assertGreaterEqual(len(courses), 12)
        for page in courses:
            with self.subTest(page=page.name):
                contract = PageContract(page.read_text(encoding="utf-8"))
                self.assertFalse(contract.redirects, "Embedded course pages must retain their content")
                children = [src for src in contract.scripts if CHILD.fullmatch(src)]
                self.assertEqual(len(children), 1, "The parent resizer needs exactly one compatible child script")

    def test_shared_generator_preserves_the_resizing_contract(self):
        generator = (ROOT / "scripts/generate-brock-course-series.mjs").read_text(encoding="utf-8")
        self.assertIn(
            '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/iframe-resizer/4.3.7/iframeResizer.contentWindow.min.js"></script>',
            generator,
        )


if __name__ == "__main__":
    unittest.main()
