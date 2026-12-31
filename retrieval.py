#!/usr/bin/env python3
"""Compare two section-bounded local semantic retrieval strategies."""

import hashlib
import json
import re
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding
from huggingface_hub import snapshot_download
from tokenizers import Tokenizer

from audit import ROOT, SNAPSHOTS, section_page_texts

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REPOSITORY = "qdrant/all-MiniLM-L6-v2-onnx"
MODEL_REVISION = "d13954661f83248295ba75c1ed411eef3b7b936e"
MODEL_FILES = ["config.json", "model.onnx", "special_tokens_map.json",
               "tokenizer.json", "tokenizer_config.json"]
CACHE = ROOT / ".cache" / "fastembed"
MAX_TOKENS = 160
OVERLAP = 32
TOP_K = 5
QUESTIONS = [
    "What does the manual say about mobility assistive equipment and wheelchair use in the home?",
    "What does the manual say about foot exams for diabetic sensory neuropathy and loss of protective sensation?",
    "What does the manual say about acupuncture for chronic low back pain?",
    "What does the manual say about transcutaneous electrical nerve stimulation for chronic low back pain?",
    "What does the manual say about FDG PET for lung cancer?",
]


def section_text(section, pages):
    text = ""
    ranges = []
    for page, page_text in section_page_texts(section, pages):
        if not page_text.strip():
            continue
        if text:
            text += "\n"
        start = len(text)
        text += page_text
        ranges.append((start, len(text), page))
    return text, ranges


def token_offsets(tokenizer, text):
    return tokenizer.encode(text, add_special_tokens=False).offsets


def fixed_windows(text, tokenizer, maximum=MAX_TOKENS, overlap=OVERLAP):
    if maximum <= 0 or overlap < 0 or overlap >= maximum:
        raise ValueError("fixed windows require 0 <= overlap < maximum")
    encoding = tokenizer.encode(text, add_special_tokens=False)
    offsets = encoding.offsets
    word_ids = encoding.word_ids
    if not offsets:
        return []
    windows = []
    start = 0
    while start < len(offsets):
        end = min(start + maximum, len(offsets))
        while end < len(offsets) and end > start and word_ids[end] == word_ids[end - 1]:
            end -= 1
        if end == start:
            raise ValueError("A single word exceeds the chunk token limit")
        while end > start and len(token_offsets(
                tokenizer, text[offsets[start][0]:offsets[end - 1][1]])) > maximum:
            end -= 1
            while end > start and word_ids[end] == word_ids[end - 1]:
                end -= 1
        if end == start:
            raise ValueError("A token window could not be represented within the limit")
        windows.append((offsets[start][0], offsets[end - 1][1]))
        if end == len(offsets):
            break
        next_start = max(start + 1, end - overlap)
        while next_start > start and word_ids[next_start] == word_ids[next_start - 1]:
            next_start -= 1
        start = next_start if next_start > start else end
    return windows


def section_aware_windows(text, tokenizer, maximum=MAX_TOKENS):
    if maximum <= 0:
        raise ValueError("maximum must be positive")
    paragraphs = [(m.start(), m.end()) for m in re.finditer(
        r"\S(?:.*?\S)?(?=[^\S\n]*\n[^\S\n]*\n|\s*\Z)", text, re.DOTALL)]
    windows = []
    pending = None
    for start, end in paragraphs:
        offsets = token_offsets(tokenizer, text[start:end])
        if len(offsets) > maximum:
            if pending:
                windows.append(pending)
                pending = None
            windows.extend((start + first, start + last)
                           for first, last in fixed_windows(text[start:end], tokenizer, maximum, 0))
        elif pending and len(token_offsets(tokenizer, text[pending[0]:end])) <= maximum:
            pending = (pending[0], end)
        else:
            if pending:
                windows.append(pending)
            pending = (start, end)
    if pending:
        windows.append(pending)
    if text.strip() and not windows:
        raise ValueError("Nonempty section produced no paragraph chunks")
    return windows


def make_chunks(part, section, pages, tokenizer, strategy):
    text, page_ranges = section_text(section, pages)
    heading = f"{section['id']} - {section['title']}"
    budget = MAX_TOKENS - len(token_offsets(tokenizer, heading)) - 2
    if budget <= OVERLAP:
        raise ValueError(f"Section heading too long in part {part}, section {section['id']}")
    if strategy == "fixed_overlap":
        windows = fixed_windows(text, tokenizer, maximum=budget)
    elif strategy == "section_aware":
        windows = section_aware_windows(text, tokenizer, maximum=budget)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    coverage = bytearray(len(text))
    for start, end in windows:
        coverage[start:end] = b"\1" * (end - start)
    if any(not covered and not character.isspace()
           for character, covered in zip(text, coverage)):
        raise ValueError(f"Uncovered source text in part {part}, section {section['id']}")
    chunks = []
    for index, (start, end) in enumerate(windows):
        chunk_text = text[start:end]
        embedding_text = f"{heading}\n{chunk_text}"
        tokens = len(token_offsets(tokenizer, embedding_text))
        if not 0 < tokens <= MAX_TOKENS:
            raise ValueError(f"Unexpected token count {tokens} in {part}:{section['id']}")
        source_pages = [page for first, last, page in page_ranges if first < end and last > start]
        chunks.append({
            "chunk_id": f"part{part}:{section['id']}:{strategy}:{index + 1}",
            "part": part, "section_id": section["id"], "section_title": section["title"],
            "policy_status": section["policy_status"],
            "source_use_constraints": section.get("source_use_constraints"),
            "pdf_pages": source_pages, "section_char_start": start, "section_char_end": end,
            "token_count": tokens, "heading": heading,
            "text": chunk_text, "embedding_text": embedding_text,
        })
    return chunks


def load_sections():
    manifest = json.loads((SNAPSHOTS / "manifest.json").read_text(encoding="utf-8"))
    sections = []
    for doc in manifest["documents"]:
        part = doc["part"]
        pdf = SNAPSHOTS / doc["file"]
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != doc["sha256"]:
            raise ValueError(f"Part {part} PDF does not match the recorded hash")
        folder = ROOT / "data" / "extracted"
        pages = json.loads((folder / f"part{part}-pages.json").read_text(encoding="utf-8"))
        audit = json.loads((folder / f"part{part}-sections.json").read_text(encoding="utf-8"))
        for section in audit["sections"]:
            if section["id"] != "Foreword":
                if section["policy_status"]["value"] not in {"unknown", "retired"}:
                    raise ValueError(f"Unexpected status for part {part}, {section['id']}")
                if section["policy_status"]["current_policy_presentation_allowed"] is not False:
                    raise ValueError(f"Unverified current-policy eligibility in part {part}, {section['id']}")
                if section["policy_status"]["snapshot_answering_allowed"] != (
                        section["policy_status"]["value"] == "unknown"):
                    raise ValueError(f"Unsafe snapshot-answer eligibility in part {part}, {section['id']}")
                sections.append((part, section, pages, doc))
    if not any(part == 1 and section["id"] == "70.2.1" for part, section, _, _ in sections):
        raise ValueError("Required Part 1 section 70.2.1 is missing")
    return sections, manifest


def model_files(local_only=False):
    path = Path(snapshot_download(
        repo_id=MODEL_REPOSITORY, revision=MODEL_REVISION,
        allow_patterns=MODEL_FILES, cache_dir=str(CACHE), local_files_only=local_only,
    ))
    hashes = {name: hashlib.sha256((path / name).read_bytes()).hexdigest()
              for name in MODEL_FILES}
    return path, hashes


def report(results, manifest):
    urls = {doc["part"]: doc["source_url"] for doc in manifest["documents"]}
    section_locations = {}
    for doc in manifest["documents"]:
        part = doc["part"]
        path = ROOT / "data" / "extracted" / f"part{part}-sections.json"
        for section in json.loads(path.read_text(encoding="utf-8"))["sections"]:
            section_locations.setdefault(section["id"], []).append(
                (part, section["start"]["pdf_page"]))

    def replacement_link(replacement):
        identifier = replacement["section_id"]
        locations = section_locations.get(identifier, [])
        if len(locations) == 1:
            part, page = locations[0]
            return f"[{identifier}]({urls[part]}#page={page})"
        return identifier + " (source location not uniquely identified)"

    counts = results["chunk_counts"]
    lines = [
        "# Milestone 2: retrieval strategy comparison", "",
        "**Research results only — not current-policy presentation or coverage answers.** "
        "Entries marked retired or removed must never be presented as current. "
        "Other entries are text from the CMS manual snapshot dated 2026-12-23, not marked retired "
        "and not independently verified as current.", "",
        f"Five fixed questions; top {TOP_K} chunks per strategy, ranked independently by cosine similarity "
        f"using the same local `{MODEL}` model (revision `{MODEL_REVISION}`), CPU inference and scoring. "
        "Scores are similarity values, not probabilities or coverage determinations.", "",
        f"**Fixed overlap:** section-bounded windows, including their heading, of up to {MAX_TOKENS} tokens with a target "
        f"of {OVERLAP} overlapping tokens, adjusted to word boundaries "
        f"({counts['fixed_overlap']} chunks). **Section-aware:** group whole extracted paragraphs "
        f"within a section up to {MAX_TOKENS} tokens including the heading; split longer paragraphs into non-overlapping "
        f"token windows ({counts['section_aware']} chunks). Both index the same section text, "
        "including Part 1 section 70.2.1; the unnumbered foreword is excluded.", "",
        "PDF page numbers are 1-based positions, not verified printed page numbers. Links open "
        "live CMS PDFs, which may change; the included snapshots are hash-verified. Excerpts are "
        "raw retrieved source text, not answers. Multiple results can come from the same section. "
        "Titles and boundaries are heuristic and may need review. Five examples do not establish "
        "retrieval accuracy or select a winning strategy. The Part 4 PDF page 106 flowchart "
        "is image-only and not embedded; NCD 280.3 uses written text only, with the "
        "[flowchart linked for reference](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106), "
        "not to decide individual eligibility.", "",
    ]
    lines += ["## Top-ranked section by question", "",
              "| Question | Fixed overlap | Section-aware |",
              "|---|---|---|"]
    for item in results["questions"]:
        fixed, aware = item["fixed_overlap"][0], item["section_aware"][0]
        lines.append(
            f"| {item['question']} | Part {fixed['part']} §{fixed['section_id']} "
            f"({fixed['score']:.4f}, {fixed['policy_status']['value']}) | "
            f"Part {aware['part']} §{aware['section_id']} "
            f"({aware['score']:.4f}, {aware['policy_status']['value']}) |")
    lines.append("")
    for item in results["questions"]:
        lines += [f"## {item['question']}", ""]
        for key, title in [("fixed_overlap", "Fixed overlap"), ("section_aware", "Section-aware")]:
            lines += [f"### {title}", ""]
            for rank, match in enumerate(item[key], 1):
                pages = ", ".join(f"[{page}]({urls[match['part']]}#page={page})"
                                  for page in match["pdf_pages"])
                excerpt = " ".join(match["text"].split())
                if len(excerpt) > 360:
                    excerpt = excerpt[:357].rstrip() + "..."
                lines += [
                    f"{rank}. **{match['score']:.4f}** — Part {match['part']}, "
                    f"section **{match['section_id']}** ({match['section_title']}); "
                    f"PDF page(s) {pages}; **{match['policy_status']['value']} — "
                    f"{'retired/removed, not current' if match['policy_status']['value'] == 'retired' else 'not marked retired; current status unverified'}**"
                    f"{'; explicit replacement: ' + ', '.join(replacement_link(r) for r in match['policy_status']['replacements']) if match['policy_status']['replacements'] else ''}"
                    f"{'; source referral: ' + ', '.join('Pub. ' + r['publication'] + ', chapter ' + r['chapter'] + ', section ' + r['section_id'] for r in match['policy_status']['referrals']) if match['policy_status']['referrals'] else ''}.",
                    f"   > {excerpt}", "",
                ]
    (ROOT / "reports" / "milestone-2.md").write_text(
        "\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main():
    sections, manifest = load_sections()
    model_path, hashes = model_files()
    tokenizer = Tokenizer.from_file(str(model_path / "tokenizer.json"))
    tokenizer.no_truncation()
    embedder = TextEmbedding(MODEL, specific_model_path=str(model_path),
                             cache_dir=str(CACHE), threads=2,
                             providers=["CPUExecutionProvider"], local_files_only=True)
    query_vectors = np.asarray(list(embedder.query_embed(QUESTIONS)), dtype=np.float32)
    query_norms = np.linalg.norm(query_vectors, axis=1, keepdims=True)
    if np.any(query_norms == 0) or not np.isfinite(query_vectors).all():
        raise ValueError("Invalid query embeddings")
    query_vectors /= query_norms
    results = {
        "model": MODEL, "model_repository": MODEL_REPOSITORY,
        "model_revision": MODEL_REVISION, "model_sha256": hashes,
        "max_tokens": MAX_TOKENS, "fixed_overlap_tokens": OVERLAP,
        "top_k": TOP_K, "similarity": "cosine", "provider": "CPUExecutionProvider",
        "chunk_counts": {}, "questions": [{"question": q} for q in QUESTIONS],
    }
    for strategy in ("fixed_overlap", "section_aware"):
        chunks = [{**chunk, "source_url": doc["source_url"],
                   "snapshot_sha256": doc["sha256"]}
                  for part, section, pages, doc in sections
                  for chunk in make_chunks(part, section, pages, tokenizer, strategy)]
        if not chunks:
            raise ValueError(f"No {strategy} chunks were produced")
        vectors = np.asarray(list(embedder.embed([c["embedding_text"] for c in chunks], batch_size=32)),
                             dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        if np.any(norms == 0) or not np.isfinite(vectors).all():
            raise ValueError("Invalid embedding vectors")
        vectors /= norms
        scores = query_vectors @ vectors.T
        results["chunk_counts"][strategy] = len(chunks)
        for index, row in enumerate(scores):
            ranking = sorted(range(len(chunks)), key=lambda i: (-float(row[i]), chunks[i]["chunk_id"]))[:TOP_K]
            results["questions"][index][strategy] = [
                {**chunks[i], "score": float(row[i])} for i in ranking
            ]
        print(f"{strategy}: {len(chunks)} chunks")
    (ROOT / "reports" / "milestone-2-results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report(results, manifest)


if __name__ == "__main__":
    main()
