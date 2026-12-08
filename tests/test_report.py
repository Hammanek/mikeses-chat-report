import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []
        self.ids = []
        self.anchors = []
        self.details = 0
        self.summaries = 0
        self._details_stack = []
        self._suppressed_text_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self._suppressed_text_depth += 1
        attributes = dict(attrs)
        self.tags.append((tag, attributes))
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if tag == "a" and attributes.get("href", "").startswith("#"):
            self.anchors.append(attributes["href"][1:])
        if tag == "details":
            self.details += 1
            self._details_stack.append(False)
        elif tag == "summary" and self._details_stack:
            self.summaries += 1
            self._details_stack[-1] = True

    def handle_endtag(self, tag):
        if tag == "details" and self._details_stack:
            self._details_stack.pop()
        if tag in {"script", "style"} and self._suppressed_text_depth:
            self._suppressed_text_depth -= 1

    def handle_data(self, data):
        if not self._suppressed_text_depth:
            self.text.append(data)

    @property
    def visible_text(self):
        return " ".join(" ".join(self.text).split())


class ReportContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "index.html"
        cls.raw = cls.path.read_text(encoding="utf-8") if cls.path.exists() else ""
        cls.parser = ReportParser()
        cls.parser.feed(cls.raw)

    def test_document_uses_czech_and_mobile_viewport_without_zoom_lock(self):
        html_tags = [attrs for tag, attrs in self.parser.tags if tag == "html"]
        self.assertTrue(html_tags, "Missing html element")
        self.assertEqual(html_tags[0].get("lang"), "cs")
        viewport = next(
            (attrs.get("content", "") for tag, attrs in self.parser.tags
             if tag == "meta" and attrs.get("name") == "viewport"),
            "",
        )
        self.assertIn("width=device-width", viewport)
        self.assertIn("initial-scale=1", viewport)
        self.assertIn("viewport-fit=cover", viewport)
        self.assertNotIn("user-scalable=no", viewport)
        self.assertNotIn("maximum-scale=1", viewport)

    def test_has_one_main_and_one_h1(self):
        self.assertEqual(sum(tag == "main" for tag, _ in self.parser.tags), 1)
        self.assertEqual(sum(tag == "h1" for tag, _ in self.parser.tags), 1)

    def test_has_all_report_sections_and_valid_internal_anchors(self):
        required = {"prehled", "prasata", "incel", "urazky", "statistiky", "bany", "metodika"}
        self.assertTrue(required.issubset(set(self.parser.ids)))
        self.assertIn("metodika", self.parser.anchors)
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)), "Duplicate element IDs")
        self.assertTrue(set(self.parser.anchors).issubset(set(self.parser.ids)), "Broken internal anchor")

    def test_heading_levels_do_not_skip(self):
        levels = [int(tag[1]) for tag, _ in self.parser.tags if re.fullmatch(r"h[1-6]", tag)]
        self.assertTrue(levels, "No headings found")
        self.assertEqual(levels[0], 1)
        for previous, current in zip(levels, levels[1:]):
            self.assertLessEqual(current, previous + 1, f"Heading jumps from h{previous} to h{current}")

    def test_quotes_use_native_details_with_summaries(self):
        self.assertGreaterEqual(self.parser.details, 5)
        self.assertEqual(self.parser.details, self.parser.summaries)
        self.assertNotIn("open=\"open\"", self.raw)

    def test_has_no_external_runtime_dependencies(self):
        forbidden = []
        for tag, attrs in self.parser.tags:
            if tag == "script" and attrs.get("src"):
                forbidden.append((tag, attrs["src"]))
            if tag == "link" and "stylesheet" in attrs.get("rel", "") and attrs.get("href", "").startswith(("http://", "https://", "//")):
                forbidden.append((tag, attrs["href"]))
            if tag in {"img", "iframe", "video", "audio"} and attrs.get("src", "").startswith(("http://", "https://", "//")):
                forbidden.append((tag, attrs["src"]))
        self.assertEqual(forbidden, [])

    def test_context_warning_distinguishes_chat_from_real_people(self):
        text = self.parser.visible_text.casefold()
        self.assertIn("chatových projevů", text)
        self.assertIn("skutečných osob", text)
        self.assertIn("metodika", text)

    def test_key_statistics_survive_in_the_report(self):
        text = self.parser.visible_text.casefold()
        self.assertRegex(text, r"611\s+tis[ií]c")
        self.assertIn("spankyvole", text)
        self.assertRegex(text, r"72\s+sexu")
        self.assertIn("nicoto9", text)
        self.assertRegex(text, r"8\s+ban")

    def test_no_definitive_incel_diagnosis_is_presented(self):
        text = self.parser.visible_text.casefold()
        self.assertIn("jednoznačného incela", text)
        self.assertRegex(text, r"(?:nebyl|nen[ií])\s+(?:doložen|prok[áa]z[áa]n|nalezen)|ž[áa]dn[ée]ho jednoznačn[ée]ho incela")

    def test_report_exposes_canonical_public_permalink(self):
        self.assertIn("https://hammanek.github.io/mikeses-chat-report/", self.raw)

    def test_share_controls_have_accessible_feedback(self):
        buttons = [attrs for tag, attrs in self.parser.tags if tag == "button" and attrs.get("id") == "share-button"]
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].get("type"), "button")
        statuses = [attrs for tag, attrs in self.parser.tags if attrs.get("id") == "share-status"]
        self.assertEqual(len(statuses), 1)
        self.assertEqual(statuses[0].get("aria-live"), "polite")

    def test_css_supports_keyboard_and_reduced_motion_users(self):
        self.assertIn(":focus-visible", self.raw)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.raw)
        self.assertIn("env(safe-area-inset-top", self.raw)
        self.assertIn("env(safe-area-inset-bottom", self.raw)

    def test_css_guards_long_content_and_navigation_against_overflow(self):
        compact = re.sub(r"\s+", "", self.raw)
        self.assertIn("overflow-wrap:anywhere", compact)
        self.assertIn("min-width:0", compact)
        self.assertIn("overflow-x:auto", compact)
        self.assertIn("max-width:100%", compact)

    def test_share_script_uses_canonical_url_and_progressive_fallbacks(self):
        self.assertIn('const REPORT_URL = "https://hammanek.github.io/mikeses-chat-report/";', self.raw)
        self.assertIn("navigator.share", self.raw)
        self.assertIn("navigator.clipboard.writeText(REPORT_URL)", self.raw)
        self.assertNotIn("alert(", self.raw)

    def test_favicon_is_embedded_to_avoid_missing_favicon_request(self):
        icons = [attrs.get("href", "") for tag, attrs in self.parser.tags if tag == "link" and "icon" in attrs.get("rel", "").split()]
        self.assertTrue(icons, "No declared favicon; browsers request /favicon.ico automatically")
        self.assertTrue(all(href.startswith("data:image/svg+xml,") for href in icons), "Favicon must not require a network request")

    def test_parser_excludes_script_and_style_from_visible_content(self):
        parser = ReportParser()
        parser.feed("<main><p>viditelný obsah</p><script>tajný incel skript</script><style>.tajny-styl{color:red}</style></main>")
        self.assertIn("viditelný obsah", parser.visible_text)
        self.assertNotIn("tajný incel skript", parser.visible_text)
        self.assertNotIn("tajny-styl", parser.visible_text)

    def test_safe_area_layout_covers_edges_and_sticky_controls(self):
        compact = re.sub(r"\s+", "", self.raw)
        self.assertIn("env(safe-area-inset-left", compact)
        self.assertIn("env(safe-area-inset-right", compact)
        self.assertIn("top:env(safe-area-inset-top", compact)
        self.assertIn("scroll-padding-top:calc(5.5rem+env(safe-area-inset-top", compact)

    def test_definitive_incel_diagnosis_would_break_content_contract(self):
        text = self.parser.visible_text.casefold()
        self.assertNotRegex(text, r"\b(?:je|byl|byla|bylo|jsou)\s+(?:prokázaný|prokázaná|jednoznačný|jednoznačná)\s+incel\b")
        self.assertNotRegex(text, r"\b(?:je|byl|byla|bylo|jsou)\s+(?:prokázaný|prokázaná|jednoznačný|jednoznačná)\s+úchylák\b")


if __name__ == "__main__":
    unittest.main()
