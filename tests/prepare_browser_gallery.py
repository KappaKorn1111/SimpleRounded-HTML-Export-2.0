#!/usr/bin/env python3
"""Prepare a deterministic static gallery for browser accessibility tests."""
from __future__ import annotations
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import run_baseline as baseline

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_browser_gallery.py OUTPUT_DIRECTORY")
    output = Path(sys.argv[1]).resolve()
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    definitions = [("Album", "album", 4, {})]
    xml = ROOT / "tests" / "fixtures" / "xml" / "multiple-images.xml"
    baseline.prepare_output(output, definitions)
    params = dict(baseline.PARAMS)
    params["homepage"] = ""
    params["homepageUrl"] = ""
    command = [shutil.which("xsltproc") or "xsltproc", "--nonet"]
    for key, value in params.items():
        command += ["--stringparam", key, value]
    command += ["-o", str(output / "index.html"), str(ROOT / "SimpleRounded" / "template.xsl"), str(xml)]
    subprocess.run(command, cwd=output, check=True)
    if not (output / "index.html").is_file():
        raise SystemExit("browser test gallery index was not generated")
    image_pages = list((output / "album").glob("*.html"))
    if len(image_pages) != 4:
        raise SystemExit(f"expected four image detail pages, found {len(image_pages)}")
    print(f"BROWSER_GALLERY: {output}")
    print(f"IMAGE_DETAIL_PAGES: {len(image_pages)}")

if __name__ == "__main__":
    main()
