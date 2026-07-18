#!/usr/bin/env python3
"""
Fetch the official BAMF 'Leben in Deutschland' Gesamtfragenkatalog PDF and
extract embedded images for the image-based questions.

Usage:
    python src/lid/fetch_lid.py

Downloads the catalog to src/lid/gesamtfragenkatalog.pdf (not committed) and
dumps every embedded image to src/lid/media/raw/ as pageNNN_imgNN.<ext>.
The relevant images must then be reviewed and saved as lid_NNN.png (NNN =
official question number) in src/lid/media/.

Source: BAMF — Gesamtfragenkatalog zum Test 'Leben in Deutschland'.
The questions are public official material; check the BAMF site if the URL moves.
"""

import os
import urllib.request

from pypdf import PdfReader

BAMF_PDF_URL = (
    "https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/"
    "gesamtfragenkatalog-lebenindeutschland.pdf?__blob=publicationFile"
)

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(SRC_DIR, "gesamtfragenkatalog.pdf")
RAW_DIR = os.path.join(SRC_DIR, "media", "raw")


def download_pdf():
    if os.path.exists(PDF_PATH):
        print(f"  ✔ PDF already present: {PDF_PATH}")
        return
    print(f"  ⬇️  Downloading {BAMF_PDF_URL}")
    req = urllib.request.Request(BAMF_PDF_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(PDF_PATH, "wb") as f:
        f.write(resp.read())
    print(f"  ✔ Saved to {PDF_PATH}")


def extract_images():
    os.makedirs(RAW_DIR, exist_ok=True)
    reader = PdfReader(PDF_PATH)
    count = 0
    for page_no, page in enumerate(reader.pages, start=1):
        for img_no, img in enumerate(page.images):
            ext = os.path.splitext(img.name)[1] or ".png"
            out = os.path.join(RAW_DIR, f"page{page_no:03d}_img{img_no:02d}{ext}")
            with open(out, "wb") as f:
                f.write(img.data)
            count += 1
    print(f"  ✔ Extracted {count} images to {RAW_DIR}")


if __name__ == "__main__":
    download_pdf()
    extract_images()
