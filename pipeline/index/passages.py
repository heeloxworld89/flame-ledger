"""M-INDEX. Report passages the interpreter may cite: NTRS text layers (by page) + PSI API objective/approach/
hypothesis/impacts text. These are the ONLY text spans the interpreter may quote.

CONTRACT
- build_passages() -> list[Passage]: stable ids '<source_id>://p<page>/<n>' (PSI records: '<source_id>://<field>/<n>');
  text verbatim (whitespace collapsed with pipeline.extract.validate.normalise_ws, HTML tags stripped from the XHTML
  text layer, nothing else); sha256 = the source file's hash, re-verified against data/raw/**/MANIFEST.csv;
  <= ~1,500 chars each; never table cells from tm_txt (rotated headers are garbled).
- The app's MiniSearch index and api/interpret.ts read app/public/data/passages.json; ids are the citation ids.
- source_text(source_id) is the text every passage of that source is a substring of (after normalise_ws).

Rules (BOARD I0 brief):
- Chunks are contiguous spans of one page's prose, cut at sentence boundaries (never mid-word), ~60-200 words.
- Skipped: front matter before page 1, tables of contents, reference lists, nomenclature/acronym/symbol lists,
  acknowledgments, author/affiliation blocks, running headers/footers, figure-internal fragments, TM Appendix A
  table pages, and any span containing an email address or phone number.
- Excluded source: Olson & T'ien 2000 (NTRS 20000004509). Its OCR text layer is word-scrambled (MANIFEST note
  "OCR layer garbled: read from page images"), so no span of it is a faithful quote of the paper.
- Not included here: S2 panel quotes (data/clean/panel_quotes.json). They are short receipts for Panel B numbers,
  some transcribed from page images, so they cannot meet the verbatim-against-text-layer or 60-200 word rules.

config.SOURCES only registers the TM text layer (tm_txt); the other text layers and the PSI API records are
registered in INDEX_SOURCES below ("a passage/source registry id", models.Provenance) and hash-checked the same way
pipeline.sources does (MANIFEST row + recomputed sha256; refuse on mismatch).
"""
from __future__ import annotations

import functools
import html
import json
import math
import re
from dataclasses import dataclass

from pipeline.config import ROOT
from pipeline.extract.validate import normalise_ws
from pipeline.models import Passage
from pipeline.provenance.chain import file_sha256
from pipeline.sources import SourceHashMismatch, load_manifests, verify

MIN_WORDS = 60          # target lower bound for a chunk cut from a longer run
MAX_WORDS = 200         # hard upper bound per chunk
MAX_CHARS = 1500        # contract: <= ~1,500 chars
MIN_RUN_WORDS = 25      # a whole prose run shorter than this is a label/caption fragment: skipped
PSI_FIELDS = ("objective", "approach", "hypothesis", "researchImpacts")

# TM: the text layer prints the page footer "NASA/TM-20210011385 <n>" at the TOP of each page's text.
# PDF page = printed page + 8 (MANIFEST: Appendix A tables = PDF 111-121 = printed 103-113).
TM_PDF_OFFSET = 8
# Appendix A test-matrix pages (printed 103-114; TOC: A.6 starts p.112, Appendix B starts p.115). Table cells only.
TM_TABLE_PAGES = frozenset(range(103, 115))


@dataclass(frozen=True)
class IndexSource:
    source_id: str
    path: str                 # relative to ROOT
    title: str
    kind: str                 # tm | xhtml | ices2017 | marcum2016 | psi_api


_NTRS = "data/raw/ntrs/"
INDEX_SOURCES: dict[str, IndexSource] = {
    "tm_txt": IndexSource("tm_txt", _NTRS + "TM-20210011385.pdf.txt",
                          "NASA/TM-20210011385: Burning and Suppression of Solids-II (BASS-II) Summary Report "
                          "(Olson, Ferkul, Bhattacharjee, Miller, Fernandez-Pello, Link, T'ien, Wichman; 2021)", "tm"),
    "ices2025_392_txt": IndexSource("ices2025_392_txt", _NTRS + "ICES_2025-392-correctedcaptions.pdf.txt",
                                    "ICES-2025-392: Solid Fuel Ignition Testing for Lunar Applications, Theory and "
                                    "Experimental Results (Urban, Olson, Dietrich, et al.; 2025)", "xhtml"),
    "ices2017_370_txt": IndexSource("ices2017_370_txt", _NTRS + "20170006615.txt",
                                    "ICES-2017-370: Mixed Convection Blowoff Limits as a Function of Oxygen "
                                    "Concentration and Upward Forced Stretch Rate for Burning PMMA Rods of Various "
                                    "Sizes (Marcum, Ferkul, Olson; 2017)", "ices2017"),
    "marcum2016_txt": IndexSource("marcum2016_txt", _NTRS + "20160012691.txt",
                                  "NTRS 20160012691: Correlation of Normal Gravity Mixed Convection Blowoff Limits "
                                  "with Microgravity Forced Flow Blowoff Limits (Marcum, Olson, Ferkul; 2016)",
                                  "marcum2016"),
}
EXCLUDED_SOURCES: dict[str, str] = {
    _NTRS + "20000004509.txt": "Olson & T'ien 2000 OCR layer is word-scrambled (MANIFEST: 'OCR layer garbled: read "
                               "from page images'); no verbatim span is a faithful quote of the paper.",
}


def _psi_sources() -> dict[str, IndexSource]:
    out: dict[str, IndexSource] = {}
    for rel in sorted(load_manifests()):
        m = re.fullmatch(r"data/raw/psi_api/investigations/PSI-(\d+)\.json", rel)
        if not m:
            continue
        rec = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        acr = (rec.get("investigationAcronym") or "").strip()
        title = f"{rec['accession']}{' ' + acr if acr else ''}: {rec.get('title', '').strip()} (NASA PSI record)"
        sid = f"psi{m.group(1)}_api"
        out[sid] = IndexSource(sid, rel, title, "psi_api")
    return out


@functools.lru_cache(maxsize=None)
def all_sources() -> dict[str, IndexSource]:
    return {**INDEX_SOURCES, **_psi_sources()}


@functools.lru_cache(maxsize=None)
def source_sha256(source_id: str) -> str:
    """Recompute and check against MANIFEST.csv (same rule as pipeline.sources). Raises SourceHashMismatch."""
    if source_id == "tm_txt":
        return verify(["tm_txt"])["tm_txt"]
    src = all_sources().get(source_id)
    if src is None:
        raise SourceHashMismatch(f"unknown index source_id {source_id!r}")
    want = load_manifests().get(src.path)
    if want is None:
        raise SourceHashMismatch(f"{src.path}: no MANIFEST.csv row")
    path = ROOT / src.path
    if not path.exists():
        raise SourceHashMismatch(f"{src.path}: file missing")
    got = file_sha256(path)
    if got != want:
        raise SourceHashMismatch(f"{src.path}: sha256 {got} != manifest {want}")
    return got


def _raw(src: IndexSource) -> str:
    return (ROOT / src.path).read_text(encoding="utf-8")


def strip_tags(s: str) -> str:
    """XHTML text layer -> text: drop <head>, replace every tag by a newline, unescape entities. Nothing else."""
    s = re.sub(r"<head>.*?</head>", "\n", s, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "\n", s))


def source_text(source_id: str) -> str:
    """The text every passage of `source_id` is a verbatim substring of (after normalise_ws)."""
    src = all_sources()[source_id]
    if src.kind == "xhtml":
        return strip_tags(_raw(src))
    if src.kind == "psi_api":
        rec = json.loads(_raw(src))
        return "\n\n".join(rec.get(f) or "" for f in PSI_FIELDS)
    return _raw(src)


# --------------------------------------------------------------------------------------------- page splitting
# Each splitter returns [(page_for_id, locator, [lines])]; header/footer lines are not included.

def _pages_tm(text: str) -> list[tuple[int, str, list[str]]]:
    out = []
    marks = list(re.finditer(r"^NASA/TM-20210011385[ \t]*(\S*)[ \t]*$", text, flags=re.M))
    for i, m in enumerate(marks):
        if not m.group(1).isdigit():
            continue                                 # cover, roman-numbered front matter (TOC)
        printed = int(m.group(1))
        if printed in TM_TABLE_PAGES:
            continue
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append((printed, f"txt:printed_page={printed};pdf_page={printed + TM_PDF_OFFSET}",
                    text[m.end():end].splitlines()))
    return out


def _pages_xhtml(text: str) -> list[tuple[int, str, list[str]]]:
    out = []
    for n, chunk in enumerate(text.split('<div class="page">')[1:], start=1):
        lines = [ln for ln in strip_tags(chunk).splitlines()
                 if not re.fullmatch(r"\s*(\d{1,2}\s*)?International Conference on Environmental Systems\s*", ln)]
        out.append((n, f"txt:page={n};printed={n}", lines))
    return out


def _pages_by_footer(lines: list[str], footer: re.Pattern, first_page_end: re.Pattern | None,
                     header: re.Pattern) -> list[tuple[int, str, list[str]]]:
    """Page n ends at a line holding just 'n' that is followed (blank lines aside) by `footer` or EOF."""
    bounds: list[tuple[int, int, int]] = []          # (page, first line index of footer block, line after it)
    for i, ln in enumerate(lines):
        if not re.fullmatch(r"\s*\d{1,2}\s*", ln):
            continue
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j == len(lines) or footer.fullmatch(lines[j]):
            bounds.append((int(ln), i, j + 1 if j < len(lines) else j))
    out: list[tuple[int, str, list[str]]] = []
    start = 0
    if first_page_end is not None and bounds and bounds[0][0] == 2:
        k = next(i for i, ln in enumerate(lines) if first_page_end.fullmatch(ln))
        out.append((1, "txt:pdf_page=1;printed=1", lines[:k]))
        start = k
    for page, i, nxt in bounds:
        body = [ln for ln in lines[start:i] if not header.fullmatch(ln)]
        out.append((page, f"txt:pdf_page={page};printed={page}", body))
        start = nxt
    return out


def _pages(src: IndexSource) -> list[tuple[int, str, list[str]]]:
    text = _raw(src)
    if src.kind == "tm":
        return _pages_tm(text)
    if src.kind == "xhtml":
        return _pages_xhtml(text)
    if src.kind == "ices2017":
        # p.1 carries no footer in this layer; p.2 begins at 'I. Introduction' (checked against the PDF page text).
        return _pages_by_footer(text.splitlines(), re.compile(r"\s*International Conference on Environmental Systems\s*"),
                                re.compile(r"\s*I\. Introduction\s*"),
                                re.compile(r"\s*47th International Conference on Environmental Systems\s*"))
    if src.kind == "marcum2016":
        hdr = re.compile(r"\s*2016 Spring Technical Meeting( of the Central States Section of the Combustion Institute)?\s*")
        return _pages_by_footer(text.splitlines(), hdr, None, hdr)
    raise ValueError(src.kind)


# --------------------------------------------------------------------------------------------- prose detection

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE = re.compile(r"(?<!\d)(\(?\d{3}\)?[-. ]\d{3}[-.]\d{4}|\+\d[\d .-]{7,}\d)(?!\d)")
_DOTS = re.compile(r"\.{5,}|(?:\. ){4,}")
_HEADING_NUM = re.compile(r"^((\d+\.\d+(\.\d+)*\.?)|(\d+\.0?)|([IVX]+\.)|([A-Z]\.\d+(\.\d+)*\.?)|(Appendix [A-Z]\.?[—–-]*))"
                          r"\s*[A-Z][^,;]*$")
_SKIP_SECTIONS = re.compile(r"^(references?|bibliography|nomenclature|acronyms?( and abbreviations)?|symbols|contents|"
                            r"acknowledge?ments?|list of (figures|tables)|publications\b|.*papers and presentations)", re.I)
_ADDRESS = re.compile(r"\b(\d{5}(-\d{4})?|Mail Stop|Brookpark Road|Ohio|OH|CA|IN|NM|FL|USA)\b\.?,?\s*$|"
                      r"\b(University|Research Center|Institute|Inc\.)\b[^.]*,\s*[A-Z][a-z]+")
# Reference entry starts: '12. Olson, S.L.; ...', '• Bhattacharjee, S., et al.:', '6. Limero, Thomas; Beck, ...'
_REF_START = re.compile(r"^(•\s*|\d{1,3}\.\s+|\[\d{1,3}\]\s*|\d{1,2}(?=[A-Z]))[A-Z][\w'’\-]+(\s[A-Z][\w'’\-]+)?,\s*"
                        r"(([A-Z]\.\s?)+|[A-Z][a-z]+[;,]|[A-Z]\.[A-Z]\.)")
# Author lines ('David Urban1, Sandra Olson2, ...') and affiliation footnotes ('2 Aerospace Engineer, ...').
_AUTHORS = re.compile(r"([A-Z][a-z]+(\s[A-Z]\.)?\s[A-Z][\w'’\-]+\s?\d{1,2},?\s*){2,}")
_AFFIL_NOTE = re.compile(r"^\d{1,2}\s*[A-Z][\w ,&\-]*\b(Engineer|Scientist|Professor|Student|Chemist|Director|Manager|"
                         r"Researcher|Leader|Lead|Fellow|Member|Faculty|Branch|Division)\b")
_CONF_HEADER = re.compile(r"^\d{2}(st|nd|rd|th) International Conference on Environmental Systems|"
                          r"^\d{1,2}-\d{1,2} July 20\d\d,")
_URL_LINE = re.compile(r"https?://\S+")              # bare link annotations ('http://flame.sdsu.edu/')
_REF_LINE = re.compile(r"\b(1[89]|20)\d{2}\b.*(\bpp?\.\s*\d|\b[Vv]ol\.|Proc\.|Combust\.|Journal|\bJ\.\s|NASA[/ ]T[MP]|AIAA[- ]\d)")
_TERMINAL = (".", "?", "!", ";", ",", ")", "”", '"')


def _alpha_ratio(tokens: list[str]) -> float:
    def wordy(t: str) -> bool:
        core = t.strip("()[]{},.;:\"“”'’!?")
        letters = sum(c.isalpha() for c in core)
        return letters >= 2 and letters >= 0.6 * len(core)
    return sum(map(wordy, tokens)) / len(tokens) if tokens else 0.0


def _is_heading(s: str) -> bool:
    words = s.split()
    if _HEADING_NUM.match(s):
        return len(words) <= 16 and not s.endswith((".", ","))
    if len(words) > 6 or "," in s:
        return False
    return not s.endswith(_TERMINAL)


def _heading_title(s: str) -> str:
    return re.sub(r"^(Appendix [A-Z]\.?[—–-]*|\d+(\.\d+)*\.?|[IVX]+\.|[A-Z]\.\d+(\.\d+)*\.?)\s*", "", s).strip()


def _junk_line(s: str, tokens: list[str], prev_terminal: bool) -> bool:
    return bool(_DOTS.search(s) or _EMAIL.search(s) or _PHONE.search(s) or _ADDRESS.search(s) or _REF_LINE.search(s)
                or _AUTHORS.search(s) or _AFFIL_NOTE.match(s) or _CONF_HEADER.match(s) or _URL_LINE.fullmatch(s)
                or _alpha_ratio(tokens) < 0.6
                or (len(tokens) < 4 and prev_terminal and not s.endswith((".", "?", "!"))))


def _prose_runs(pages: list[tuple[int, str, list[str]]]) -> list[tuple[int, str, str]]:
    """[(page, locator, run_text)] where run_text is a contiguous, whitespace-normalised span of that page.
    Blank lines do not break a run (the TM layer breaks paragraphs after their first line); headings, junk lines
    and page boundaries do. Skipped sections (references, nomenclature, ...) last until the next section heading."""
    runs: list[tuple[int, str, str]] = []
    skipping = False
    for page, loc, raw_lines in pages:
        lines = [ln.strip() for ln in raw_lines if ln.strip()]
        cur: list[str] = []
        prev_terminal = True

        def flush() -> None:
            text = normalise_ws(" ".join(cur))
            if len(text.split()) >= MIN_RUN_WORDS:
                runs.append((page, loc, text))
            cur.clear()

        for i, s in enumerate(lines):
            tokens = s.split()
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if re.fullmatch(r"[A-Z]", s) and re.match(r"[A-Z]{2,}", nxt):
                flush()                               # drop cap: 'D' + 'IFFUSION flames ...'
                if not skipping:
                    cur.append(s)
                prev_terminal = False
                continue
            continuation = not prev_terminal and s[:1].islower()
            if not continuation and _is_heading(s):
                flush()
                title = _heading_title(s)
                if _SKIP_SECTIONS.match(title):
                    skipping = True
                elif _HEADING_NUM.match(s) or title.rstrip(":").lower() in {"abstract", "summary", "introduction"}:
                    skipping = False
                prev_terminal = True
                continue
            if not skipping and _REF_START.match(s):
                skipping = True                       # a reference list without its heading on this page
            if skipping or _junk_line(s, tokens, prev_terminal):
                flush()
                prev_terminal = True
                continue
            cur.append(s)
            prev_terminal = s.endswith((".", "?", "!", ".”", '."', ".)"))
        flush()
    return runs


# --------------------------------------------------------------------------------------------- chunking

_ABBREV = {"fig", "figs", "eq", "eqs", "ref", "refs", "al", "e.g", "i.e", "vs", "no", "nos", "approx", "dr", "mr",
           "ms", "sec", "secs", "vol", "pp", "p", "cf", "ca", "ch", "tab", "inc", "co", "corp", "st", "jr", "u.s",
           "ph.d", "resp", "min", "max", "nom", "avg"}
_SENT_END = re.compile(r"[.!?][\"”’)\]]*\s+(?=[A-Z0-9(“\"\[])")


def split_sentences(text: str) -> list[str]:
    """Split a normalised span at sentence ends. Pieces re-joined with ' ' give back `text` exactly."""
    out, start = [], 0
    for m in _SENT_END.finditer(text):
        before = text[start:m.start() + 1].split()
        last = before[-1].rstrip(".!?\"”’)]").lower() if before else ""
        if last in _ABBREV or re.fullmatch(r"[a-z]", last):
            continue                                  # 'Fig. 3', 'et al. (2015)', initials 'S. L. Olson'
        out.append(text[start:m.end()].rstrip())
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def _hard_split(sentence: str) -> list[str]:
    words, out, cur = sentence.split(" "), [], []
    for w in words:
        if cur and (len(cur) + 1 > MAX_WORDS or len(" ".join(cur + [w])) > MAX_CHARS):
            out.append(" ".join(cur))
            cur = []
        cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return out


def chunk(text: str) -> list[str]:
    """Contiguous, sentence-bounded chunks of a normalised span: balanced ~60-200 words, <= MAX_CHARS."""
    sents = [p for s in split_sentences(text) for p in
             (_hard_split(s) if len(s.split()) > MAX_WORDS or len(s) > MAX_CHARS else [s])]
    total = sum(len(s.split()) for s in sents)
    n = max(1, math.ceil(total / 170))
    target = total / n
    out, cur, cur_w = [], [], 0
    for s in sents:
        w = len(s.split())
        too_big = cur and (cur_w + w > MAX_WORDS or len(" ".join(cur + [s])) > MAX_CHARS)
        if too_big or (cur and cur_w >= target and total - cur_w - sum(len(x.split()) for x in out) >= MIN_WORDS // 2):
            out.append(" ".join(cur))
            cur, cur_w = [], 0
        cur.append(s)
        cur_w += w
    if cur:
        tail = " ".join(cur)
        if out and len(tail.split()) < MIN_WORDS // 2 and len((out[-1] + " " + tail).split()) <= MAX_WORDS \
                and len(out[-1]) + 1 + len(tail) <= MAX_CHARS:
            out[-1] = out[-1] + " " + tail
        else:
            out.append(tail)
    return out


def _clean(span: str) -> bool:
    return not (_EMAIL.search(span) or _PHONE.search(span))


# --------------------------------------------------------------------------------------------- build

def _report_passages(src: IndexSource) -> list[Passage]:
    sha = source_sha256(src.source_id)
    out: list[Passage] = []
    counters: dict[int, int] = {}
    for page, loc, run in _prose_runs(_pages(src)):
        for text in chunk(run):
            if not _clean(text):
                continue
            n = counters[page] = counters.get(page, 0) + 1
            out.append(Passage(id=f"{src.source_id}://p{page}/{n}", source_id=src.source_id, title=src.title,
                               locator=loc, page=page, text=text, sha256=sha))
    return out


def _psi_passages(src: IndexSource) -> list[Passage]:
    sha = source_sha256(src.source_id)
    rec = json.loads(_raw(src))
    out: list[Passage] = []
    for field in PSI_FIELDS:
        text_all = normalise_ws(rec.get(field) or "")       # whole field: list lead-ins stay with their lists
        if len(text_all.split()) < 5:
            continue
        for n, text in enumerate((t for t in chunk(text_all) if _clean(t)), start=1):
            out.append(Passage(id=f"{src.source_id}://{field}/{n}", source_id=src.source_id, title=src.title,
                               locator=f"json:accession={rec['accession']};field={field};chunk={n}", page=None,
                               text=text, sha256=sha))
    return out


def build_passages() -> list[Passage]:
    """Every indexed passage, in a stable order (registry order, then page/field order)."""
    out: list[Passage] = []
    for src in all_sources().values():
        out.extend(_psi_passages(src) if src.kind == "psi_api" else _report_passages(src))
    ids = [p.id for p in out]
    if len(set(ids)) != len(ids):
        raise RuntimeError("duplicate passage ids")
    return out


def search(passages: list[Passage], query: str, limit: int = 5) -> list[Passage]:
    """Keyword match (Python stand-in for the app's MiniSearch): rank by count of query terms present."""
    terms = [t for t in re.findall(r"[a-z0-9][a-z0-9-]+", query.lower()) if len(t) > 2]
    scored = []
    for i, p in enumerate(passages):
        low = p.text.lower()
        hits = sum(1 for t in terms if t in low)
        if hits:
            scored.append((-hits, i, p))
    return [p for _, _, p in sorted(scored)[:limit]]
