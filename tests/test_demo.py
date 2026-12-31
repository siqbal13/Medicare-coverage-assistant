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
STATUS = ("Demo · Not live search · Not medical or coverage advice · Not affiliated with CMS · "
          "Manual snapshot 2026-12-23")
PRIVACY = "This demo runs in your browser. What you type isn't sent anywhere."
UNMATCHED = "This demo answers only the 30 test questions listed below."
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
        for wording in (STATUS, PRIVACY, SUMMARY, *CAVEATS):
            self.assertEqual(text.count(wording), 1, wording)
        terms = re.search(r"<details.*?</details>", text, re.DOTALL)[0]
        self.assertIn("<summary>Usage terms and privacy</summary>", terms)
        for wording in CAVEATS:
            self.assertIn(wording, terms)
        for wording in ("was not independently reviewed", "About this demo",
                        app.CONFIRM_LABEL):
            self.assertNotIn(wording, text)
        order = [text.index(part) for part in (
            STATUS, "<textarea", PRIVACY, 'id="ask"', "Usage terms and privacy</summary>",
            'class="examples"', 'id="result"', "How It Was Tested</h2>", 'class="cards"',
            "See the 30 test questions</summary>", 'id="picker"')]
        self.assertEqual(order, sorted(order))

    def test_page_is_self_contained_with_no_network_code(self):
        markup = re.sub(r"<script.*?</script>", "", self.page, flags=re.DOTALL)
        self.assertIsNone(re.search(
            r"<(input|form|link|img|iframe|object|embed)\b|@import|url\(|\son\w+=", markup))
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

    def assert_reference(self, area, item, heading):
        if not item["passages"]:
            self.assertEqual(area.locator(".info").text_content(), "Information unavailable")
            self.assertEqual(area.locator("a, .passage, .warnings").count(), 0)
            return
        self.assertEqual(area.locator(heading).all_text_contents(),
                         [f"NCD {p['ncd']} — {p['title']}" for p in item["passages"]])
        pages = [(p, g) for p in item["passages"] for g in p["pages"]]
        self.assertEqual(area.locator(".passage p").all_text_contents(),
                         [text for _, g in pages for text in g["paragraphs"]])
        self.assertEqual(area.locator(".page").all_text_contents(),
                         [f"Part {p['part']}, PDF page {g['pdf_page']}" for p, g in pages])
        self.assertEqual(area.locator(".page a").evaluate_all("links => links.map(a => a.href)"),
                         [g["url"] for _, g in pages])
        self.assertEqual(area.locator(".warnings li").all_text_contents(),
                         [warning_text(parts) for parts in item["warnings"]])
        self.assertEqual(
            area.locator(".warnings a").evaluate_all("links => links.map(a => a.href)"),
            [part["url"] for parts in item["warnings"] for part in parts if "url" in part])

    def assert_offline(self):
        self.assertEqual(self.requests, [PAGE.as_uri()])
        self.assertEqual(self.errors, [])

    def test_asking_each_of_the_30_questions_shows_its_reviewed_passage(self):
        page = self.open(offline=True)
        result = page.locator("#result")
        for item in self.data["questions"]:
            with self.subTest(number=item["number"]):
                page.fill("#box", item["question"])
                page.click("#ask")
                self.assertEqual(result.locator(".asked").text_content(),
                                 f"You asked: {item['question']}")
                self.assertEqual(page.input_value("#box"), "")
                self.assert_reference(result, item, "h2")
        self.assert_offline()

    def test_dropdown_lists_all_30_questions_with_their_passages(self):
        page = self.open(offline=True)
        page.click(".questions summary")
        self.assertEqual(page.locator("#picker option").count(), 31)
        listed = page.locator("#listed")
        for item in self.data["questions"]:
            with self.subTest(number=item["number"]):
                page.select_option("#picker", str(item["number"]))
                self.assertEqual(listed.locator(".question").text_content(), item["question"])
                self.assert_reference(listed, item, "h3")
        page.select_option("#picker", "")
        self.assertEqual(page.locator("#listed > *, #result > *").count(), 0)
        self.assert_offline()

    def test_example_buttons_fill_the_box_without_asking(self):
        page = self.open(offline=True)
        buttons = page.locator(".examples button")
        self.assertEqual(buttons.all_text_contents(), [label for label, _ in app.EXAMPLES])
        for index, (label, question) in enumerate(app.EXAMPLES):
            with self.subTest(label=label):
                buttons.nth(index).click()
                self.assertEqual(page.input_value("#box"), question)
                self.assertEqual(
                    [buttons.nth(i).get_attribute("aria-pressed") for i in range(3)],
                    ["true" if i == index else "false" for i in range(3)])
        self.assertEqual(page.locator("#result > *").count(), 0)
        page.press("#box", "End")
        page.keyboard.type(" extra")
        self.assertEqual(page.locator('button[aria-pressed="true"]').count(), 0)
        self.assert_offline()

    def test_only_an_exact_test_question_is_answered(self):
        page = self.open(offline=True)
        result = page.locator("#result")
        item = self.data["questions"][9]
        page.fill("#box", "  " + item["question"].upper().replace(" ", "  ") + "\n")
        page.click("#ask")
        self.assert_reference(result, item, "h2")
        for text in ("Is swallowing therapy covered?", item["question"].rstrip("?"),
                     item["question"] + " please", "<img src=https://example.com/x>"):
            with self.subTest(text=text):
                page.fill("#box", text)
                page.click("#ask")
                self.assertEqual(result.locator(".asked").text_content(), f"You asked: {text}")
                self.assertEqual(result.locator(".info").text_content(), UNMATCHED)
                self.assertEqual(result.locator("a, img, .passage").count(), 0)
        page.fill("#box", "   ")
        page.click("#ask")
        self.assertEqual(result.text_content(), "Enter a question.")
        self.assert_offline()

    def test_stays_light_when_the_computer_is_dark_and_motion_is_reduced(self):
        page = self.open(color_scheme="dark", reduced_motion="reduce")
        colors = page.evaluate("""() => ['body', '#box', '#ask'].map((s) => {
            const style = getComputedStyle(document.querySelector(s));
            return [style.color, style.backgroundColor];
        })""")
        ink = "rgb(34, 34, 34)"
        self.assertEqual(colors, [[ink, "rgb(253, 251, 244)"], [ink, "rgb(255, 255, 255)"],
                                  [ink, "rgb(247, 207, 216)"]])
        page.locator(".examples button").first.click()
        page.click("#ask")
        self.assertEqual(page.evaluate("document.getAnimations().length"), 0)
        self.assert_offline()

    def test_keyboard_and_narrow_window(self):
        page = self.open(viewport={"width": 320, "height": 640})
        self.assertEqual(page.locator("details[open]").count(), 0)

        def tab_to(selector):
            page.keyboard.press("Tab")
            self.assertTrue(page.eval_on_selector(selector, "e => e === document.activeElement"),
                            selector)
            self.assertEqual(page.eval_on_selector(
                selector, "e => getComputedStyle(e).outlineStyle"), "solid", selector)

        for selector in ("#box", "#ask", ".terms summary", ".examples button:first-child"):
            tab_to(selector)
        page.keyboard.press("Enter")
        self.assertEqual(page.input_value("#box"), app.EXAMPLES[0][1])
        page.press("#box", "Enter")
        self.assertGreater(page.locator("#result .warnings li").count(), 0)
        page.locator(".questions summary").focus()
        page.keyboard.press("Enter")
        tab_to("#picker")
        page.keyboard.type("8. ")
        self.assertEqual(page.input_value("#picker"), "8")
        self.assertTrue(page.locator("#listed .warnings").is_visible())
        tab_to("#listed a")
        page.click(".terms summary")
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
