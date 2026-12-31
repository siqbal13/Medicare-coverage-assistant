import contextlib
import html
import io
import json
import re
import sys
import threading
import unittest
from types import SimpleNamespace
from unittest import mock

import numpy as np
import streamlit as st
import toml
from streamlit.delta_generator import DeltaGenerator
from streamlit.testing.v1 import AppTest

import answers
import app as app_module
import audit
import chunk_comparison
import embedding_cache
import section_catalog
import web_support
from test_answers import FakeRetriever


class PassageFormattingTests(unittest.TestCase):
    def test_reflows_lines_and_joins_separate_bullet_markers(self):
        source = ("A policy line wraps\nonto the next line.\n\n"
                  "•\nA bullet wraps\nonto another line.\n"
                  "• Another bullet\ncontinues.\n\ni.\nStroke;\n"
                  "ii. All-cause mortality;\n\nA hyphen-\nated word remains unchanged.")
        rendered = app_module.format_passage(source)
        self.assertIn("A policy line wraps onto the next line.", rendered)
        self.assertIn("• A bullet wraps onto another line.", rendered)
        self.assertIn("• Another bullet continues.", rendered)
        self.assertIn("i. Stroke;", rendered)
        self.assertIn("ii. All-cause mortality;", rendered)
        self.assertIn("hyphen- ated", rendered)
        self.assertEqual("".join(source.split()), "".join(rendered.split()))

    def test_source_markup_is_escaped_without_using_html_rendering(self):
        source = "<script>alert('x')</script> [link](https://bad.test) *literal* & value"
        escaped = app_module.plain_markdown(source)
        self.assertNotIn("<script>", escaped)
        self.assertIn("&lt;script&gt;", escaped)
        self.assertIn(r"\[link\]\(https://bad\.test\)", escaped)
        unescaped = re.sub(r"\\([\\`*_{}\[\]()#+.!>~|$=-])", r"\1", escaped)
        self.assertEqual(html.unescape(unescaped), source)

    def test_full_section_fences_become_wrapped_text_and_keep_links(self):
        original = ("[PDF page 2](https://example.test/a#page=2)\n\n"
                    "```text\nSource line\ncontinues.\n```\n\n"
                    "```json\n[\n  [\"value\", \"other\"]\n]\n```")
        with mock.patch.object(app_module.st, "markdown") as markdown:
            app_module.show_full_result(original)
        rendered = [call.args[0] for call in markdown.call_args_list]
        self.assertTrue(any("https://example.test/a#page=2" in text for text in rendered))
        self.assertTrue(any("Source line continues" in text for text in rendered))
        self.assertFalse(any("```" in text for text in rendered))
        self.assertTrue(all(not call.kwargs.get("unsafe_allow_html")
                            for call in markdown.call_args_list))


class Clock:
    def __init__(self):
        self.value = 0.0

    def __call__(self):
        return self.value


class LimiterTests(unittest.TestCase):
    def test_minute_inflight_and_session_day_limits(self):
        clock = Clock()
        limiter = web_support.RequestLimiter(clock)
        session = []
        limiter.acquire(session)
        with self.assertRaises(web_support.LimitReached) as caught:
            limiter.acquire([])
        self.assertEqual(caught.exception.reason, "in_progress")
        limiter.release()
        clock.value = 59
        with self.assertRaises(web_support.LimitReached) as caught:
            limiter.acquire(session)
        self.assertEqual((caught.exception.reason, caught.exception.wait_seconds), ("minute", 1))
        for i in range(1, 10):
            clock.value = i * 60
            limiter.acquire(session)
            limiter.release()
        clock.value = 600
        with self.assertRaises(web_support.LimitReached) as caught:
            limiter.acquire(session)
        self.assertEqual((caught.exception.reason, caught.exception.wait_seconds),
                         ("daily", 86400 - 600))
        clock.value = 86400
        limiter.acquire(session)
        limiter.release()
        self.assertEqual(len(session), 10)

    def test_global_daily_limit_and_restart(self):
        clock = Clock()
        limiter = web_support.RequestLimiter(clock)
        for i in range(30):
            clock.value = i * 60
            limiter.acquire([])
            limiter.release()
        clock.value = 30 * 60
        with self.assertRaises(web_support.LimitReached) as caught:
            limiter.acquire([])
        self.assertEqual(caught.exception.wait_seconds, 86400 - 1800)
        fresh = web_support.RequestLimiter(clock)
        fresh.acquire([])
        fresh.release()

    def test_concurrent_attempts_reserve_only_one_slot(self):
        limiter = web_support.RequestLimiter(Clock())
        barrier = threading.Barrier(8)
        results = []

        def reserve():
            barrier.wait()
            try:
                limiter.acquire([])
                results.append("accepted")
            except web_support.LimitReached:
                results.append("rejected")

        threads = [threading.Thread(target=reserve) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(results.count("accepted"), 1)
        self.assertEqual(results.count("rejected"), 7)
        limiter.release()


LIST_SOURCE = ("Intro. The registry must predict each of these outcomes: \n \n"
               "i. \nStroke; \nii. All-cause mortality; \niii. TIAs; \n"
               "iv. Quality of Life. \n \n6. The registry shall collect data.")


class ListCompletionTests(unittest.TestCase):
    def excerpt(self, text, last_words):
        end, partial = web_support.complete_list(
            text, 0, text.index(last_words) + len(last_words))
        return text[:end], partial

    def test_list_introduced_by_the_excerpt_is_included_and_stops_at_next_item(self):
        shown, partial = self.excerpt(LIST_SOURCE, "outcomes:")
        self.assertTrue(shown.endswith("iv. Quality of Life."))
        self.assertFalse(partial)
        shown, _ = self.excerpt(LIST_SOURCE, "Stroke;")
        self.assertTrue(shown.endswith("iv. Quality of Life."))

    def test_wrapped_following_sentence_nested_items_and_closing_paragraph(self):
        text = ("Members who meet either of the\nfollowing conditions.\n\n"
                "1. First, including:\n• one;\n• two; and\n\n"
                "2. Second applies.\n\nThe determination is made locally.")
        shown, partial = self.excerpt(text, "conditions.")
        self.assertTrue(shown.endswith("2. Second applies."))
        self.assertFalse(partial)

    def test_unmarked_items_run_to_the_next_manual_heading(self):
        text = ("Exceptions within the past 40 days:\n\nPacemakers: allowed;\n\n"
                "Replacement: allowed.\n\nC. Nationally Non-Covered Indications\n\nN/A")
        shown, partial = self.excerpt(text, "40 days:")
        self.assertTrue(shown.endswith("Replacement: allowed."))
        self.assertFalse(partial)

    def test_ordinary_text_and_complete_lists_are_unchanged(self):
        ordinary = "A policy applies. \nMore detail follows here.\n\nAnother paragraph."
        self.assertEqual(self.excerpt(ordinary, "applies."), ("A policy applies.", False))
        sibling = "Criteria:\na. one; and\nb. two.\n\n2. \nAnother topic."
        self.assertEqual(self.excerpt(sibling, "b. two."),
                         ("Criteria:\na. one; and\nb. two.", False))

    def test_unfinished_or_oversized_list_is_flagged(self):
        for text, last_words in (
            ("1. Alpha;\n2. Beta;\n3. Gamma.", "2. Beta;"),
            ("• Used in one or more\ncompendia.", "one or more"),
            ("Items:\n• " + "x" * web_support.MAX_LIST_CHARS + "\n• end.", "Items:"),
        ):
            with self.subTest(last_words=last_words):
                shown, partial = self.excerpt(text, last_words)
                self.assertTrue(shown.endswith(last_words))
                self.assertTrue(partial)


class RankingTests(unittest.TestCase):
    def setUp(self):
        source = "https://example.test/part1.pdf"
        self.pages = [{"pdf_page": 1, "text": "alpha first"},
                      {"pdf_page": 2, "text": "second omega"}]
        self.section = {
            "id": "20.1", "title": "Example",
            "start": {"pdf_page": 1, "offset": 0},
            "end_exclusive": {"pdf_page": 2, "offset": len(self.pages[1]["text"])},
        }
        text = "alpha first\nsecond omega"
        start, end = text.index("first"), text.index("second") + len("second")
        self.chunk = {
            "part": 1, "section_id": "20.1", "chunk_id": "a",
            "section_char_start": start, "section_char_end": end,
            "text": text[start:end], "policy_status": {"value": "unknown"},
        }
        verified = {"part": 1, "section_id": "20.1", "title": "Example",
                    "source_url": source, "pages": self.pages}
        self.result = {"passages": [{"part": 1, "section_id": "20.1"}],
                       "sections": [verified]}
        self.retriever = mock.Mock()
        self.retriever.resolve_sections.return_value = [verified]
        self.retriever.section_map = {(1, "20.1"): (
            self.section, self.pages, {"source_url": source})}
        self.retriever.chunks = [self.chunk]
        self.retriever.vectors = np.array([[1.0, 0.0]], dtype=np.float32)
        self.retriever.model.query_embed.side_effect = lambda _: iter(
            [np.array([1.0, 0.0], dtype=np.float32)])

    def test_splits_selected_chunk_on_pdf_pages(self):
        ranked = web_support.ranked_passage("question", self.result, self.retriever)
        self.assertEqual([page["text"] for page in ranked["pages"]], ["first", "second"])
        self.assertEqual([page["url"] for page in ranked["pages"]],
                         ["https://example.test/part1.pdf#page=1",
                          "https://example.test/part1.pdf#page=2"])

    def test_introduced_list_is_shown_across_pdf_pages(self):
        self.pages[0]["text"] = "These outcomes:\ni. \nStroke;"
        self.pages[1]["text"] = "ii. TIAs.\n\nUnrelated closing text."
        self.section["end_exclusive"]["offset"] = len(self.pages[1]["text"])
        self.chunk.update(section_char_start=0, section_char_end=len("These outcomes:"),
                          text="These outcomes:")
        ranked = web_support.ranked_passage("question", self.result, self.retriever)
        self.assertEqual([(page["pdf_page"], page["text"]) for page in ranked["pages"]],
                         [(1, "These outcomes:\ni. \nStroke;"), (2, "ii. TIAs.")])
        self.assertTrue(ranked["pages"][1]["url"].endswith("#page=2"))
        self.assertFalse(ranked["partial_list"])

    def test_unselected_chunk_is_not_displayed_even_if_scored_higher(self):
        unselected = {**self.chunk, "part": 2, "section_id": "99.1", "chunk_id": "b"}
        self.retriever.chunks = [self.chunk, unselected]
        self.retriever.vectors = np.array([[0.5, 0], [1.0, 0]], dtype=np.float32)
        ranked = web_support.ranked_passage("question", self.result, self.retriever)
        self.assertEqual(ranked["section_id"], "20.1")

    def test_tampered_chunk_or_source_abstains(self):
        self.chunk["text"] = "unverified"
        with self.assertRaises(answers.EvidenceError):
            web_support.ranked_passage("question", self.result, self.retriever)
        self.chunk["text"] = "first\nsecond"
        self.retriever.resolve_sections.return_value = []
        with self.assertRaises(answers.EvidenceError):
            web_support.ranked_passage("question", self.result, self.retriever)


def fake_retriever(relevant=True, text="Written policy text and applicable conditions.",
                   chunk_end=None):
    retriever = FakeRetriever([{
        "id": "p1", "part": 1, "section_id": "20.1", "title": "Example",
        "pdf_page": 1, "source_url": "https://example.test/part1.pdf",
        "text": text, "policy_status": "unknown",
    }])
    retriever.passages_relevant = mock.Mock(return_value=relevant)
    retriever.model = mock.Mock()
    retriever.model.query_embed.side_effect = lambda _: iter(
        [np.array([1.0, 0.0], dtype=np.float32)])
    retriever.vectors = np.array([[1.0, 0.0]], dtype=np.float32)
    retriever.chunks = [{
        "part": 1, "section_id": "20.1", "chunk_id": "example",
        "section_char_start": 0, "section_char_end": chunk_end or len(text),
        "text": text[:chunk_end],
        "policy_status": {"value": "unknown"},
    }]
    return retriever


# The question box is the page's only text field, now a text area so long questions wrap.
AppTest.text_input = AppTest.text_area


def ask_button(app):
    return next(button for button in app.button if button.label == "Ask")


class ErrorLoggingTests(unittest.TestCase):
    SECRETS = ("SENTINEL-question", "SENTINEL-passage", "SENTINEL-key")

    def setUp(self):
        st.cache_resource.clear()
        context = mock.patch.object(embedding_cache, "input_context",
                                    return_value=("snapshot", "model-path", {}))
        context.start()
        self.addCleanup(context.stop)

    def tearDown(self):
        st.cache_resource.clear()

    def test_unrecognized_files_and_messages_are_never_printed(self):
        code = compile("def f():\n    raise KeyError('SENTINEL-key')\nf()",
                       "SENTINEL-question", "exec")
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            try:
                try:
                    exec(code, {})
                except KeyError:
                    raise RuntimeError("SENTINEL-passage") from None
            except RuntimeError as error:
                app_module.log_unexpected(error)
        printed = output.getvalue()
        self.assertIn("Unexpected error: RuntimeError", printed)
        self.assertIn("Caused by: KeyError", printed)
        self.assertIn("tests/test_web_app.py:", printed)
        for secret in self.SECRETS:
            self.assertNotIn(secret, printed)

    def run_question(self, **failure):
        output = io.StringIO()
        with (
            mock.patch.object(answers, "load_key", return_value="SENTINEL-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "answer", **failure),
            contextlib.redirect_stderr(output),
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value("SENTINEL-question")
            ask_button(app).click().run()
        self.assertFalse(app.exception)
        return output.getvalue()

    def test_unexpected_errors_print_type_and_location_only(self):
        for kind in (RuntimeError, ValueError):
            with self.subTest(kind=kind):
                printed = self.run_question(side_effect=kind(" ".join(self.SECRETS)))
                self.assertIn(f"Unexpected error: {kind.__name__}", printed)
                self.assertRegex(printed, r"app\.py:\d+ in submit")
                for secret in self.SECRETS:
                    self.assertNotIn(secret, printed)

    def test_expected_errors_are_not_reported_as_unexpected(self):
        for error in (answers.ProviderError("down", status_code=503),
                      web_support.LimitReached("daily"),
                      answers.EvidenceError("display", "changed")):
            with self.subTest(error=type(error).__name__):
                self.assertNotIn("Unexpected error", self.run_question(side_effect=error))

    def test_startup_failure_is_reported(self):
        output = io.StringIO()
        with (
            mock.patch.object(answers, "LocalRetriever",
                              side_effect=OSError("SENTINEL-key")),
            contextlib.redirect_stderr(output),
        ):
            app = AppTest.from_file("app.py").run()
        self.assertTrue(app.error)
        self.assertIn("Unexpected error: OSError", output.getvalue())
        self.assertNotIn("SENTINEL", output.getvalue())


class StreamlitTests(unittest.TestCase):
    def setUp(self):
        st.cache_resource.clear()
        context = mock.patch.object(embedding_cache, "input_context",
                                    return_value=("snapshot", "model-path", {}))
        self.input_context = context.start()
        self.addCleanup(context.stop)

    def tearDown(self):
        st.cache_resource.clear()

    def test_ui_keeps_low_relevance_warning_and_full_cited_section(self):
        retriever = fake_retriever(relevant=False)
        with (
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=retriever),
            mock.patch.object(answers, "select_with_gemini",
                              return_value={"passage_ids": ["p1"]}) as selector,
            mock.patch.object(answers, "post_json") as network,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value("What does the manual say?")
            ask_button(app).click().run()
        self.assertFalse(app.exception)
        self.assertEqual(selector.call_count, 1)
        network.assert_not_called()
        self.assertEqual(app.text_input[0].value, "")
        self.assertTrue(any("This passage may not answer your question." in item.value
                            for item in app.warning))
        self.assertTrue(any("Don't enter personal" in item.value for item in app.caption))
        self.assertTrue(any("PDF page 1" in item.value for item in app.markdown))
        self.assertFalse(app.code)
        self.assertTrue(any("Written policy text" in item.value for item in app.markdown))
        self.assertFalse(any("passage IDs" in item.value or "passage_ids" in item.value
                             for item in app.markdown))
        self.assertFalse(any("chunk" in item.value or "0.45" in item.value
                             for item in list(app.caption) + list(app.warning)))
        self.assertTrue(any("Show more" in item.label for item in app.expander))
        elements = list(app.main)
        title_index = next(i for i, element in enumerate(elements)
                           if element.type == "subheader" and "NCD 20.1" in element.value)
        text_index = next(i for i, element in enumerate(elements)
                          if element.type == "markdown" and "Written policy text" in element.value)
        warning_index = next(i for i, element in enumerate(elements)
                             if element.type == "warning" and "may not be relevant" in element.value)
        expander_index = next(i for i, element in enumerate(elements)
                              if element.type == "expander" and "Show more" in element.label)
        self.assertLess(title_index, text_index)
        self.assertLess(text_index, warning_index)
        self.assertLess(warning_index, expander_index)

    def test_usage_terms_keep_every_notice_word_for_word(self):
        with mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()):
            app = AppTest.from_file("app.py").run()
        self.assertFalse(app.exception)
        terms = next(item for item in app.expander if item.label == "Usage terms and privacy")
        shown = [item.value for item in terms.caption]
        for notice in (
            "Not medical or coverage advice. Do not use this to determine an individual's coverage.",
            "CMS manual snapshot retrieved 2026-12-23. Sections shown are not marked retired; "
            "their current status is unverified.",
            "Local professional/developer prototype only, not consumer use or clinical practice. "
            "Do not make this available to minors or to users in the EEA, UK, or Switzerland "
            "using unpaid Gemini services.",
            "I am the local operator and confirm this is professional/developer use, "
            "the Google project is on the free tier with no billing account, and the applicable "
            "Google terms and regional and age restrictions are met.",
            "Don't enter names, health details or other personal information. Your question is "
            "sent to Google Gemini, which may use free-tier inputs to improve its services. "
            "Google says it uses free-tier inputs and responses to improve and develop its "
            "products, and human reviewers may read, annotate, and process them.",
            "[Google Gemini API terms](https://aistudio.google.com/docs/terms#data-use-unpaid). "
            "Browser, server, network and provider retention are outside this app's control.",
        ):
            self.assertIn(notice, shown)
        self.assertEqual(app.checkbox[0].label,
                         "I'm using this as a developer and accept the usage terms")
        self.assertIn(app_module.PRIVACY_NOTE, [item.value for item in app.caption])

    def test_relevance_warning_appears_only_below_threshold(self):
        check_relevance = answers.LocalRetriever.passages_relevant
        for score, expected_warning in ((0.449, True), (0.45, False), (0.451, False)):
            with self.subTest(score=score):
                st.cache_resource.clear()
                retriever = fake_retriever()
                retriever.model.embed.return_value = iter([
                    np.array([score, np.sqrt(1 - score ** 2)], dtype=np.float32)
                ])
                retriever.passages_relevant.side_effect = (
                    lambda question, passages: check_relevance(retriever, question, passages))
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=retriever),
                    mock.patch.object(answers, "select_with_gemini",
                                      return_value={"passage_ids": ["p1"]}),
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                self.assertFalse(app.exception)
                self.assertTrue(any("Written policy text" in item.value for item in app.markdown))
                warning = "This passage may not answer your question."
                self.assertEqual(any(warning in item.value for item in app.warning),
                                 expected_warning)
                self.assertFalse(any(warning in item.value for item in app.caption))

    def test_page_shows_introduced_list_and_flags_an_unfinished_one(self):
        introduced = "Outcomes tracked:\ni. \nStroke;\nii. TIAs.\n\nUnrelated closing text."
        unintroduced = "Outcomes tracked\n1. Stroke;\n2. TIAs.\n\nUnrelated closing text."
        for source, end, expected_notice in (
            (introduced, introduced.index("Stro") + 4, False),
            (unintroduced, unintroduced.index("2."), True),
        ):
            with self.subTest(expected_notice=expected_notice):
                st.cache_resource.clear()
                retriever = fake_retriever(text=source, chunk_end=end)
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=retriever),
                    mock.patch.object(answers, "select_with_gemini",
                                      return_value={"passage_ids": ["p1"]}) as selector,
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("Which outcomes?")
                    ask_button(app).click().run()
                self.assertFalse(app.exception)
                selector.assert_called_once()
                shown = [item.value for item in app.markdown]
                # The first match is the visible passage; "Show more" comes after it.
                visible = next(value for value in shown if "Outcomes tracked" in value)
                self.assertEqual("TIAs" in visible, not expected_notice)
                self.assertNotIn("Unrelated closing", visible)
                self.assertEqual(
                    app_module.PARTIAL_LIST_MESSAGE in [item.value for item in app.warning],
                    expected_notice)

    def test_verified_examples_fill_question_without_submitting(self):
        verified = {item["question_id"]: item["question"]
                    for item in chunk_comparison.load_questions()}
        with (
            mock.patch.object(answers, "load_key") as key,
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()) as retriever,
            mock.patch.object(answers, "select_with_gemini") as selector,
            mock.patch.object(answers, "post_json") as network,
        ):
            app = AppTest.from_file("app.py").run()
            self.assertEqual(app.title[0].value, "Medicare Coverage Policy Assistant")
            for index, question_id in enumerate((1, 10, 18)):
                app.button(key=f"example_{index}").click().run()
                self.assertEqual(app.text_input[0].value, verified[question_id])
                self.assertFalse(app.exception)
            key.assert_not_called()
            selector.assert_not_called()
            network.assert_not_called()
            self.assertEqual(retriever.call_count, 1)

    def test_follow_up_questions_submit_after_one_minute(self):
        examples = [question for _, question in app_module.EXAMPLES]
        typed = "What does the manual say about a screening?"
        sequences = (
            (("example", 0), ("example", 1)),
            (("typed", typed), ("example", 0)),
            (("example", 0), ("typed", typed)),
        )
        for sequence in sequences:
            with self.subTest(sequence=sequence):
                st.cache_resource.clear()
                clock = Clock()
                limiter = web_support.RequestLimiter(clock)
                with (
                    mock.patch.object(web_support, "RequestLimiter", return_value=limiter),
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "select_with_gemini",
                                      return_value={"passage_ids": ["p1"]}) as selector,
                    mock.patch.object(answers, "post_json") as network,
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check().run()
                    expected = []
                    for index, (kind, value) in enumerate(sequence):
                        if kind == "example":
                            app.button(key=f"example_{value}").click().run()
                            question = examples[value]
                            self.assertEqual(app.text_input[0].value, question)
                        else:
                            question = value
                            app.text_input[0].set_value(question)
                        expected.append(question)
                        if index:
                            clock.value = 61
                        ask_button(app).click().run()
                        self.assertFalse(app.exception)
                        self.assertEqual(selector.call_count, index + 1)
                        self.assertEqual(selector.call_args.args[0], question)
                        self.assertTrue(any("Written policy text" in item.value
                                            for item in app.markdown))
                    self.assertEqual([call.args[0] for call in selector.call_args_list], expected)
                    network.assert_not_called()

    def test_rate_limit_preserves_example_and_retry_submits_it(self):
        clock = Clock()
        limiter = web_support.RequestLimiter(clock)
        examples = [question for _, question in app_module.EXAMPLES]
        with (
            mock.patch.object(web_support, "RequestLimiter", return_value=limiter),
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini",
                              return_value={"passage_ids": ["p1"]}) as selector,
            mock.patch.object(answers, "post_json") as network,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check().run()
            app.button(key="example_0").click().run()
            ask_button(app).click().run()
            self.assertEqual(selector.call_count, 1)
            app.button(key="example_1").click().run()
            self.assertEqual(app.text_input[0].value, examples[1])
            ask_button(app).click().run()
            self.assertEqual(selector.call_count, 1)
            self.assertIn("Please wait 60 seconds before asking another question.",
                          [item.value for item in app.warning])
            self.assertEqual(app.text_input[0].value, examples[1])
            clock.value = 61
            ask_button(app).click().run()
            self.assertEqual(selector.call_count, 2)
            self.assertEqual(selector.call_args.args[0], examples[1])
            self.assertEqual(app.text_input[0].value, "")
            network.assert_not_called()

    def test_second_question_shows_wait_even_after_a_code_reload(self):
        for reload in (False, True):
            with self.subTest(reload=reload):
                st.cache_resource.clear()
                clock = Clock()
                limiter = web_support.RequestLimiter(clock)
                output = io.StringIO()
                with (
                    mock.patch.object(web_support, "RequestLimiter", return_value=limiter),
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "select_with_gemini",
                                      return_value={"passage_ids": ["p1"]}) as model,
                    contextlib.redirect_stderr(output),
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check().run()
                    app.text_input[0].set_value("What does the manual say first?")
                    ask_button(app).click().run()
                    # Streamlit drops local modules when a file changes, but keeps the
                    # cached limiter, which still raises the old module's exception.
                    if reload:
                        del sys.modules["web_support"]
                    try:
                        clock.value = 15
                        app.text_input[0].set_value("What does the manual say second?")
                        ask_button(app).click().run()
                    finally:
                        sys.modules["web_support"] = web_support
                    self.assertFalse(app.exception)
                    self.assertEqual([item.value for item in app.warning],
                                     ["Please wait 45 seconds before asking another question."])
                    self.assertFalse(app.error)
                    self.assertEqual(app.text_input[0].value, "What does the manual say second?")
                    self.assertEqual(model.call_count, 1)
                    self.assertEqual(output.getvalue(), "")
                    clock.value = 61
                    ask_button(app).click().run()
                    self.assertEqual(model.call_count, 2)
                    self.assertEqual(app.text_input[0].value, "")

    @contextlib.contextmanager
    def record_bar(self, events):
        """Log when the loading bar is shown and when its slot is cleared."""
        show, clear = DeltaGenerator.html, DeltaGenerator.empty
        slots = []

        def html_spy(slot, body, *args, **kwargs):
            if 'class="thinking' in str(body):
                slots.append(slot)
                events.append("startup bar" if "thinking-startup" in body else "bar")
            return show(slot, body, *args, **kwargs)

        def empty_spy(slot, *args, **kwargs):
            if slot in slots:
                slots.remove(slot)
                events.append("cleared")
            return clear(slot, *args, **kwargs)

        with (
            mock.patch.object(DeltaGenerator, "html", html_spy),
            mock.patch.object(DeltaGenerator, "empty", empty_spy),
        ):
            yield

    def test_bar_covers_answering_and_is_skipped_for_limit_messages(self):
        outcomes = (
            {"passage_ids": ["p1"]},
            {"passage_ids": []},
            answers.ProviderError("down", status_code=503),
            RuntimeError("boom"),
        )
        for outcome in outcomes:
            with self.subTest(outcome=outcome):
                st.cache_resource.clear()
                events = []
                clock = Clock()
                limiter = web_support.RequestLimiter(clock)

                def select(*_):
                    events.append("selector")
                    if isinstance(outcome, Exception):
                        raise outcome
                    return outcome

                with (
                    self.record_bar(events),
                    mock.patch.object(web_support, "RequestLimiter", return_value=limiter),
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "select_with_gemini", side_effect=select),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    app = AppTest.from_file("app.py").run()
                    self.assertEqual(events, ["startup bar", "cleared"])
                    app.checkbox[0].check().run()
                    events.clear()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                    self.assertEqual(events, ["bar", "selector", "cleared"])
                    events.clear()
                    app.text_input[0].set_value("What does the manual say next?")
                    ask_button(app).click().run()
                    self.assertEqual(events, [])
                    self.assertIn("Please wait 60 seconds before asking another question.",
                                  [item.value for item in app.warning])
                    clock.value = 61
                    ask_button(app).click().run()
                    self.assertEqual(events, ["bar", "selector", "cleared"])
                self.assertFalse(app.exception)

    def test_setup_reuses_resources_and_rebuilds_after_inputs_change(self):
        events = []
        with (
            self.record_bar(events),
            mock.patch.object(answers, "LocalRetriever", side_effect=lambda **_: fake_retriever()) as factory,
        ):
            app = AppTest.from_file("app.py").run()
            app.button(key="example_0").click().run()
            self.assertEqual(factory.call_count, 1)
            self.assertEqual(events, ["startup bar", "cleared"])
            events.clear()
            self.input_context.return_value = ("changed-snapshot", "model-path", {})
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(factory.call_count, 2)
            self.assertEqual(events, ["startup bar", "cleared"])

    def test_config_loads_and_keeps_error_details_hidden(self):
        # Streamlit ignores the whole file, safety settings included, if it cannot be parsed.
        config = toml.load(app_module.APP_DIR / ".streamlit" / "config.toml")
        self.assertEqual(config["client"]["showErrorDetails"], "none")
        self.assertEqual(config["server"]["address"], "127.0.0.1")
        self.assertEqual(config["server"]["fileWatcherType"], "none")

    def test_setup_fails_closed_when_inputs_change_during_loading(self):
        self.input_context.side_effect = [
            ("before", "model-path", {}), ("after", "model-path", {}),
        ]
        with mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()):
            app = AppTest.from_file("app.py").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.error)
        self.assertFalse(app.text_input)
        self.assertNotIn("before", app.error[0].value)

    def test_empty_selection_abstains_and_provider_error_does_not_retry_or_leak(self):
        fake_question = "Distinctive private test question 231"
        fake_key = "distinctive-fake-key-231"
        with (
            mock.patch.object(answers, "load_key", return_value=fake_key),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini",
                              return_value={"passage_ids": []}) as selector,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value(fake_question)
            ask_button(app).click().run()
        self.assertEqual(selector.call_count, 1)
        self.assertTrue(any(item.value == app_module.NO_ANSWER for item in app.info))
        st.cache_resource.clear()
        out = io.StringIO()
        err = io.StringIO()
        with (
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err),
            mock.patch.object(answers, "load_key", return_value=fake_key),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini",
                              side_effect=answers.ProviderError(
                                  fake_question + fake_key, status_code=429)) as selector,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value(fake_question)
            ask_button(app).click().run()
        self.assertEqual(selector.call_count, 1)
        self.assertTrue(any("Google's free limit has been reached" in item.value
                            for item in app.error))
        visible = " ".join(item.value for item in app.error)
        for sensitive in (fake_question, fake_key):
            self.assertNotIn(sensitive, out.getvalue() + err.getvalue() + visible)
        self.assertEqual(app.text_input[0].value, "")

    def test_unavailable_or_invalid_provider_response_is_an_error_not_abstention(self):
        for response in (
                answers.ProviderError("unavailable", status_code=503),
                {"passage_ids": ["unknown"]},
                None):
            with self.subTest(response=response):
                st.cache_resource.clear()
                selector = mock.Mock()
                if isinstance(response, Exception):
                    selector.side_effect = response
                else:
                    selector.return_value = response
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "select_with_gemini", selector),
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                self.assertEqual(selector.call_count, 1)
                self.assertTrue(any("Google could not complete" in item.value
                                    for item in app.error))
                self.assertFalse(any("I don't know" in item.value for item in app.info))

    def test_graphic_and_external_omissions_are_visible_outside_expander(self):
        result = {
            "relevance_warning": True,
            "retired_notice": {
                "part": 1, "section_id": "10.1", "pdf_page": 2,
                "source_url": "https://example.test/part1.pdf",
                "replacements": [{"section_id": "10.2"}],
            },
            "sections": [{
                "part": 4, "section_id": "280.3", "source_url": "https://example.test/part4.pdf",
                "cited_statutory_authority": True,
                "omissions": ["Outside material is not included."],
                "historical_references": [{
                    "section_id": "12.1", "source_url": "https://example.test/part2.pdf",
                    "pdf_page": 3, "status": "retired",
                    "replacements": [{"section_id": "10.2"}],
                }],
                "pages": [
                    {"pdf_page": 104, "omissions": ["Graphic is not extracted."]},
                    {"pdf_page": 106, "flowchart_only": True},
                ],
            }],
        }
        retriever = mock.Mock()
        retriever.sections = [(1, {"id": "10.2", "start": {"pdf_page": 4}},
                               [], {"source_url": "https://example.test/replacement.pdf"})]
        with mock.patch.object(app_module.st, "warning") as warning:
            app_module.show_warnings(result, retriever)
        warning.assert_called_once()
        text = "\n".join(call.args[0] for call in warning.call_args_list)
        self.assertIn("may not be relevant", text)
        self.assertIn("marked retired or removed", text)
        self.assertIn("https://example.test/part1.pdf#page=2", text)
        self.assertIn("https://example.test/part2.pdf#page=3", text)
        self.assertIn("https://example.test/replacement.pdf#page=4", text)
        self.assertIn("Outside material is not included", text)
        self.assertIn("Graphic is not extracted", text)
        self.assertIn("#page=104", text)
        self.assertIn("#page=106", text)
        self.assertIn("not individual decisions", text)

    def test_individual_question_never_calls_selector(self):
        with (
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini") as selector,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value("Will Medicare\ncover my wheelchair?")
            ask_button(app).click().run()
        selector.assert_not_called()
        self.assertEqual([item.value for item in app.text],
                         ["You asked: Will Medicare cover my wheelchair?"])
        self.assertTrue(any("cannot decide whether a person is covered or eligible" in item.value
                            for item in app.info))

    def test_refusal_and_errors_never_show_internal_reasons(self):
        cases = (
            ("No sufficiently relevant snapshot passage was found.", app_module.NO_ANSWER),
            ("The model returned an empty passage_ids array.", app_module.NO_ANSWER),
            ("Private detail: passage_ids and diagnostic exception", "I couldn't provide an answer."),
        )
        for reason, expected in cases:
            with self.subTest(reason=reason):
                st.cache_resource.clear()
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "answer", return_value={
                        "status": "abstained", "reason": reason, "retired_notice": None,
                    }),
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                visible = " ".join(item.value for item in list(app.info) + list(app.error))
                self.assertIn(expected, visible)
                self.assertNotIn("passage_ids", visible)
                self.assertNotIn("diagnostic exception", visible)
                self.assertFalse(app.exception)

    def test_unexpected_error_and_free_limit_hide_internal_details(self):
        for error in (RuntimeError("private passage_ids"), answers.ProviderError(
                "private passage_ids", status_code=403)):
            with self.subTest(error=type(error).__name__):
                st.cache_resource.clear()
                with (mock.patch.object(answers, "load_key", side_effect=error),
                      mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever())):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                self.assertFalse(app.exception)
                self.assertTrue(app.error)
                self.assertNotIn("passage_ids", " ".join(item.value for item in app.error))
        for reason, expected in (
            ("minute", "Please wait 15 seconds before asking another question."),
            ("daily", app_module.DAILY_LIMIT_MESSAGE),
            ("in_progress", app_module.PROCESSING_MESSAGE),
        ):
            with self.subTest(reason=reason):
                st.cache_resource.clear()
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "answer", side_effect=web_support.LimitReached(
                        reason, wait_seconds=15)),
                ):
                    app = AppTest.from_file("app.py").run()
                    app.checkbox[0].check()
                    app.text_input[0].set_value("What does the manual say?")
                    ask_button(app).click().run()
                self.assertIn(expected, [item.value for item in app.warning])
                self.assertEqual(app.text_input[0].value, "What does the manual say?")

    def test_asked_line_is_above_every_outcome(self):
        question = "What does the manual say?"
        outcomes = (
            {"return_value": {"passage_ids": ["p1"]}},
            {"return_value": {"passage_ids": []}},
            {"side_effect": answers.ProviderError("down", status_code=503)},
            {"side_effect": RuntimeError("boom")},
        )
        for outcome in outcomes:
            with self.subTest(outcome=outcome):
                st.cache_resource.clear()
                with (
                    mock.patch.object(answers, "load_key", return_value="fake-key"),
                    mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
                    mock.patch.object(answers, "select_with_gemini", **outcome),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    app = AppTest.from_file("app.py").run()
                    self.assertFalse(app.text)
                    app.checkbox[0].check()
                    app.text_input[0].set_value(question)
                    ask_button(app).click().run()
                self.assertEqual([item.value for item in app.text], [f"You asked: {question}"])
                elements = [element for element in app.main if element.type != "empty"]
                asked = next(i for i, element in enumerate(elements) if element.type == "text")
                self.assertIn(elements[asked + 1].type, ("subheader", "info", "error"))

    def test_asked_line_stays_until_next_submission_and_is_not_kept(self):
        first = "**bold** <b>x</b> :red[y] `code`\nSENTINEL second line"
        second = "What does the manual say next?"
        clock = Clock()
        limiter = web_support.RequestLimiter(clock)
        output = io.StringIO()
        with (
            mock.patch.object(web_support, "RequestLimiter", return_value=limiter),
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini",
                              return_value={"passage_ids": ["p1"]}) as selector,
            contextlib.redirect_stdout(output), contextlib.redirect_stderr(output),
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value(first)
            ask_button(app).click().run()
            asked = [item.value for item in app.text]
            self.assertEqual(len(asked), 1)
            self.assertIn("**bold** <b>x</b> :red[y] `code`", asked[0])
            self.assertFalse(any("SENTINEL" in item.value for item in app.markdown))
            app.text_input[0].set_value("typed but not submitted").run()
            self.assertEqual([item.value for item in app.text], asked)
            app.button(key="example_0").click().run()
            self.assertEqual([item.value for item in app.text], asked)
            app.text_input[0].set_value("   ")
            ask_button(app).click().run()
            self.assertEqual([item.value for item in app.text], asked)
            app.text_input[0].set_value(second)
            ask_button(app).click().run()
            self.assertEqual(selector.call_count, 1)
            self.assertEqual([item.value for item in app.text], [f"You asked: {second}"])
            self.assertEqual(app.text_input[0].value, second)
            self.assertIn("Please wait 60 seconds before asking another question.",
                          [item.value for item in app.warning])
            clock.value = 61
            app.text_input[0].set_value("A third question?")
            ask_button(app).click().run()
            self.assertEqual([item.value for item in app.text], ["You asked: A third question?"])
            refreshed = AppTest.from_file("app.py").run()
        self.assertFalse(refreshed.text)
        self.assertNotIn("SENTINEL", output.getvalue())

    def test_asked_line_is_shown_when_search_setup_fails_after_submission(self):
        with mock.patch.object(answers, "LocalRetriever",
                               side_effect=[fake_retriever(), OSError("changed")]):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value("What does the manual say?")
            self.input_context.return_value = ("new snapshot", "model-path", {})
            with contextlib.redirect_stderr(io.StringIO()):
                ask_button(app).click().run()
        self.assertEqual([item.value for item in app.text],
                         ["You asked: What does the manual say?"])
        self.assertTrue(app.error)

    def test_ui_rate_limit_blocks_a_second_provider_attempt(self):
        with (
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=fake_retriever()),
            mock.patch.object(answers, "select_with_gemini",
                              return_value={"passage_ids": []}) as selector,
        ):
            app = AppTest.from_file("app.py").run()
            app.checkbox[0].check()
            app.text_input[0].set_value("What does the manual say?")
            ask_button(app).click().run()
            app.text_input[0].set_value("What does the manual say next?")
            ask_button(app).click().run()
        self.assertEqual(selector.call_count, 1)
        self.assertTrue(any(item.value.startswith("Please wait ") for item in app.warning))


class ReferenceTests(unittest.TestCase):
    """The 30 test questions, checked against the committed manual snapshot."""

    @classmethod
    def setUpClass(cls):
        sections, _ = answers.verified_sections()
        reviewed = json.loads((audit.ROOT / "data" / "reviewed_sections.json").read_text(
            encoding="utf-8"))["sections"]
        cls.source = SimpleNamespace(
            sections=sections,
            section_map={(part, section["id"]): (section, pages, doc)
                         for part, section, pages, doc in sections},
            catalog=section_catalog.SectionCatalog(
                sections, section_catalog.snapshot_graphics(sections), reviewed))
        cls.questions = web_support.reference_questions()

    def test_twenty_passages_are_complete_verbatim_source_text(self):
        answerable = {n: e for n, e in self.questions.items() if e["spans"]}
        self.assertEqual((len(self.questions), len(answerable)), (30, 20))
        for number, entry in answerable.items():
            with self.subTest(number=number):
                passages, sections = web_support.reference_passage(entry, self.source)
                # Cross-referenced sections are resolved too, as for live answers.
                self.assertLessEqual({(p["part"], p["section_id"]) for p in passages},
                                     {(s["part"], s["section_id"]) for s in sections})
                for passage in passages:
                    _, pages, doc = self.source.section_map[
                        (passage["part"], passage["section_id"])]
                    originals = {page["pdf_page"]: page["text"] for page in pages}
                    for page in passage["pages"]:
                        self.assertIn(page["text"].strip(), originals[page["pdf_page"]])
                        self.assertEqual(page["url"],
                                         f"{doc['source_url']}#page={page['pdf_page']}")
                    self.assertRegex(passage["pages"][-1]["text"].strip(), r"[.)]$")
                body = " ".join(" ".join(page["text"] for p in passages
                                         for page in p["pages"]).split())
                for quote in entry["quotes"]:
                    self.assertTrue(web_support.find_words(body, quote), quote)

    def test_a_passage_that_left_the_source_is_not_shown(self):
        entry = self.questions[1]
        for change in ({"spans": [{**entry["spans"][0], "from": "Not in the manual"}]},
                       {"quotes": ["A sentence the manual does not contain."]}):
            with self.assertRaises(answers.EvidenceError):
                web_support.reference_passage({**entry, **change}, self.source)

    def test_page_shows_all_thirty_without_model_or_limit_use(self):
        st.cache_resource.clear()
        self.addCleanup(st.cache_resource.clear)
        retriever = fake_retriever()
        retriever.sections = self.source.sections
        retriever.section_map.update(self.source.section_map)
        retriever.catalog.resolve = lambda keys: (
            self.source.catalog.resolve(keys) if (1, "20.1") not in keys
            else FakeRetriever.resolve(retriever, keys))
        with (
            mock.patch.object(embedding_cache, "input_context",
                              return_value=("snapshot", "model-path", {})),
            mock.patch.object(answers, "load_key", return_value="fake-key"),
            mock.patch.object(answers, "LocalRetriever", return_value=retriever),
            mock.patch.object(answers, "select_with_gemini") as selector,
            mock.patch.object(web_support.RequestLimiter, "acquire") as acquire,
        ):
            app = AppTest.from_file("app.py", default_timeout=60).run()
            self.assertNotIn(app_module.REFERENCE_LABEL, [item.value for item in app.caption])
            self.assertIn("See the 30 test questions", [item.label for item in app.expander])
            for number, entry in self.questions.items():
                with self.subTest(number=number):
                    app.selectbox(key="reference_question").set_value(number).run()
                    self.assertFalse(app.exception)
                    self.assertFalse(app.error)
                    shown = [item.value for item in app.markdown]
                    captions = [item.value for item in app.caption]
                    if not entry["spans"]:
                        self.assertIn(app_module.REFERENCE_REFUSAL,
                                      [item.value for item in app.info])
                        self.assertNotIn(app_module.REFERENCE_LABEL, captions)
                        self.assertFalse(any("PDF page" in value for value in shown))
                        continue
                    self.assertIn(app_module.REFERENCE_LABEL, captions)
                    passages, sections = web_support.reference_passage(entry, self.source)
                    for passage in passages:
                        self.assertTrue(any(value.startswith("**NCD ") and
                                            app_module.plain_markdown(passage["section_id"])
                                            in value for value in shown))
                        for page in passage["pages"]:
                            self.assertIn(f"Part {passage['part']}, [PDF page "
                                          f"{page['pdf_page']}]({page['url']})", shown)
                            self.assertIn(app_module.plain_markdown(
                                app_module.format_passage(page["text"])), shown)
                    with mock.patch.object(app_module.st, "warning") as warning:
                        app_module.show_warnings({"sections": sections}, retriever)
                    self.assertEqual([item.value for item in app.warning],
                                     [call.args[0] for call in warning.call_args_list])
        selector.assert_not_called()
        acquire.assert_not_called()


if __name__ == "__main__":
    unittest.main()
