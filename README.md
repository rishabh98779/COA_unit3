# COA Unit 3 — Complete Visual Study Book

A professionally typeset, fully illustrated study book for **Computer Organization & Architecture,
Unit 3** (25CST-201 / 25ITT-201), built from the Unit 3 lecture material and designed as a
print-ready engineering textbook.

## Contents

| File | What it is |
| --- | --- |
| `COA_Unit_3_Complete_Visual_Study_Book.pdf` | The book — 115 pages, A4, 8 parts, 55 vector figures, appendices |
| `COA_Unit_3_Book_Source.zip` | Editable source: HTML, CSS, inline SVG, build script, fonts |
| `book/` | The same source, unpacked and directly editable |
| `Lecture 3_merged-compressed.pdf` | The primary lecture material the book was written from |
| `AGENTS.md` | Build knowledge: pipeline, ordering rules, gotchas |

## Coverage

| Part | Lecture | Topic |
| --- | --- | --- |
| 1 | 3.1.1 | Peripheral devices, I/O interfaces, asynchronous data transfer (strobe and handshaking) |
| 2 | 3.1.2 | Interrupts — types, handling mechanism, priority, masking, nesting |
| 3 | 3.1.3 | Modes of transfer: programmed I/O |
| 4 | 3.1.4 | Interrupt-driven I/O and DMA |
| 5 | 3.1.5 | Input–output processor |
| 6 | 3.2.1 | Parallel processing and Flynn's classification |
| 7 | 3.2.2 | Instruction-level parallelism and pipeline hazards |
| 8 | 3.2.3 | Throughput and speedup |

Appendices A–H: consolidated comparison tables, formula sheet, glossary, chapter-wise exam
preparation, a 32-question viva bank, worked practice problems, a one-page last-minute revision
sheet and a final syllabus checklist.

## Rebuilding the PDF

```bash
cd book
python3 build.py       # needs PyMuPDF, fontTools and a headless Chromium on PATH
```

The build resolves the table-of-contents page numbers by rendering twice, then stamps running
headers, footers and page numbers before merging the cover. See `AGENTS.md` for the layout rules
and the traps (unique SVG marker ids, anchor naming, `<figure>` conventions).
