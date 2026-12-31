"""The static demo, checked against the reviewed data. Offline; no model calls."""

import hashlib
import html
import importlib.util
import json
import re
import unittest
from pathlib import Path

import app
import audit
import chunk_comparison
import web_support

try:
    from playwright.sync_api import Error as BrowserError, sync_playwright
except ImportError:
    sync_playwright = None

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "demo" / "index.html"
STATUS = ("Demo of reviewed test questions, not live search · Not medical or coverage advice · "
          "Not affiliated with CMS · Snapshot 2026-12-23")
SUMMARY = "Small self-reviewed test from the full app; not a measure of general accuracy."
CAVEATS = (
    "Reviewed reference passage, not a live answer.",
    "The reviewed quote is shown with its surrounding sentences and lists, "
    "word for word from the manual snapshot.",
    "Checked against the full selected sections, including text under Show more, "
    "not only the first passage shown.",
    "Small self-reviewed test, run before the latest gate change; "
    "not a measure of general accuracy.",
    "Scoring was AI-assisted and self-reviewed. Response time covers the Gemini call only, "
    "not search or display.",
    "These results are from the app, which uses a model to select passages. "
    "This page makes no model calls.",
    "PDF links open the files on cms.gov, which may differ from the saved snapshot.",
    "The author reviewed the original supporting quotations on 2026-12-28.",
    "The author checked the 20 displayed passages on 2026-12-31; "
    "they have not been independently reviewed.",
    "A passage answers only the narrow question and is not a complete list of coverage "
    "requirements.",
)
# The reviewed files the page is built from. Update a digest only after reviewing the change.
SOURCE_DIGESTS = {
    "data/reference_passages.json":
        "88df5759065b55b4474a49a7597ebffd725a52661a455ee0dd65c444819973ec",
    "data/reviewed_sections.json":
        "ff5706ed0c40651caaa0d5684c771fb28e570b40938adf2390e400a28fc7eaa3",
    "data/snapshots/manifest.json":
        "7ad062abdac19eab1603a16b92f9b647c4f37ade34cc4d4db5be067f781ba00a",
    "reports/evaluation-set-draft.md":
        "8cbbcd59f8e0da88389833ed4eb56448abe46f8c00c41b343b49228131b22df6",
}

spec = importlib.util.spec_from_file_location("demo_build", ROOT / "demo" / "build.py")
demo_build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo_build)


def embedded_data(page):
    return json.loads(re.search(r'id="demo-data">(.*?)</script>', page, re.DOTALL)[1])


def warning_text(parts):
    return "".join(part["text"] for part in parts)


class DemoDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PAGE.read_text(encoding="utf-8")
        cls.data = embedded_data(cls.page)

    def test_committed_page_is_what_the_source_data_generates(self):
        self.assertTrue(self.page == demo_build.build(),
                        "demo/index.html is out of date; run: .venv/bin/python demo/build.py")

    def test_reviewed_source_files_are_unchanged(self):
        for name, digest in SOURCE_DIGESTS.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)
        manifest = json.loads((audit.SNAPSHOTS / "manifest.json").read_text(encoding="utf-8"))
        for doc in manifest["documents"]:
            pdf = (audit.SNAPSHOTS / doc["file"]).read_bytes()
            self.assertEqual(hashlib.sha256(pdf).hexdigest(), doc["sha256"], doc["file"])
        self.assertIsNone(re.search(r"SHA-256|demo/build\.py|\b[0-9a-f]{64}\b", self.page))

    def test_questions_quotes_sections_and_page_links_match_the_reviewed_sources(self):
        records = chunk_comparison.load_questions()
        entries = web_support.reference_questions()
        documents = {doc["part"]: doc for doc in json.loads(
            (audit.SNAPSHOTS / "manifest.json").read_text(encoding="utf-8"))["documents"]}
        shown = self.data["questions"]
        self.assertEqual([item["number"] for item in shown], list(range(1, 31)))
        self.assertEqual(sum(bool(item["passages"]) for item in shown), 20)
        self.assertEqual(self.data["refusal"], "Information unavailable")
        for record, item in zip(records, shown):
            with self.subTest(number=item["number"]):
                entry = entries[item["number"]]
                self.assertEqual(item["question"], record["question"])
                if record["expected_outcome"] != "answer":
                    self.assertEqual((item["passages"], item["warnings"]), ([], []))
                    continue
                self.assertEqual([(p["part"], p["ncd"]) for p in item["passages"]],
                                 [(s["part"], s["section_id"]) for s in entry["spans"]])
                body = []
                for passage in item["passages"]:
                    pages = json.loads((ROOT / "data" / "extracted" /
                                        f"part{passage['part']}-pages.json").read_text(
                                            encoding="utf-8"))
                    originals = {page["pdf_page"]: "".join(page["text"].split()) for page in pages}
                    for page in passage["pages"]:
                        self.assertEqual(page["url"],
                                         f"{documents[passage['part']]['source_url']}"
                                         f"#page={page['pdf_page']}")
                        # Reflowing may change spacing only, never other characters.
                        self.assertIn("".join("".join(page["paragraphs"]).split()),
                                      originals[page["pdf_page"]])
                        body.extend(page["paragraphs"])
                body = " ".join(" ".join(body).split())
                self.assertTrue(entry["quotes"])
                for quote in entry["quotes"]:
                    self.assertTrue(web_support.find_words(body, quote), quote)
                self.assertTrue(item["warnings"])

    def test_known_warnings_keep_their_wording_and_links(self):
        warnings = self.data["questions"][7]["warnings"]
        retired = next(parts for parts in warnings if warning_text(parts).startswith(
            "Historical reference: NCD 40.5 is marked retired or removed."))
        self.assertEqual([part["text"] for part in retired if "url" in part],
                         ["NCD 40.5", "NCD 100.1"])
        for item in self.data["questions"]:
            for parts in item["warnings"]:
                self.assertNotIn("](", warning_text(parts))
                for part in parts:
                    if "url" in part:
                        self.assertRegex(part["url"], r"^https://www\.cms\.gov/.+\.pdf#page=\d+$")

    def test_notice_results_and_repository_link_are_in_the_page(self):
        # The page keeps dates on one line with non-breaking hyphens.
        text = html.unescape(self.page).replace("\u2011", "-")
        for wording in (app.TAGLINE, "20/20", "10/10", "~1 s", "30 Questions Self Reviewed",
                        'href="https://github.com/siqbal13/Medicare-coverage-assistant"'):
            self.assertIn(wording, text)
        for wording in (STATUS, SUMMARY, *CAVEATS):
            self.assertEqual(text.count(wording), 1, wording)
        about = re.search(r"<details>.*?</details>", text, re.DOTALL)[0]
        for wording in CAVEATS:
            self.assertIn(wording, about)
        self.assertNotIn("was not independently reviewed", text)

    def test_page_is_self_contained_with_no_inputs_or_network_code(self):
        markup = re.sub(r"<script.*?</script>", "", self.page, flags=re.DOTALL)
        self.assertIsNone(re.search(
            r"<(input|textarea|form|link|img|iframe|object|embed)\b|@import|url\(|\son\w+=",
            markup))
        self.assertIsNone(re.search(
            r"<script[^>]*\ssrc=|\bfetch\(|XMLHttpRequest|sendBeacon|WebSocket|innerHTML|"
            r"localStorage|document\.cookie|GEMINI_API_KEY|googleapis", self.page))
        self.assertIn("default-src 'none'", self.page)


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class DemoBrowserTests(unittest.TestCase):
    """Drive the page from file:// in the installed Google Chrome."""

    @classmethod
    def setUpClass(cls):
        cls.data = embedded_data(PAGE.read_text(encoding="utf-8"))
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        try:
            cls.browser = cls.playwright.chromium.launch(channel="chrome")
        except BrowserError:
            raise unittest.SkipTest("Google Chrome is not available")
        cls.addClassCleanup(cls.browser.close)

    def open(self, **options):
        context = self.browser.new_context(**options)
        self.addCleanup(context.close)
        page = context.new_page()
        self.requests, self.errors = [], []
        page.on("request", lambda request: self.requests.append(request.url))
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        page.on("console", lambda message: message.type == "error"
                and self.errors.append(message.text))
        page.goto(PAGE.as_uri())
        return page

    def test_every_question_shows_its_passages_links_and_warnings(self):
        page = self.open(offline=True)
        self.assertEqual(page.locator("#picker option").count(), 31)
        self.assertEqual(page.locator("#result > *").count(), 0)
        result = page.locator("#result")
        for item in self.data["questions"]:
            with self.subTest(number=item["number"]):
                page.select_option("#picker", str(item["number"]))
                self.assertEqual(result.locator(".question").text_content(), item["question"])
                if not item["passages"]:
                    self.assertEqual(result.locator(".info").text_content(),
                                     "Information unavailable")
                    self.assertEqual(result.locator("a, .passage, .warnings").count(), 0)
                    continue
                self.assertEqual(result.locator("h2").all_text_contents(),
                                 [f"NCD {p['ncd']} — {p['title']}" for p in item["passages"]])
                pages = [(p, g) for p in item["passages"] for g in p["pages"]]
                self.assertEqual(result.locator(".passage p").all_text_contents(),
                                 [text for _, g in pages for text in g["paragraphs"]])
                self.assertEqual(result.locator(".page").all_text_contents(),
                                 [f"Part {p['part']}, PDF page {g['pdf_page']}" for p, g in pages])
                self.assertEqual(
                    result.locator(".page a").evaluate_all("links => links.map(a => a.href)"),
                    [g["url"] for _, g in pages])
                self.assertEqual(result.locator(".warnings li").all_text_contents(),
                                 [warning_text(parts) for parts in item["warnings"]])
                self.assertEqual(
                    result.locator(".warnings a").evaluate_all("links => links.map(a => a.href)"),
                    [part["url"] for parts in item["warnings"] for part in parts if "url" in part])
        page.select_option("#picker", "")
        self.assertEqual(page.locator("#result > *").count(), 0)
        self.assertEqual(self.requests, [PAGE.as_uri()])
        self.assertEqual(self.errors, [])

    def test_example_buttons_show_their_reviewed_passages(self):
        page = self.open(offline=True)
        buttons = page.locator(".examples button")
        self.assertEqual(buttons.all_text_contents(), [label for label, _ in app.EXAMPLES])
        for index, (label, question) in enumerate(app.EXAMPLES):
            with self.subTest(label=label):
                item = next(q for q in self.data["questions"] if q["question"] == question)
                buttons.nth(index).click()
                self.assertEqual(page.input_value("#picker"), str(item["number"]))
                self.assertEqual(page.locator("#result .question").text_content(), question)
                self.assertEqual(page.locator("#result .passage p").all_text_contents(),
                                 [text for p in item["passages"] for g in p["pages"]
                                  for text in g["paragraphs"]])
                self.assertEqual(page.locator("#result .warnings li").all_text_contents(),
                                 [warning_text(parts) for parts in item["warnings"]])
                self.assertEqual(
                    [buttons.nth(i).get_attribute("aria-pressed") for i in range(3)],
                    ["true" if i == index else "false" for i in range(3)])
        page.select_option("#picker", "2")
        self.assertEqual(page.locator('button[aria-pressed="true"]').count(), 0)
        self.assertEqual(self.requests, [PAGE.as_uri()])
        self.assertEqual(self.errors, [])

    def test_stays_light_when_the_computer_is_dark_and_motion_is_reduced(self):
        page = self.open(color_scheme="dark", reduced_motion="reduce")
        colors = page.evaluate("""() => ['body', '#picker', '.status'].map((s) => {
            const style = getComputedStyle(document.querySelector(s));
            return [style.color, style.backgroundColor];
        })""")
        ink, clear = "rgb(34, 34, 34)", "rgba(0, 0, 0, 0)"
        self.assertEqual(colors, [[ink, "rgb(253, 251, 244)"], [ink, "rgb(255, 255, 255)"],
                                  [ink, clear]])
        page.locator(".examples button").first.click()
        self.assertEqual(page.evaluate("document.getAnimations().length"), 0)
        self.assertEqual(self.errors, [])

    def test_keyboard_and_narrow_window(self):
        page = self.open(viewport={"width": 320, "height": 640})
        outline = "e => getComputedStyle(e).outlineStyle"
        self.assertFalse(page.eval_on_selector("details", "e => e.open"))
        picker = page.locator("#picker").bounding_box()
        first = page.locator(".examples button").first.bounding_box()
        self.assertEqual(picker["height"], first["height"])
        self.assertLess(first["y"] - (picker["y"] + picker["height"]), 16)
        for selector in ("#picker", ".examples button:first-child"):
            page.keyboard.press("Tab")
            self.assertTrue(page.eval_on_selector(selector, "e => e === document.activeElement"),
                            selector)
            self.assertEqual(page.eval_on_selector(selector, outline), "solid")
        page.keyboard.press("Enter")
        self.assertEqual(page.input_value("#picker"), "1")
        page.locator("#picker").focus()
        self.assertEqual(page.evaluate("document.activeElement.id"), "picker")
        self.assertEqual(page.eval_on_selector("#picker", "e => getComputedStyle(e).outlineStyle"),
                         "solid")
        page.keyboard.type("8. ")
        self.assertEqual(page.input_value("#picker"), "8")
        self.assertGreater(page.locator(".warnings li").count(), 0)
        self.assertTrue(page.locator(".warnings").is_visible())
        page.locator("summary").focus()
        page.keyboard.press("Enter")
        self.assertTrue(page.eval_on_selector("details", "e => e.open"))
        page.keyboard.press("Tab")
        self.assertTrue(page.eval_on_selector(".repository a", "e => e === document.activeElement"))
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
        self.assertEqual(self.errors, [])

    def test_only_expected_https_links_become_clickable(self):
        page = self.open()
        urls = ["javascript:alert(1)", "http://www.cms.gov/a", "https://example.com/a",
                "not a url", "https://www.cms.gov/a.pdf#page=2"]
        self.assertEqual(page.evaluate("urls => urls.map(u => link('x', u).nodeName)", urls),
                         ["#text", "#text", "#text", "#text", "A"])


if __name__ == "__main__":
    unittest.main()
