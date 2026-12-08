#!/usr/bin/env python3
"""Execute the original, unmodified SimpleRounded XSLT baseline."""
from __future__ import annotations

import argparse
import html.parser
import json
import re
import shutil
import statistics
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
XSL = ROOT / "SimpleRounded" / "template.xsl"
DESKTOP = ROOT / "SimpleRounded" / "SimpleRounded.desktop"
SEED = ROOT / "tests" / "fixtures" / "xml" / "base-gallery.xml"
IMAGE_FIXTURE = ROOT / "tests" / "fixtures" / "images" / "test-pattern.svg"
REPEATS = 5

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

class DocumentParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.resources = []
        self.image_sources = []
        self.images_without_alt = 0
        self.anchor_text = []
        self._in_anchor = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links.append(attrs.get("href", ""))
            self._in_anchor = True
            self.anchor_text.append("")
        elif tag == "img":
            self.resources.append(attrs.get("src", ""))
            self.image_sources.append(attrs.get("src", ""))
            if "alt" not in attrs:
                self.images_without_alt += 1
        elif tag == "script" and attrs.get("src"):
            self.resources.append(attrs["src"])
        elif tag == "link" and attrs.get("href"):
            self.resources.append(attrs["href"])
    def handle_endtag(self, tag):
        if tag == "a":
            self._in_anchor = False
    def handle_data(self, data):
        if self._in_anchor and self.anchor_text:
            self.anchor_text[-1] += data

def require(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise RuntimeError(f"Required executable missing: {name}")
    return found

def make_image(index: int, *, unicode_name=False, missing_metadata=False,
               missing_media=False, relative=False, special=False):
    name = "café-雪.svg" if unicode_name else f"image-{index:03}.svg"
    title = f'Image & <special> "{index}' if special else name
    description = 'Quotes " & <tag> > apostrophe\'s' if special else (
        "" if missing_metadata else f"Fixture image {index}")
    full_name = f"./{name}" if relative else name
    thumb_name = f"./thumb_{name}" if relative else f"thumb_{name}"
    if missing_media:
        full_name = name
        thumb_name = f"thumb_{name}"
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
    for index in range(1, count + 1):
        image, refs = make_image(index, **kwargs)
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

def parse_parameters():
    desktop = DESKTOP.read_text(encoding="utf-8")
    stylesheet = XSL.read_text(encoding="utf-8")
    names = re.findall(r"^\[X-HTMLExport Parameter ([^\]]+)\]$", desktop, re.M)
    expected = {
        "titlebar": ("string", "Gallery"),
        "thumbnailsPerPage": ("int", "15"),
        "homepage": ("string", ""),
        "homepageUrl": ("string", ""),
        "background": ("color", "#3e674c"),
        "content-bgc": ("color", "#d8ffd3"),
        "listBackground": ("color", "#78ca97"),
        "navigationColor": ("color", "#a7dccf"),
        "thumbBorderColor": ("color", "#41696d"),
        "urlColor": ("color", "#519e64"),
    }
    if set(names) != set(expected) or len(names) != 10:
        raise AssertionError(f"KIPI parameter declaration mismatch: {names}")
    for name, (expected_type, expected_default) in expected.items():
        match = re.search(r"^\[X-HTMLExport Parameter " + re.escape(name) + r"\]([\s\S]*?)(?=^\[|\Z)", desktop, re.M)
        if not match:
            raise AssertionError(f"Missing KIPI parameter section: {name}")
        block = match.group(1)
        type_match = re.search(r"^Type=(.*)$", block, re.M)
        default_match = re.search(r"^Default=(.*)$", block, re.M)
        actual_type = type_match.group(1).strip() if type_match else None
        actual_default = default_match.group(1).strip() if default_match else None
        if (actual_type, actual_default) != (expected_type, expected_default):
            raise AssertionError(f"{name}: expected {(expected_type, expected_default)}, got {(actual_type, actual_default)}")
    if not re.search(r"^Min=1$", desktop, re.M) or not re.search(r"^Max=75$", desktop, re.M):
        raise AssertionError("thumbnailsPerPage range must remain 1..75")
    for localization in ("i18nOriginalImage", "i18nNext", "i18nPrevious", "i18nCollectionList"):
        if "$" + localization not in stylesheet:
            raise AssertionError(f"Missing localization parameter use: {localization}")
    return names

def expected_for(definitions):
    expected = {"collections": [], "image_pages": [], "missing_resources": []}
    for _, slug, count, options in definitions:
        expected["collections"].append(slug)
        for index in range(1, count + 1):
            _, refs = make_image(index, **options)
            expected["image_pages"].append(f"{slug}/{refs[0]}.html")
            if options.get("missing_media"):
                expected["missing_resources"].extend([f"{slug}/{refs[0]}", f"{slug}/{refs[1]}"])
    return expected

def create_fixture(xml_path: Path, definitions):
    root = ET.Element("collections")
    expected = {"collections": [], "image_pages": [], "missing_resources": []}
    for name, slug, count, options in definitions:
        collection, refs = make_collection(name, slug, count, **options)
        root.append(collection)
        expected["collections"].append(slug)
        for image in collection.findall("image"):
            full = image.find("full").get("fileName")
            expected["image_pages"].append(f"{slug}/{full}.html")
            if options.get("missing_media"):
                expected["missing_resources"].extend([f"{slug}/{full}", f"{slug}/{image.find('thumbnail').get('fileName')}"])
    ET.ElementTree(root).write(xml_path, encoding="utf-8", xml_declaration=True)
    return expected

def prepare_output(outdir: Path, definitions):
    (outdir / "SimpleRounded").mkdir(parents=True)
    shutil.copy2(ROOT / "SimpleRounded" / "niftyCorners.css", outdir / "SimpleRounded" / "niftyCorners.css")
    shutil.copy2(ROOT / "SimpleRounded" / "niftycube.js", outdir / "SimpleRounded" / "niftycube.js")
    for name, slug, count, options in definitions:
        (outdir / slug).mkdir(parents=True, exist_ok=True)
        for index in range(1, count + 1):
            image, refs = make_image(index, **options)
            for ref in refs:
                target = outdir / slug / ref
                if options.get("missing_media"):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(IMAGE_FIXTURE, target)

def run_transform(xsltproc, xml, outdir, params, memory_file):
    command = [xsltproc, "--nonet"]
    for key, value in params.items():
        command += ["--stringparam", key, value]
    command += ["-o", str(outdir / "index.html"), str(XSL), str(xml)]
    timed = ["/usr/bin/time", "-f", "%M", "-o", str(memory_file), "--"] + command
    started = time.perf_counter()
    result = subprocess.run(timed, cwd=outdir, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    elapsed = time.perf_counter() - started
    peak_kib = int(memory_file.read_text().strip()) if memory_file.exists() and memory_file.read_text().strip() else None
    return result, elapsed, peak_kib

def local_path(page: Path, value: str):
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("#"):
        return None
    return (page.parent / parsed.path).resolve()

def inspect_output(outdir: Path, definitions, expected):
    files = sorted(path for path in outdir.rglob("*") if path.is_file())
    required = [outdir / "index.html", outdir / "SimpleRounded" / "layout.css",
                outdir / "SimpleRounded" / "niftyCorners.css",
                outdir / "SimpleRounded" / "niftycube.js"]
    for path in required:
        if not path.is_file():
            raise AssertionError(f"missing required generated/resource file: {path.relative_to(outdir)}")

    total_images = sum(item[2] for item in definitions)
    if len(definitions) == 1:
        expected_pages = expected["image_pages"]
        for relative in expected_pages:
            if not (outdir / relative).is_file():
                raise AssertionError(f"missing image page: {relative}")
        if total_images > 15:
            page_count = (total_images + 14) // 15
            for page_number in range(2, page_count + 1):
                if not (outdir / f"{definitions[0][1]}Page{page_number}.html").is_file():
                    raise AssertionError(f"missing pagination output: {definitions[0][1]}Page{page_number}.html")
    else:
        for slug in expected["collections"]:
            if not (outdir / slug / "index.html").is_file():
                raise AssertionError(f"missing collection overview: {slug}/index.html")
        for relative in expected["image_pages"]:
            if not (outdir / relative).is_file():
                raise AssertionError(f"missing image page: {relative}")

    checked_pages = 0
    images_without_alt = 0
    tidy_errors = []
    broken_local_references = []
    for page in [p for p in files if p.suffix.lower() in {".html", ".htm"}]:
        parser = DocumentParser()
        parser.feed(page.read_text(encoding="utf-8"))
        tidy_result = subprocess.run(["tidy", "-quiet", "-errors", "-xml", str(page)],
                                     text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if tidy_result.returncode >= 2:
            tidy_errors.append({"page": str(page.relative_to(outdir)), "stderr": tidy_result.stderr.strip()})
        checked_pages += 1
        images_without_alt += parser.images_without_alt
        for value in parser.links + parser.resources:
            target = local_path(page, value)
            if target and not target.is_file():
                relative = str(target.relative_to(outdir.resolve())) if target.is_relative_to(outdir.resolve()) else str(target)
                if relative not in expected["missing_resources"]:
                    broken_local_references.append((str(page.relative_to(outdir)), value, relative))
    css_text = (outdir / "SimpleRounded" / "layout.css").read_text(encoding="utf-8")
    try:
        import tinycss2
    except ImportError as exc:
        raise RuntimeError("python3-tinycss2 is required for generated CSS validation") from exc
    css_tokens = tinycss2.parse_stylesheet(css_text, skip_whitespace=True, skip_comments=True)
    css_errors = [token for token in css_tokens if token.type == "error"]
    if css_errors:
        raise AssertionError(f"generated CSS parse errors: {css_errors}")
    if tidy_errors:
        raise AssertionError(f"generated XHTML parse errors: {tidy_errors[:5]}")
    if broken_local_references:
        raise AssertionError(f"broken local references: {broken_local_references[:8]}")
    if images_without_alt:
        raise AssertionError(f"{images_without_alt} generated image elements lack alt attributes")
    return {
        "generated_file_count": len(files),
        "html_file_count": sum(p.suffix.lower() in {".html", ".htm"} for p in files),
        "html_bytes": sum(p.stat().st_size for p in files if p.suffix.lower() in {".html", ".htm"}),
        "generated_css_bytes": (outdir / "SimpleRounded" / "layout.css").stat().st_size,
        "javascript_bytes": (outdir / "SimpleRounded" / "niftycube.js").stat().st_size,
        "checked_html_pages": checked_pages,
        "images_without_alt": images_without_alt,
        "generated_css_parse_errors": 0,
        "tidy_xhtml_errors": len(tidy_errors),
        "broken_local_references": 0,
    }

def is_known_empty_gallery_defect(fixture: str, issue: str) -> bool:
    """Only classify the independently documented empty-gallery defect as XFAIL."""
    return (
        fixture == "empty-gallery"
        and "broken local references:" in issue
        and "CollectionsPage2.html" in issue
    )


def inspect_empty_gallery(outdir: Path, iteration: int) -> dict:
    """Assert the empty-gallery output contract and expose known baseline defects."""
    index = outdir / "index.html"
    if not index.is_file():
        raise AssertionError("empty-gallery root index.html was not generated")
    html = index.read_text(encoding="utf-8")
    parser = DocumentParser()
    parser.feed(html)
    empty_state = bool(re.search(
        r"no collections|no images|gallery is empty|empty gallery|nothing to display",
        re.sub(r"<[^>]+>", " ", html),
        re.I,
    ))
    dangling_links = []
    for href in parser.links:
        target = local_path(index, href)
        if target and not target.is_file():
            dangling_links.append(href)
    missing_thumbnails = []
    for src in parser.image_sources:
        target = local_path(index, src)
        if target and not target.is_file():
            missing_thumbnails.append(src)
    expected_files = {
        "index.html",
        "SimpleRounded/layout.css",
        "SimpleRounded/niftyCorners.css",
        "SimpleRounded/niftycube.js",
    }
    actual_files = {
        str(p.relative_to(outdir))
        for p in outdir.rglob("*")
        if p.is_file()
    }
    unexpected_files = sorted(actual_files - expected_files)
    unexpected_dangling = [href for href in dangling_links if href != "CollectionsPage2.html"]
    if missing_thumbnails:
        raise AssertionError(f"empty-gallery generated invalid thumbnail references: {missing_thumbnails}")
    if unexpected_files:
        raise AssertionError(f"empty-gallery generated unexpected output files: {unexpected_files}")
    if unexpected_dangling:
        raise AssertionError(f"empty-gallery generated unexpected dangling links: {unexpected_dangling}")
    expected_contract_failures = []
    if not empty_state:
        expected_contract_failures.append("EMPTY_STATE_MISSING")
    if "CollectionsPage2.html" in dangling_links:
        expected_contract_failures.append("DANGLING_COLLECTIONSPAGE2_LINK")
    return {
        "iteration": iteration,
        "index_generated": True,
        "appropriate_empty_state_present": empty_state,
        "empty_state_status": "PASS" if empty_state else "XFAIL_KNOWN_BASELINE_DEFECT",
        "dangling_navigation_links": dangling_links,
        "dangling_navigation_status": "XFAIL_KNOWN_BASELINE_DEFECT" if "CollectionsPage2.html" in dangling_links else "PASS",
        "invalid_thumbnail_references": missing_thumbnails,
        "invalid_thumbnail_references_status": "PASS",
        "unexpected_output_files": unexpected_files,
        "unexpected_output_files_status": "PASS",
        "expected_contract_failures": expected_contract_failures,
        "actual_output_files": sorted(actual_files),
    }


def exslt_probe(xsltproc, tmp):
    probe = tmp / "probe.xsl"
    source = tmp / "source.xml"
    output = tmp / "probe-output.txt"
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
        raise AssertionError("libxslt exsl:document probe failed")
    return True

def contrast_ratio(foreground, background):
    def linear(value):
        value = int(value, 16) / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    def luminance(color):
        channels = [linear(color[index:index+2]) for index in (1, 3, 5)]
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]
    a, b = sorted([luminance(foreground), luminance(background)], reverse=True)
    return (a + 0.05) / (b + 0.05)


def security_probes(xsltproc, work):
    findings = {}

    # EXSLT output path escape probe. All writes remain inside this temporary
    # directory; the probe detects whether output escapes the chosen gallery root.
    traversal_xml = work / "traversal.xml"
    traversal_defs = [("Traversal", "../outside", 1, {})]
    create_fixture(traversal_xml, traversal_defs)
    traversal_out = work / "traversal-output"
    traversal_out.mkdir()
    (work / "outside").mkdir()
    prepare_output(traversal_out, traversal_defs)
    result, _, _ = run_transform(xsltproc, traversal_xml, traversal_out, PARAMS, work / "traversal.rss")
    escaped = (work / "outside" / "image-001.svg.html").is_file()
    findings["path_traversal"] = "CONFIRMED: collection fileName ../outside caused exsl:document to write outside the gallery output root" if result.returncode == 0 and escaped else "not reproduced by controlled traversal probe"

    # URL scheme injection probe using the original unmodified stylesheet.
    url_xml = work / "unsafe-url.xml"
    url_defs = [("URL Probe", "url-probe", 1, {})]
    create_fixture(url_xml, url_defs)
    url_out = work / "unsafe-url-output"
    url_out.mkdir()
    prepare_output(url_out, url_defs)
    unsafe_params = dict(PARAMS)
    unsafe_params["homepageUrl"] = "javascript:alert(1)"
    result, _, _ = run_transform(xsltproc, url_xml, url_out, unsafe_params, work / "unsafe-url.rss")
    unsafe_html = (url_out / "index.html").read_text(encoding="utf-8") if result.returncode == 0 else ""
    findings["unsafe_url_scheme"] = "CONFIRMED: javascript: homepageUrl is emitted into an href" if 'href="javascript:alert(1)"' in unsafe_html else "not reproduced by controlled URL-scheme probe"

    # Local external-entity probe uses a temporary canary file, never a user file.
    canary = work / "xxe-canary.txt"
    canary.write_text("LOCAL-XXE-CANARY-7f19", encoding="utf-8")
    xxe_xml = work / "xxe.xml"
    xxe_xml.write_text(
        '<?xml version="1.0"?>\n'
        f'<!DOCTYPE collections [<!ENTITY local SYSTEM "{canary.as_uri()}"> ]>\n'
        '<collections><collection><name>&local;</name><fileName>xxe</fileName>'
        '<image><title>x.jpg</title><description>test</description>'
        '<full fileName="x.jpg" width="10" height="10"/>'
        '<thumbnail fileName="thumb_x.jpg" width="10" height="10"/>'
        '</image></collection></collections>', encoding="utf-8")
    xxe_out = work / "xxe-output"
    xxe_out.mkdir()
    prepare_output(xxe_out, [("XXE", "xxe", 1, {})])
    result, _, _ = run_transform(xsltproc, xxe_xml, xxe_out, PARAMS, work / "xxe.rss")
    xxe_html = (xxe_out / "index.html").read_text(encoding="utf-8", errors="replace") if result.returncode == 0 else ""
    findings["local_external_entity"] = "CONFIRMED: local external entity content reached generated HTML" if "LOCAL-XXE-CANARY-7f19" in xxe_html else "not reproduced with this libxslt invocation"

    # Output overwrite behavior is checked only against a disposable sentinel.
    overwrite_xml = work / "overwrite.xml"
    overwrite_defs = [("Overwrite", "overwrite", 1, {})]
    create_fixture(overwrite_xml, overwrite_defs)
    overwrite_out = work / "overwrite-output"
    overwrite_out.mkdir()
    prepare_output(overwrite_out, overwrite_defs)
    css = overwrite_out / "SimpleRounded" / "layout.css"
    css.write_text("SENTINEL-ORIGINAL-CONTENT", encoding="utf-8")
    result, _, _ = run_transform(xsltproc, overwrite_xml, overwrite_out, PARAMS, work / "overwrite.rss")
    findings["existing_output_overwrite"] = "CONFIRMED: exsl:document replaced the pre-existing layout.css sentinel" if result.returncode == 0 and "SENTINEL-ORIGINAL-CONTENT" not in css.read_text(encoding="utf-8") else "not reproduced"
    return findings

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="artifacts/baseline-report.json")
    args = parser.parse_args()
    xsltproc = require("xsltproc")
    xmllint = require("xmllint")
    require("tidy")
    require("python3")
    if not Path("/usr/bin/time").is_file():
        raise RuntimeError("GNU /usr/bin/time is required for peak RSS measurements")

    version = subprocess.run([xsltproc, "--version"], text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
    print(version.stdout.strip())
    parameters = parse_parameters()
    subprocess.run([xmllint, "--noout", "--nonet", str(XSL)], check=True)
    with tempfile.TemporaryDirectory(prefix="simplerounded-baseline-") as temp:
        work = Path(temp)
        exslt_probe(xsltproc, work)
        print("PASS: independent libxslt EXSLT exsl:document probe")

        case_metrics = {}
        samples_time, samples_memory = [], []
        successful_runs = 0
        failed_runs = []
        assertion_failures = []
        expected_failures = []
        unexpected_assertion_failures = []
        empty_gallery_runs = []
        for name, definitions in scenarios().items():
            xml = ROOT / "tests" / "fixtures" / "xml" / f"{name}.xml"
            if not xml.is_file():
                raise FileNotFoundError(f"checked-in fixture missing: {xml.relative_to(ROOT)}")
            expected = expected_for(definitions)
            subprocess.run([xmllint, "--noout", "--nonet", str(xml)], check=True)
            runs = []
            for iteration in range(1, REPEATS + 1):
                outdir = work / f"{name}-run-{iteration}"
                outdir.mkdir()
                prepare_output(outdir, definitions)
                memory_file = work / f"{name}-{iteration}.rss"
                result, elapsed, peak_kib = run_transform(xsltproc, xml, outdir, PARAMS, memory_file)
                if result.returncode:
                    failed_runs.append({"fixture": name, "iteration": iteration,
                                        "exit_code": result.returncode,
                                        "stderr": result.stderr.strip()})
                    raise RuntimeError(f"Original XSLT failed for {name} run {iteration}: {result.stderr.strip()}")
                assertion_status = "PASS"
                try:
                    metrics = inspect_output(outdir, definitions, expected)
                except AssertionError as exc:
                    failure = {"fixture": name, "iteration": iteration, "issue": str(exc)}
                    assertion_failures.append(failure)
                    if is_known_empty_gallery_defect(name, str(exc)):
                        expected_failures.append(failure)
                        assertion_status = "XFAIL"
                        print(f"XFAIL (documented upstream defect): {name} run {iteration}: {exc}")
                    else:
                        unexpected_assertion_failures.append(failure)
                        assertion_status = "FAIL"
                        print(f"FAIL: {name} run {iteration}: {exc}")
                    generated = [p for p in outdir.rglob("*") if p.is_file()]
                    metrics = {
                        "generated_file_count": len(generated),
                        "html_file_count": sum(p.suffix.lower() in {".html", ".htm"} for p in generated),
                        "html_bytes": sum(p.stat().st_size for p in generated if p.suffix.lower() in {".html", ".htm"}),
                        "generated_css_bytes": (outdir / "SimpleRounded" / "layout.css").stat().st_size if (outdir / "SimpleRounded" / "layout.css").exists() else 0,
                        "javascript_bytes": (outdir / "SimpleRounded" / "niftycube.js").stat().st_size if (outdir / "SimpleRounded" / "niftycube.js").exists() else 0,
                        "checked_html_pages": 0,
                        "broken_local_references": None,
                    }
                if name == "empty-gallery":
                    empty_result = inspect_empty_gallery(outdir, iteration)
                    empty_gallery_runs.append(empty_result)
                    for contract_failure in empty_result["expected_contract_failures"]:
                        print(f"XFAIL (documented upstream empty-gallery defect): run {iteration}: {contract_failure}")
                metrics["seconds"] = elapsed
                metrics["peak_rss_kib"] = peak_kib
                metrics["assertion_status"] = assertion_status
                runs.append(metrics)
                samples_time.append(elapsed)
                if peak_kib is not None:
                    samples_memory.append(peak_kib)
                successful_runs += 1
            case_metrics[name] = {
                "repeats": REPEATS,
                "run_samples": runs,
                "assertion_statuses": [r["assertion_status"] for r in runs],
                "median_seconds": statistics.median(r["seconds"] for r in runs),
                "median_peak_rss_kib": statistics.median(r["peak_rss_kib"] for r in runs if r["peak_rss_kib"] is not None),
                "generated_files": runs[-1]["generated_file_count"],
                "html_files": runs[-1]["html_file_count"],
                "html_bytes": runs[-1]["html_bytes"],
                "generated_css_bytes": runs[-1]["generated_css_bytes"],
                "javascript_bytes": runs[-1]["javascript_bytes"],
                "checked_html_pages": runs[-1]["checked_html_pages"],
                "broken_local_references": runs[-1]["broken_local_references"],
            }
            fixture_label = "XFAIL (known upstream defect)" if (
                any(status == "XFAIL" for status in case_metrics[name]["assertion_statuses"])
                or (name == "empty-gallery" and any(item["expected_contract_failures"] for item in empty_gallery_runs))
            ) else "PASS"
            print(f"{fixture_label}: {name}: transformations={REPEATS}/{REPEATS} successful; "
                  f"assertions={case_metrics[name]['assertion_statuses']}; "
                  f"median={case_metrics[name]['median_seconds']:.5f}s; "
                  f"files={case_metrics[name]['generated_files']}")

        # Confirm metadata is escaped by the XML serializer: the hostile text
        # remains text and does not become a new executable element.
        special_page = work / "special-metadata-run-1" / "special" / "image-001.svg.html"
        rendered = special_page.read_text(encoding="utf-8")
        if "<tag>" in rendered or "<special>" in rendered:
            raise AssertionError("metadata markup was emitted as raw HTML")
        print("PASS: special metadata is escaped in generated XHTML")

        security_results = security_probes(xsltproc, work)
        for check, result in security_results.items():
            print(f"SECURITY: {check}: {result}")

        report = {
            "processor": version.stdout.strip(),
            "stylesheet": "SimpleRounded/template.xsl (unmodified upstream baseline)",
            "source_parameter_names": parameters,
            "exslt_document_probe": "passed",
            "fixture_provenance": "synthetic, based on upstream gh-pages/gallery.xml element structure; not captured from digiKam/KIPI",
            "fixture_scenarios": list(scenarios()),
            "repeats_per_fixture": REPEATS,
            "successful_transformations": successful_runs,
            "failed_transformations": failed_runs,
            "output_assertion_failures": assertion_failures,
            "expected_output_assertion_failures": expected_failures,
            "unexpected_output_assertion_failures": unexpected_assertion_failures,
            "output_assertion_passes": successful_runs - len(assertion_failures),
            "output_assertion_success_rate": (successful_runs - len(assertion_failures)) / (len(scenarios()) * REPEATS),
            "baseline_suite_status": "PASS_WITH_KNOWN_DEFECT" if not unexpected_assertion_failures and not failed_runs else "FAIL",
            "empty_gallery_regression": {
                "classification": "KNOWN_PRE_EXISTING_UPSTREAM_DEFECT",
                "root_cause": "numberOfListPages is 0 for zero collections; collectionListPage renders pagination whenever numberOfListPages != 1, so it emits CollectionsPage2.html even though the recursive page-generation condition is false.",
                "runs": empty_gallery_runs,
                "regression_subchecks": {
                    "index_generated": "PASS" if all(item["index_generated"] for item in empty_gallery_runs) else "FAIL",
                    "appropriate_empty_state": "XFAIL_KNOWN_BASELINE_DEFECT" if all(not item["appropriate_empty_state_present"] for item in empty_gallery_runs) else "MIXED",
                    "no_dangling_navigation": "XFAIL_KNOWN_BASELINE_DEFECT" if all("CollectionsPage2.html" in item["dangling_navigation_links"] for item in empty_gallery_runs) else "MIXED",
                    "no_invalid_thumbnail_references": "PASS" if all(not item["invalid_thumbnail_references"] for item in empty_gallery_runs) else "FAIL",
                    "no_unexpected_output_files": "PASS" if all(not item["unexpected_output_files"] for item in empty_gallery_runs) else "FAIL",
                },
                "all_indexes_generated": all(item["index_generated"] for item in empty_gallery_runs),
                "empty_state_present_in_all_runs": all(item["appropriate_empty_state_present"] for item in empty_gallery_runs),
                "dangling_navigation_present_in_all_runs": all("CollectionsPage2.html" in item["dangling_navigation_links"] for item in empty_gallery_runs),
                "no_invalid_thumbnail_references_in_all_runs": all(not item["invalid_thumbnail_references"] for item in empty_gallery_runs),
                "no_unexpected_output_files_in_all_runs": all(not item["unexpected_output_files"] for item in empty_gallery_runs),
            },
            "transformation_success_rate": successful_runs / (len(scenarios()) * REPEATS),
            "overall_median_seconds": statistics.median(samples_time),
            "overall_median_peak_rss_kib": statistics.median(samples_memory) if samples_memory else None,
            "per_fixture": case_metrics,
            "accessibility_automated": {
                "generated_img_alt_attributes": "all present in tested pages",
                "keyboard_and_screen_reader": "not tested; browser/AT environment not installed",
                "color_contrast_url_on_navigation": contrast_ratio(PARAMS["urlColor"], PARAMS["navigationColor"]),
                "wcag_aa_normal_text_threshold": 4.5,
                "contrast_pass": contrast_ratio(PARAMS["urlColor"], PARAMS["navigationColor"]) >= 4.5,
                "responsive_behavior": "not browser-tested; source CSS uses fixed widths/floats",
            },
            "security": {
                "metadata_markup": "escaped; synthetic test passed",
                **security_results,
                "external_network_access": "xsltproc invoked with --nonet; network denial not separately penetration-tested",
            },
            "host_integration": "NOT RUN: digiKam/KIPI host runtime unavailable on this runner",
            "performance_conditions": {
                "runner": "GitHub Actions ubuntu-24.04",
                "processor_build": version.stdout.strip(),
                "repeats": REPEATS,
                "measurements": "GNU time peak RSS; Python perf_counter wall time; output byte/file counts",
            },
        }
        report_path = ROOT / args.report
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Report written: {report_path.relative_to(ROOT)}")
        print("BASELINE_REPORT_JSON_BEGIN")
        print(json.dumps(report, indent=2))
        print("BASELINE_REPORT_JSON_END")
        print(f"TRANSFORMATIONS: {successful_runs} successful; "
              f"median {statistics.median(samples_time):.5f}s; "
              f"median peak RSS {statistics.median(samples_memory):.0f} KiB")
        if unexpected_assertion_failures or failed_runs:
            raise SystemExit(
                f"BASELINE GATE FAILED: {len(unexpected_assertion_failures)} unexpected output assertions; "
                f"{len(failed_runs)} transformation failures; {len(expected_failures)} expected known-defect failures"
            )
        if expected_failures:
            print(
                f"BASELINE SUITE PASSED WITH KNOWN DEFECT: {len(expected_failures)} expected failures; "
                f"{len(unexpected_assertion_failures)} unexpected failures"
            )
        else:
            print("PASS: all original-theme transformations and output assertions completed")

if __name__ == "__main__":
    main()
