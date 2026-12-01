# COA Unit 3 — Complete Visual Study Book (editable source)

This folder contains the full source of `COA_Unit_3_Complete_Visual_Study_Book.pdf`.
Everything is plain HTML and CSS; every diagram is inline SVG, so there is no binary
image asset to re-edit.

## Layout

```
book/
  build.py            build pipeline: HTML -> PDF (headless Chromium) -> page stamps -> cover merge
  toc.py              table of contents + chapter labels (used by build.py)
  src/
    cover.html        front cover artwork (SVG)
    style.css         complete typographic and colour system (A4, print rules)
  parts/
    front.html        title page, TOC placeholder, preface, how-to, syllabus checklist
    ch1.html … ch5.html   Parts 1–5 (split into several files each: ch1/ch1b/ch1c …)
    ch6a–c.html       Part 6  Parallel processing and Flynn's classification
    ch7a–c.html       Part 7  ILP and pipeline hazards
    ch8.html          Part 8  Throughput and speedup
    backa–c.html      Appendices A–H, references, colophon
  fonts/              Inter and JetBrains Mono (embedded in the PDF)
```

Part files are concatenated in this order: `front.html`, then every other `*.html` in
`parts/` sorted alphabetically with the `back*` files forced last (`ch*.html` before
`back*.html`, since `ch` sorts before `back` only by name — the sort key handles it).

## Build

Requirements: Python 3, PyMuPDF (`pip install pymupdf`), and a headless Chromium binary
on `PATH` (`chromium`).

```bash
cd book
python3 build.py
```

The build runs two rendering passes. The first pass renders the book with placeholder
page numbers in the table of contents; anchor markers of the form `<span class="anchor">##a-1-1##</span>`
are read back from the PDF to learn the real printed page of every section. The second
pass rewrites the TOC with those numbers. If pagination shifts, the build repeats until it
is stable and asserts convergence.

Output: `../COA_Unit_3_Complete_Visual_Study_Book.pdf`.

## Editing rules

* Every section starts with an anchor `<span class="anchor">##a-x-y##</span>`. The same id
  must exist in `toc.py` or the TOC entry will have no page number.
* Figures are `<figure class="fig">` with an inline `<svg viewBox="0 0 700 H">`. Keep the
  viewBox width at 700 so every diagram shares one scale; the height alone changes.
* Marker `id`s inside SVG `<defs>` must be unique across the whole book
  (`f45a`, `f45b`, …); the build concatenates every part into one document, and duplicate
  ids would make arrows point at the wrong definition.
* Colour keys: navy `#0E2740` control/processor blocks, teal `#0E7C86` data paths and
  memory, orange `#DE7A2E` control signals, highlights and the active edge, grey
  `#8FA3B5` annotations.
