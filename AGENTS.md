# Repository knowledge

## Deliverables

* `COA_Unit_3_Complete_Visual_Study_Book.pdf` — the finished 114-page book (A4, cover + 113 body pages).
* `COA_Unit_3_Book_Source.zip` — editable source (HTML/CSS/SVG, build script, fonts). Unzips and rebuilds with `cd COA_Unit_3_Book_Source && python3 build.py`.

## Book source tree

```
book/
  build.py     render -> stamp headers/footers/page numbers -> merge cover; two-pass TOC resolution
  toc.py       TOC list [(level, title, anchor)] + CHAPTER_KEYS for running headers
  src/         cover.html, style.css (whole design system)
  parts/       front.html, ch1*.html ... ch8.html, backa/b/c.html
  fonts/       Inter (woff2, converted to ttf on build) + JetBrains Mono
```

Part order in the build: `front.html`, then all other `parts/*.html` sorted with key
`(x.startswith("back"), x)` so appendices render after the chapters.

## Things that bite

* Every section needs `<span class="anchor">##a-x-y##</span>` and a matching id in `toc.py`,
  otherwise the TOC line has no page number (build prints unresolved anchors).
* SVG marker ids must be unique book-wide (`f45a`, `f45b`, …) because all parts are
  concatenated into one document; duplicates silently redirect arrows.
* Keep every figure `viewBox="0 0 700 H"` so all diagrams share one scale.
* Anchors are stripped in a final extra render pass (`strip_anchors=True`) so `##a-x-y##`
  never leaks into the PDF text layer; that pass is only used when the page count is unchanged.
* Chromium does **not** honour `break-after: avoid` on headings reliably — do not try to fix
  "orphan heading + big whitespace" with CSS; add prose (or move the figure above the
  paragraph) instead.
* `rust`-free tooling only: no `zip` binary in the container, use Python's `zipfile`; use
  `fontTools` to unpack woff2 for PyMuPDF text stamping.
