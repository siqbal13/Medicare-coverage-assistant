"""Local Streamlit interface for the CMS snapshot evidence selector."""

import html
import re
import threading

import streamlit as st

import answers
import web_support

EXAMPLES = (
    ("Heart valve registry",
     "Which two stroke-related events must the registry track after an aortic heart valve replacement through a catheter?"),
    ("Swallowing therapy",
     "Who does the manual describe as an appropriate candidate for swallowing therapy?"),
    ("HIV prevention counseling",
     "What topics must HIV prevention counseling cover for someone being assessed for or using PrEP?"),
)
BULLET = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])(?:\s+|$)")
MARKER_ONLY = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])$")
TEXT_FENCE = re.compile(r"(?ms)^```(?:text|json)\n(.*?)\n```(?=\n|$)")
NO_ANSWER = ("I don't know. I couldn't find an answer to this in the Medicare "
             "coverage manual sections I searched.")
RENDERED_EXPLANATION = (
    "The model selected passage IDs; the following is verbatim extracted section text and its "
    "detected references, not a model-written answer. Extraction and reference detection may "
    "miss conditions; the excerpts must not be treated as a complete list. Relevance and current "
    "applicability are not established. Consult the linked PDFs."
)
PLAIN_EXPLANATION = (
    "The following text comes from the Medicare coverage manual, along with related references. "
    "Some conditions or references may be missing, so this may not be a complete list. "
    "The information may not be current. Consult the linked PDFs."
)


def format_passage(text):
    """Reflow PDF line breaks while preserving every non-whitespace character."""
    paragraphs = []
    current = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if current and not MARKER_ONLY.fullmatch(" ".join(current)):
                paragraphs.append(" ".join(current))
                current = []
            continue
        if BULLET.match(line) and current:
            paragraphs.append(" ".join(current))
            current = []
        current.append(line)
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs)


def plain_markdown(text):
    """Escape source text so it remains text rather than HTML or Markdown."""
    escaped = html.escape(text, quote=False)
    return re.sub(r"([\\`*_{}\[\]()#+.!>~|$=-])", r"\\\1", escaped)


def show_full_result(rendered):
    position = 0
    for match in TEXT_FENCE.finditer(rendered):
        prose = rendered[position:match.start()]
        if prose.strip():
            st.markdown(prose)
        st.markdown(plain_markdown(format_passage(match.group(1))))
        position = match.end()
    if rendered[position:].strip():
        st.markdown(rendered[position:])


@st.cache_resource
def shared_services():
    return {"limiter": web_support.RequestLimiter(), "retriever": None,
            "retriever_lock": threading.Lock()}


def show_warnings(result, retriever):
    warnings = []
    notice = result.get("retired_notice")
    if notice:
        message = (f"Historical: NCD {notice['section_id']} is marked retired or removed. "
                   f"[Part {notice['part']}, PDF page {notice['pdf_page']}]"
                   f"({notice['source_url']}#page={notice['pdf_page']}).")
        for replacement in notice["replacements"]:
            targets = [(section, doc) for _, section, _, doc in retriever.sections
                       if section["id"] == replacement["section_id"]]
            if len(targets) == 1:
                section, doc = targets[0]
                message += (f" Named replacement: [NCD {replacement['section_id']}]"
                            f"({doc['source_url']}#page={section['start']['pdf_page']}).")
            else:
                message += f" Named replacement: NCD {replacement['section_id']} (location unclear)."
        warnings.append(message)
    if result.get("relevance_warning"):
        warnings.append("This passage may not answer your question. "
                        "The selected text may not be relevant.")
    for section in result.get("sections", []):
        source = section["source_url"]
        first_page = section["pages"][0]["pdf_page"]
        if section.get("cited_statutory_authority"):
            warnings.append(f"NCD {section['section_id']} cites statutory authority outside this snapshot "
                            f"that was not verified. [Source PDF]({source}#page={first_page}).")
        for omission in section.get("omissions", []):
            warnings.append(f"NCD {section['section_id']}: {omission} "
                            f"[Source PDF]({source}#page={first_page}).")
        for historical in section.get("historical_references", []):
            link = (f"[NCD {historical['section_id']}]"
                    f"({historical['source_url']}#page={historical['pdf_page']})")
            state = ("marked retired or removed" if historical["status"] == "retired"
                     else "not marked retired; current status unverified")
            message = f"Historical reference: {link} is {state}."
            for replacement in historical.get("replacements", []):
                targets = [(item, doc) for _, item, _, doc in retriever.sections
                           if item["id"] == replacement["section_id"]]
                if len(targets) == 1:
                    item, doc = targets[0]
                    message += (f" Named replacement: [NCD {replacement['section_id']}]"
                                f"({doc['source_url']}#page={item['start']['pdf_page']}).")
                else:
                    message += f" Named replacement: NCD {replacement['section_id']} (location unclear)."
            warnings.append(message)
        for page in section["pages"]:
            url = f"{source}#page={page['pdf_page']}"
            if page.get("flowchart_only"):
                warnings.append(f"[PDF page {page['pdf_page']}]({url}) contains an image-only "
                                "flowchart, not extracted or used as written text.")
            for omission in page.get("omissions", []):
                warnings.append(f"PDF page {page['pdf_page']}: {omission} [View source]({url}).")
        if section["part"] == 4 and section["section_id"] == "280.3":
            warnings.append("[NCD 280.3 flowchart, Part 4 PDF page 106]"
                            "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/"
                            "ncd103c1_part4.pdf#page=106) is for reference only, not individual decisions.")
    if warnings:
        st.warning("\n\n".join(f"- {warning}" for warning in warnings))


def submit(question, services, session_attempts):
    try:
        key = answers.load_key(env={})
    except answers.ProviderError:
        st.error("The app isn't ready to answer questions. Please contact the person running it. "
                 "No request was made.")
        return
    lock = services["retriever_lock"]
    if not lock.acquire(blocking=False):
        st.warning("Another question is being processed. Please try again later.")
        return
    try:
        if services["retriever"] is None:
            services["retriever"] = answers.LocalRetriever(chunk_strategy="section_aware")
        retriever = services["retriever"]

        def selector(text, passages):
            services["limiter"].acquire(session_attempts)
            try:
                selection = answers.select_with_gemini(text, passages, key)
                if selection is None:
                    raise answers.ProviderError("Invalid selector response.")
                return selection
            finally:
                services["limiter"].release()

        try:
            result = answers.answer(question, retriever, selector, warn_on_irrelevant=True)
            if result["status"] != "evidence":
                show_warnings(result, retriever)
                reason = result.get("reason")
                if reason == "Individual coverage or eligibility decisions are outside scope.":
                    st.info("This tool cannot decide whether a person is covered or eligible.")
                elif reason in ("No sufficiently relevant snapshot passage was found.",
                                "The model returned an empty passage_ids array."):
                    st.info(NO_ANSWER)
                else:
                    st.error("I couldn't provide an answer. Please consult the Medicare manual "
                             "or ask a different question.")
                return
            try:
                passage = web_support.ranked_passage(question, result, retriever)
            except (answers.EvidenceError, ValueError):
                show_warnings(result, retriever)
                raise
            st.subheader(f"NCD {passage['section_id']} — {passage['title']}")
            for page in passage["pages"]:
                st.markdown(f"Part {passage['part']}, [PDF page {page['pdf_page']}]({page['url']})")
                st.markdown(plain_markdown(format_passage(page["text"])))
            show_warnings(result, retriever)
            rendered = answers.render("", result, retriever).partition("\n\n")[2]
            if RENDERED_EXPLANATION not in rendered:
                raise answers.EvidenceError("display", "Unrecognized result format.")
            rendered = rendered.replace(RENDERED_EXPLANATION, PLAIN_EXPLANATION, 1)
            with st.expander("Show more — full selected sections and references"):
                show_full_result(rendered)
        finally:
            if hasattr(retriever, "last_candidate_scores"):
                del retriever.last_candidate_scores
    except web_support.LimitReached as error:
        detail = f" Try again in at least {error.wait_seconds} seconds." if error.wait_seconds else ""
        st.warning(f"The free-use limit has been reached or another question is being processed."
                   f"{detail} No automatic retry was made.")
    except answers.ProviderError as error:
        if error.status_code == 429:
            st.error("Google's free limit has been reached. Please try again later. "
                     "No automatic retry was made.")
        elif error.status_code in (401, 403):
            st.error("Google couldn't process the request. Please contact the person running this app.")
        else:
            st.error("Google could not complete the request. Please try again later. "
                     "No automatic retry was made.")
    except (answers.EvidenceError, ValueError):
        st.error("The Medicare manual information could not be checked. No answer is available.")
    except Exception:
        st.error("The local app could not complete the request. No answer is available.")
    finally:
        lock.release()


def capture_question():
    st.session_state["submitted_question"] = st.session_state.get("question_entry", "")
    st.session_state["question_entry"] = ""


def choose_example(question):
    st.session_state["question_entry"] = question


def main():
    st.set_page_config(page_title="Medicare Coverage Policy Assistant", layout="wide")
    st.title("Medicare Coverage Policy Assistant")
    st.warning("Not medical or coverage advice. Do not use this to determine an individual's coverage.")
    st.caption("CMS manual snapshot retrieved 2026-12-23. Sections shown are not marked retired; "
               "their current status is unverified.")
    st.caption("Local professional/developer prototype only, not consumer use or clinical practice. "
               "Do not make this available to minors or to users in the EEA, UK, or Switzerland "
               "using unpaid Gemini services.")
    confirmed = st.checkbox(
        "I am the local operator and confirm this is professional/developer use, "
        "the Google project is on the free tier with no billing account, and the applicable "
        "Google terms and regional and age restrictions are met."
    )
    st.info("Don't enter names, health details or other personal information. Your question is sent "
            "to Google Gemini, which may use free-tier inputs to improve its services. "
            "Google says it uses free-tier inputs and responses to improve and develop its products, "
            "and human reviewers may read, annotate, and process them.")
    st.caption("[Google Gemini API terms](https://aistudio.google.com/docs/terms#data-use-unpaid). "
               "Browser, server, network and provider retention are outside this app's control.")
    st.caption("Try a verified example question (selecting one does not submit it):")
    for index, (column, (label, example)) in enumerate(zip(st.columns(len(EXAMPLES)), EXAMPLES)):
        with column:
            st.button(label, key=f"example_{index}", on_click=choose_example, args=(example,))
    with st.form("question_form", clear_on_submit=True):
        st.text_input("Question", max_chars=500, key="question_entry")
        submitted = st.form_submit_button("Ask", on_click=capture_question)
    if submitted:
        question = st.session_state.pop("submitted_question", "")
        if not confirmed:
            st.warning("Confirm the free-tier and permitted-use conditions before asking.")
        elif not question.strip():
            st.warning("Enter a question.")
        else:
            if "rate_attempts" not in st.session_state:
                st.session_state["rate_attempts"] = []
            submit(question.strip(), shared_services(), st.session_state["rate_attempts"])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        st.error("The app could not complete the request. No answer is available.")
