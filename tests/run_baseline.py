#!/usr/bin/env python3
"""Execute baseline checks against the imported, unmodified XSLT.

Synthetic fixtures are derived from the checked-in historical-schema seed.
This test deliberately fails if the original stylesheet cannot execute.
"""
from __future__ import annotations

import argparse
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XSL = ROOT / "SimpleRounded" / "template.xsl"
DESKTOP = ROOT / "SimpleRounded" / "SimpleRounded.desktop"
SEED = ROOT / "tests" / "fixtures" / "xml" / "base-gallery.xml"

PARAMS = {
    "titlebar": "Baseline Gallery",
    "thumbnailsPerPage": "15",
    "homepage": "Home",
    "homepageUrl": "https://example.invalid/",
    "background": "#3e674c",
    "content-bgc": "#d8ffd3",
    "listBackground": "#78ca97",
    "navigationColor": "#a7dccf",
    "thumbBorderColor": "#41696d",
    "urlColor": "#519e64",
    "i18nOriginalImage": "Original image",
    "i18nNext": "Next",
    "i18nPrevious": "Previous",
    "i18nCollectionList": "Collections",
}

class LinkParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a" and values.get("href"):
            self.links.append(values["href"])
        if tag == "img":
            self.images.append(values.get("src", ""))

def require(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise RuntimeError(f"Required executable missing: {name}")
    return found

def make_image(index: int, *, unicode_name=False, missing_metadata=False,
               missing_media=False, relative=False, special=False):
    name = "café-雪.jpg" if unicode_name else f"image-{index:03}.jpg"
    if special:
        title = f"Image & <special> \"{index}\""
        description = "Quotes \" & <tag> > apostrophe's"
    else:
        title = name
        description = "" if missing_metadata else f"Fixture image {index}"
    full_name = f"media/{name}" if relative else name
    thumb_name = f"thumbs/thumb_{name}" if relative else f"thumb_{name}"
    if missing_media:
        full_name = f"missing/{name}"
        thumb_name = f"missing/thumb_{name}"
    image = ET.Element("image")
    ET.SubElement(image, "title").text = title
    if not missing_metadata:
        ET.SubElement(image, "description").text = description
        ET.SubElement(image, "date").text = "2026-01-01T12:00:00"
    ET.SubElement(image, "full", {"fileName": full_name, "width": "640", "height": "480"})
    ET.SubElement(image, "thumbnail", {"fileName": thumb_name, "width": "120", "height": "90"})
    return image, [full_name, thumb_name]

def make_collection(name: str, slug: str, count: int, **kwargs):
    node = ET.Element("collection")
    ET.SubElement(node, "name").text = name
    ET.SubElement(node, "fileName").text = slug
    ET.SubElement(node, "comment").text = "Synthetic regression fixture"
    resources = []
    for i in range(1, count + 1):
        image, refs = make_image(i, **kwargs)
        node.append(image)
        resources.extend(refs)
    return node, resources

def scenarios():
    return {
        "empty-gallery": [],
        "single-image": [("One", "one", 1, {})],
        "multiple-images": [("Album", "album", 4, {})],
        "multiple-collections": [("Alpha", "alpha", 2, {}), ("Beta", "beta", 3, {})],
        "large-pagination": [("Large", "large", 76, {})],
        "unicode-filenames": [("Unicode", "unicode", 1, {"unicode_name": True})],
        "special-metadata": [("Special", "special", 1, {"special": True})],
        "missing-metadata": [("No Metadata", "no-metadata", 1, {"missing_metadata": True})],
        "missing-media": [("Missing Media", "missing-media", 1, {"missing_media": True})],
        "relative-media-paths": [("Relative", "relative", 2, {"relative": True})],
    }

def create_case(name, definitions, work):
    case = work / name
    case.mkdir(parents=True)
    root = ET.Element("collections")
    media = set()
    for definition in definitions:
        title, slug, count, options = definition
        collection, refs = make_collection(title, slug, count, **options)
        root.append(collection)
        media.update(refs)
        (case / slug).mkdir(parents=True, exist_ok=True)
        for ref in refs:
            target = case / slug / ref
            target.parent.mkdir(parents=True, exist_ok=True)
            if "missing/" not in ref:
                target.write_bytes(b"synthetic image placeholder")
    (case / "SimpleRounded").mkdir(exist_ok=True)
    xml = case / "gallery.xml"
    ET.ElementTree(root).write(xml, encoding="utf-8", xml_declaration=True)
    return xml, media

def parse_parameters():
    text = DESKTOP.read_text(encoding="utf-8")
    names = re.findall(r"^\[X-HTMLExport Parameter ([^\]]+)\]$", text, re.M)
    expected = {"titlebar", "thumbnailsPerPage", "homepage", "homepageUrl",
                "background", "content-bgc", "listBackground", "navigationColor",
                "thumbBorderColor", "urlColor"}
    if set(names) != expected or len(names) != 10:
        raise AssertionError(f"KIPI parameter declaration mismatch: {names}")
    return names

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="artifacts/baseline-report.json")
    args = parser.parse_args()

    xsltproc = require("xsltproc")
    xmllint = require("xmllint")
    version = subprocess.run([xsltproc, "--version"], text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(version.stdout.strip())
    parse_parameters()
    subprocess.run([xmllint, "--noout", "--nonet", str(XSL)], check=True)

    # Independent EXSLT capability probe: proves the installed libxslt supports
    # exsl:document, not that this theme is currently executable.
    with tempfile.TemporaryDirectory(prefix="simplerounded-exslt-") as tmp:
        tmp_path = Path(tmp)
        probe = tmp_path / "probe.xsl"
        source = tmp_path / "source.xml"
        output = tmp_path / "probe-output.txt"
        probe.write_text('''<xsl:stylesheet version="1.0"
          xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
          xmlns:exsl="http://exslt.org/common"
          extension-element-prefixes="exsl">
          <xsl:template match="/"><root>primary</root>
            <exsl:document href="probe-output.txt" method="text">secondary</exsl:document>
          </xsl:template></xsl:stylesheet>''', encoding="utf-8")
        source.write_text("<source/>", encoding="utf-8")
        subprocess.run([xsltproc, "--nonet", str(probe), str(source)],
                       cwd=tmp, check=True, stdout=subprocess.DEVNULL)
        if not output.exists() or output.read_text(encoding="utf-8") != "secondary":
            raise AssertionError("libxslt exsl:document probe did not create expected file")
        print("PASS: libxslt EXSLT exsl:document capability probe")

    failures = []
    with tempfile.TemporaryDirectory(prefix="simplerounded-fixtures-") as temp:
        work = Path(temp)
        for name, definitions in scenarios().items():
            xml, _ = create_case(name, definitions, work)
            subprocess.run([xmllint, "--noout", "--nonet", str(xml)], check=True)
            outdir = work / (name + "-output")
            outdir.mkdir()
            (outdir / "SimpleRounded").mkdir()
            # Create destination directories that exsl:document expects. This
            # does not create or modify the source stylesheet.
            for _, slug, _, _ in definitions:
                (outdir / slug).mkdir(parents=True, exist_ok=True)
            command = [xsltproc, "--nonet"]
            for key, value in PARAMS.items():
                command += ["--stringparam", key, value]
            command += ["-o", str(outdir / "index.html"), str(XSL), str(xml)]
            started = time.perf_counter()
            result = subprocess.run(command, cwd=outdir, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            elapsed = time.perf_counter() - started
            if result.returncode:
                failures.append({"fixture": name, "exit_code": result.returncode,
                                 "stderr": result.stderr.strip(), "seconds": elapsed})
                print(f"BLOCKED: {name}: xsltproc exit {result.returncode}")
                if result.stderr.strip():
                    print(result.stderr.strip())
                continue
            generated = sorted(p for p in outdir.rglob("*") if p.is_file())
            if not (outdir / "SimpleRounded" / "layout.css").exists():
                raise AssertionError(f"{name}: missing generated layout.css")
            if not (outdir / "index.html").exists():
                raise AssertionError(f"{name}: missing root index.html")
            print(f"PASS: {name}: {len(generated)} files in {elapsed:.4f}s")

    report = {
        "processor": version.stdout.strip(),
        "stylesheet": "SimpleRounded/template.xsl (unmodified)",
        "synthetic_fixture_count": len(scenarios()),
        "exslt_document_probe": "passed",
        "transformation_failures": failures,
        "host_integration": "NOT RUN: no digiKam/KIPI runtime in CI",
        "performance": "not established; transformation must succeed first",
    }
    report_path = ROOT / args.report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Report written: {report_path.relative_to(ROOT)}")
    if failures:
        raise SystemExit(f"{len(failures)} original-theme transformations failed; baseline gate blocked")
    print("PASS: all original-theme synthetic transformations completed")

if __name__ == "__main__":
    main()
