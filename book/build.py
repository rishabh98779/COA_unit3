#!/usr/bin/env python3
"""Build the COA Unit 3 study book: HTML -> PDF (Chromium) -> stamped PDF."""
import os, re, subprocess, sys, json, shutil
import pymupdf

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
PARTS = os.path.join(ROOT, "parts")
BUILD = os.path.join(ROOT, "build")
os.makedirs(BUILD, exist_ok=True)

BOOK_TITLE = "Computer Organization & Architecture \u00b7 Unit 3"
FOOTER_RIGHT = "I/O Organization \u00b7 Parallel Processing \u00b7 Pipelining"


def part(fname):
    p = os.path.join(PARTS, fname)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return f.read()


def render(html_path, pdf_path, extra=()):
    cmd = [
        "chromium", "--headless", "--no-sandbox", "--disable-gpu",
        "--no-pdf-header-footer", "--disable-dev-shm-usage",
        "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
        f"--print-to-pdf={pdf_path}", "file://" + html_path, *extra,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if not os.path.exists(pdf_path):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("render failed: " + pdf_path)


ANCHOR_SPAN = re.compile(r'<span class="anchor">##[^#]*##</span>')


def build_body(toc_pages, out_pdf, strip_anchors=False):
    css = open(os.path.join(BUILD, "style.css"), encoding="utf-8").read()
    body = part("front.html")
    toc_html = make_toc(toc_pages)
    body = body.replace("<!--TOC-->", toc_html)
    import glob
    files = [os.path.basename(p) for p in glob.glob(os.path.join(PARTS, "*.html"))
             if os.path.basename(p) != "front.html"]
    for f in sorted(files, key=lambda x: (x.startswith("back"), x)):
        body += part(f)
    body += part("back.html")
    if strip_anchors:
        body = ANCHOR_SPAN.sub("", body)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>COA Unit 3</title>
<style>@page{{size:A4;margin:21mm 16mm 19mm 16mm;}}{css}</style>
</head><body>{body}</body></html>"""
    html_path = os.path.join(BUILD, "book.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)
    render(html_path, out_pdf)
    return out_pdf


def make_toc(pages):
    from toc import TOC
    out = ['<div class="toc-list">']
    for level, title, anchor in TOC:
        pg = pages.get(anchor, "") if pages else "\u00b7\u00b7"
        if level == 0:
            out.append(f'<div class="toc-part"><span class="t">{title}</span>'
                       f'<span class="d"></span><span class="p">{pg}</span></div>')
        else:
            cls = "toc-ent" if level == 1 else "toc-ent sub"
            out.append(f'<div class="{cls}"><span class="t">{title}</span>'
                       f'<span class="d"></span><span class="p">{pg}</span></div>')
    out.append("</div>")
    return "\n".join(out)


def anchor_pages(pdf):
    """Map anchor id -> printed page number (1-based, cover excluded)."""
    doc = pymupdf.open(pdf)
    res = {}
    for i, page in enumerate(doc):
        t = page.get_text()
        for m in re.finditer(r"##([a-zA-Z0-9\-]+)##", t):
            res.setdefault(m.group(1), i + 1)
    return res, doc.page_count


def chapter_ranges(pages, npages):
    order = []
    from toc import CHAPTER_KEYS
    for key, label in CHAPTER_KEYS:
        if key in pages:
            order.append((pages[key], label))
    order.sort()
    ranges = []
    for idx, (start, label) in enumerate(order):
        end = order[idx + 1][0] - 1 if idx + 1 < len(order) else npages
        ranges.append((start, end, label))
    return ranges


def stamp(body_pdf, out_pdf, pages=None):
    found, npages = anchor_pages(body_pdf)
    pages = pages or found
    ranges = chapter_ranges(pages, npages)
    doc = pymupdf.open(body_pdf)
    font_reg = os.path.join(BUILD, "Inter-Regular.ttf")
    font_semi = os.path.join(BUILD, "Inter-SemiBold.ttf")
    W, H = doc[0].rect.width, doc[0].rect.height
    left = 16 * 72 / 25.4
    right = W - left
    navy = (0.055, 0.153, 0.251)
    muted = (0.357, 0.408, 0.463)
    teal = (0.055, 0.486, 0.525)

    def label_for(printed):
        for s, e, lab in ranges:
            if s <= printed <= e:
                return lab
        return ""

    tabs = []
    for s, e, lab in ranges:
        short = "A" if lab.startswith("Append") else lab.split()[1]
        tabs.append((s, e, short))

    def draw_tabs(page, printed):
        x1 = W - 0.5
        x0 = x1 - 13
        for idx, (s, e, short) in enumerate(tabs):
            y0 = 150 + idx * 33
            active = s <= printed <= e
            fill = teal if active else (0.905, 0.933, 0.949)
            page.draw_rect(pymupdf.Rect(x0, y0, x1, y0 + 27), color=None, fill=fill, radius=0.22)
            col = (1, 1, 1) if active else (0.44, 0.51, 0.57)
            tw = pymupdf.get_text_length(short, fontname="helv", fontsize=7.4)
            page.insert_text((x0 + 6 - tw / 2, y0 + 18), short, fontname="isemi",
                             fontfile=font_semi, fontsize=7.4, color=col)

    for i, page in enumerate(doc):
        printed = i + 1
        # header
        page.insert_text((left, 15 * 72 / 25.4), BOOK_TITLE, fontname="ireg",
                         fontfile=font_reg, fontsize=7.2, color=navy)
        lab = label_for(printed)
        if lab:
            w = pymupdf.get_text_length(lab.upper(), fontname="helv", fontsize=6.6)
            page.insert_text((right - w, 15 * 72 / 25.4), lab.upper(), fontname="ireg",
                             fontfile=font_reg, fontsize=6.6, color=(0.055, 0.486, 0.525))
        page.draw_line(pymupdf.Point(left, 17.2 * 72 / 25.4),
                       pymupdf.Point(right, 17.2 * 72 / 25.4),
                       color=(0.86, 0.89, 0.92), width=0.6)
        draw_tabs(page, printed)
        # footer
        page.draw_line(pymupdf.Point(left, H - 13.5 * 72 / 25.4),
                       pymupdf.Point(right, H - 13.5 * 72 / 25.4),
                       color=(0.86, 0.89, 0.92), width=0.6)
        page.draw_rect(pymupdf.Rect(left, H - 10.6 * 72 / 25.4,
                                    left + 3.2, H - 7.4 * 72 / 25.4),
                       color=None, fill=teal)
        num = str(printed)
        w = pymupdf.get_text_length(num, fontname="helv", fontsize=8.4)
        page.insert_text((W / 2 - w / 2, H - 8.2 * 72 / 25.4), num, fontname="isemi",
                         fontfile=font_semi, fontsize=8.4, color=navy)
        w2 = pymupdf.get_text_length(FOOTER_RIGHT, fontname="helv", fontsize=6.4)
        page.insert_text((right - w2, H - 8.2 * 72 / 25.4), FOOTER_RIGHT, fontname="ireg",
                         fontfile=font_reg, fontsize=6.4, color=muted)
    doc.save(out_pdf, garbage=4, deflate=True)
    return pages, npages


def build_cover(out_pdf):
    html = open(os.path.join(SRC, "cover.html"), encoding="utf-8").read()
    css = open(os.path.join(BUILD, "style.css"), encoding="utf-8").read()
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>@page{{size:A4;margin:0;}}{css}</style></head><body>{html}</body></html>"""
    p = os.path.join(BUILD, "cover.html")
    open(p, "w", encoding="utf-8").write(doc)
    render(p, out_pdf)


def merge(cover_pdf, body_pdf, out_pdf):
    c = pymupdf.open(cover_pdf)
    b = pymupdf.open(body_pdf)
    c.insert_pdf(b)
    c.set_metadata({
        "title": "Computer Organization & Architecture \u2014 Unit 3 Complete Visual Study Book",
        "author": "Study book compiled from 25CST-201/25ITT-201 Unit 3 lecture material",
        "subject": "I/O Organization, Interrupts, DMA, IOP, Parallel Processing, ILP, Pipeline Hazards, Speedup",
        "keywords": "COA, Unit 3, 25CST-201, 25ITT-201, Flynn, DMA, pipelining, Amdahl",
    })
    c.set_toc(build_outline())
    c.save(out_pdf, garbage=4, deflate=True)


def build_outline():
    from toc import TOC
    out = []
    for level, title, anchor in TOC:
        # +1: printed page N is PyMuPDF page N+1 because the cover is page 1
        out.append([level + 1, title, anchor_page_global.get(anchor, 1) + 1])
    return out


anchor_page_global = {}



def _norm(t):
    t = t.replace("\u2013", "-").replace("\u2014", "-").replace("\u00b7", ".")
    return re.sub(r"[^a-z0-9]", "", t.lower())


def probe_pages(body_pdf, guess, window=6):
    """Read the real page of each contents entry from the rendered, marker-free body."""
    from toc import TOC
    doc = pymupdf.open(body_pdf)
    texts = [_norm(p.get_text()) for p in doc]
    out = dict(guess)
    for _level, title, anchor in TOC:
        p = guess.get(anchor)
        if not p or p <= 10:
            # front matter sits before the body of the book and its titles also
            # appear inside the contents list, so text probing would match those
            continue
        t = re.sub(r"^(Part\s*\d+|Appendix\s*[A-H])\s*\u00b7\s*", "", title)
        t = re.sub(r"^\d+(\.\d+)?\s+", "", t)
        probe = _norm(t)[:26]
        if len(probe) < 6:
            continue
        for delta in sorted(range(-window, window + 1), key=abs):
            c = p + delta
            if 1 <= c <= len(texts) and probe in texts[c - 1]:
                out[anchor] = c
                break
    return out


def ensure_ttf():
    """PyMuPDF can only stamp with TTF/OTF, so unpack the Inter woff2 faces once."""
    from fontTools.ttLib import TTFont
    for name in ("Inter-Regular", "Inter-SemiBold"):
        src = os.path.join(ROOT, "fonts", name + ".woff2")
        dst = os.path.join(BUILD, name + ".ttf")
        packed = os.path.join(ROOT, "fonts", name + ".ttf")
        if not os.path.exists(dst) and os.path.exists(packed):
            # shipped unpacked so the source rebuilds without the brotli dependency
            shutil.copy(packed, dst)
        elif not os.path.exists(dst) and os.path.exists(src):
            f = TTFont(src)
            f.flavor = None
            f.save(dst)


def main():
    ensure_ttf()
    shutil.copy(os.path.join(SRC, "style.css"), os.path.join(BUILD, "style.css"))
    fdst = os.path.join(BUILD, "fonts")
    if not os.path.exists(fdst):
        os.symlink(os.path.join(ROOT, "fonts"), fdst)

    # pass 1: rough pagination, read from the invisible markers
    b1 = os.path.join(BUILD, "body1.pdf")
    build_body(None, b1)
    pages, n = anchor_pages(b1)
    print(f"pass1: {n} pages, {len(pages)} anchors")

    # pass 2..n: render the marker-free body and re-read the real heading pages
    # (markers take up a sliver of space, so their pagination is not the final one)
    clean = os.path.join(BUILD, "body_clean.pdf")
    for attempt in range(2, 7):
        build_body(pages, clean, strip_anchors=True)
        fixed = probe_pages(clean, pages)
        if fixed == pages:
            print(f"pass{attempt}: pagination stable")
            break
        moved = {k: (pages[k], fixed[k]) for k in fixed if fixed[k] != pages.get(k)}
        print(f"pass{attempt}: corrected {len(moved)} anchors", moved if len(moved) < 6 else "")
        pages = fixed
    else:
        raise SystemExit("pagination did not converge")

    anchor_page_global.clear()
    anchor_page_global.update(pages)
    cov = os.path.join(BUILD, "cover.pdf")
    build_cover(cov)
    stamped = os.path.join(BUILD, "body_stamped.pdf")
    stamp(clean, stamped, pages)
    final = os.path.join(ROOT, "..", "COA_Unit_3_Complete_Visual_Study_Book.pdf")
    merge(cov, stamped, os.path.abspath(final))
    print("final:", os.path.abspath(final))


if __name__ == "__main__":
    main()
