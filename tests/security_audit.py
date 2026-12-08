#!/usr/bin/env python3
"""Controlled security probes for the unmodified SimpleRounded XSLT baseline."""
from __future__ import annotations

import argparse
import http.server
import json
import os
import resource
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import run_baseline as baseline  # noqa: E402

XSL = ROOT / "SimpleRounded" / "template.xsl"
PARAMS = dict(baseline.PARAMS)
PARAMS["homepage"] = "Home"

class ProbeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.scripts = []
        self._script = False
        self.images_with_onerror = []
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script":
            self._script = True
            self.scripts.append("")
        if tag == "img" and "onerror" in attrs:
            self.images_with_onerror.append(attrs.get("onerror"))
        if tag == "a":
            self.hrefs.append(attrs.get("href", ""))
    def handle_endtag(self, tag):
        if tag == "script":
            self._script = False
    def handle_data(self, data):
        if self._script and self.scripts:
            self.scripts[-1] += data
        self.text.append(data)

def write_gallery(path: Path, filename: str, *, name="Probe", description="Synthetic test", count=1):
    root = ET.Element("collections")
    collection = ET.SubElement(root, "collection")
    ET.SubElement(collection, "name").text = name
    ET.SubElement(collection, "fileName").text = filename
    ET.SubElement(collection, "comment").text = "Controlled security probe"
    for index in range(1, count + 1):
        image = ET.SubElement(collection, "image")
        ET.SubElement(image, "title").text = f"probe-{index:05}.svg"
        ET.SubElement(image, "description").text = description
        ET.SubElement(image, "full", {"fileName": f"probe-{index:05}.svg", "width": "16", "height": "16"})
        ET.SubElement(image, "thumbnail", {"fileName": f"thumb-probe-{index:05}.svg", "width": "16", "height": "16"})
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)

def run_xslt(xml: Path, outdir: Path, *, params=None, nonet=True, timeout=30, limits=False, extra_args=()):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "SimpleRounded").mkdir(exist_ok=True)
    selected = dict(PARAMS if params is None else params)
    command = [shutil.which("xsltproc") or "xsltproc"]
    if nonet:
        command.append("--nonet")
    command.extend(extra_args)
    for key, value in selected.items():
        command += ["--stringparam", key, str(value)]
    command += ["-o", str(outdir / "index.html"), str(XSL), str(xml)]
    def set_limits():
        if limits:
            resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
            resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    memory_file = outdir.parent / f"{outdir.name}.rss"
    timed_command = command
    if limits:
        timed_command = ["/usr/bin/time", "-f", "%M", "-o", str(memory_file), "--"] + command
    start = time.perf_counter()
    try:
        result = subprocess.run(timed_command, cwd=outdir, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=timeout, preexec_fn=set_limits if limits else None)
        peak_rss = int(memory_file.read_text(encoding="utf-8").strip()) if memory_file.exists() and memory_file.read_text(encoding="utf-8").strip() else None
        return {
            "returncode": result.returncode,
            "seconds": round(time.perf_counter() - start, 5),
            "peak_rss_kib": peak_rss,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-3000:],
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "returncode": None,
            "seconds": round(time.perf_counter() - start, 5),
            "stdout": str(exc.stdout or "")[-2000:],
            "stderr": str(exc.stderr or "")[-3000:],
            "timed_out": True,
        }

def make_outdir(path: Path, slug: str, count=1):
    path.mkdir(parents=True, exist_ok=True)
    (path / "SimpleRounded").mkdir(exist_ok=True)
    (path / slug).mkdir(parents=True, exist_ok=True)

def generated_html_text(outdir: Path):
    pieces = []
    for page in outdir.rglob("*.html"):
        try:
            pieces.append(page.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    return "\n".join(pieces)

class CanaryHandler(http.server.BaseHTTPRequestHandler):
    hits = 0
    def do_GET(self):
        type(self).hits += 1
        body = b"<!ENTITY networkMarker 'NETWORK-ENTITY-CANARY-9a72'>"
        self.send_response(200)
        self.send_header("Content-Type", "application/xml")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *_args):
        pass

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="artifacts/security-report.json")
    args = parser.parse_args()
    xsltproc = shutil.which("xsltproc")
    if not xsltproc:
        raise SystemExit("xsltproc is required")
    report = {
        "stylesheet": "SimpleRounded/template.xsl; original blob preserved",
        "test_safety": "All write targets and canary files are scoped to TemporaryDirectory roots",
        "confirmed_findings": [],
        "probes": {},
        "limitations": [],
        "dependency_inventory": {},
    }

    with tempfile.TemporaryDirectory(prefix="simplerounded-security-") as temp:
        work = Path(temp)

        # XML external general entity: --nonet must not be mistaken for a local-file sandbox.
        canary = work / "local-entity.txt"
        canary.write_text("LOCAL-GENERAL-ENTITY-CANARY-18b6", encoding="utf-8")
        xml = work / "local-general-entity.xml"
        xml.write_text(
            f'<?xml version="1.0"?>\n<!DOCTYPE collections [<!ENTITY local SYSTEM "{canary.as_uri()}">]>\n'
            '<collections><collection><name>&local;</name><fileName>local-xxe</fileName></collection></collections>',
            encoding="utf-8")
        out = work / "local-general-output"
        make_outdir(out, "local-xxe")
        result = run_xslt(xml, out, nonet=True)
        expanded = "LOCAL-GENERAL-ENTITY-CANARY-18b6" in generated_html_text(out)
        local_novalid_out = work / "local-general-novalid-output"
        make_outdir(local_novalid_out, "local-xxe")
        local_novalid_result = run_xslt(xml, local_novalid_out, nonet=True, extra_args=("--novalid",))
        local_novalid_expanded = "LOCAL-GENERAL-ENTITY-CANARY-18b6" in generated_html_text(local_novalid_out)
        report["probes"]["external_general_entity_local_file"] = {
            "status": "CONFIRMED" if expanded else "NOT_REPRODUCED",
            "xsltproc_nonet": result,
            "local_canary_expanded_into_output": expanded,
            "novalid_result": local_novalid_result,
            "novalid_suppressed_external_general_entity": not local_novalid_expanded,
            "novalid_output_expanded_entity": local_novalid_expanded,
        }
        if expanded:
            report["confirmed_findings"].append({"id":"SEC-01","finding":"Local external general entity expansion (XXE)","severity":"High","mitigation_tested":"--nonet did not block local file entities","remediation_phase":8})

        # External parameter entity using a disposable DTD and nested entity declarations.
        declarations = work / "declarations.ent"
        declarations.write_text('<!ENTITY parameterMarker "PARAMETER-ENTITY-CANARY-65d1">', encoding="utf-8")
        dtd = work / "probe.dtd"
        dtd.write_text(f'<!ENTITY % nested SYSTEM "{declarations.as_uri()}">%nested;', encoding="utf-8")
        parameter_xml = work / "external-parameter-entity.xml"
        parameter_xml.write_text(
            f'<?xml version="1.0"?>\n<!DOCTYPE collections SYSTEM "{dtd.as_uri()}">\n'
            '<collections><collection><name>&parameterMarker;</name><fileName>parameter-xxe</fileName></collection></collections>',
            encoding="utf-8")
        parameter_out = work / "parameter-entity-output"
        make_outdir(parameter_out, "parameter-xxe")
        parameter_result = run_xslt(parameter_xml, parameter_out, nonet=True)
        parameter_expanded = "PARAMETER-ENTITY-CANARY-65d1" in generated_html_text(parameter_out)
        novalid_out = work / "parameter-entity-novalid-output"
        make_outdir(novalid_out, "parameter-xxe")
        novalid_result = run_xslt(parameter_xml, novalid_out, nonet=True, extra_args=("--novalid",))
        novalid_expanded = "PARAMETER-ENTITY-CANARY-65d1" in generated_html_text(novalid_out)
        report["probes"]["external_parameter_entity_local_dtd"] = {
            "status": "CONFIRMED" if parameter_expanded else "NOT_REPRODUCED",
            "xsltproc_nonet": parameter_result,
            "parameter_entity_expanded": parameter_expanded,
            "novalid_result": novalid_result,
            "novalid_suppressed_external_parameter_entity": not novalid_expanded,
            "novalid_output_expanded_entity": novalid_expanded,
        }
        if parameter_expanded:
            report["confirmed_findings"].append({"id":"SEC-02","finding":"External parameter entity loading from local DTD","severity":"High","mitigation_tested":"--nonet did not block local external DTD/entity loading","remediation_phase":8})

        # Loopback HTTP entity: test network fetch without --nonet, then verify --nonet blocks it.
        server = http.server.HTTPServer(("127.0.0.1", 0), CanaryHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            entity_url = f"http://127.0.0.1:{server.server_port}/entity.dtd"
            net_xml = work / "network-entity.xml"
            net_xml.write_text(
                f'<?xml version="1.0"?>\n<!DOCTYPE collections [<!ENTITY % remote SYSTEM "{entity_url}">%remote;]>\n'
                '<collections><collection><name>&networkMarker;</name><fileName>network-xxe</fileName></collection></collections>',
                encoding="utf-8")
            network_out = work / "network-output"
            make_outdir(network_out, "network-xxe")
            CanaryHandler.hits = 0
            network_result = run_xslt(net_xml, network_out, nonet=False)
            network_expanded = "NETWORK-ENTITY-CANARY-9a72" in generated_html_text(network_out)
            network_hits = CanaryHandler.hits

            blocked_out = work / "network-blocked-output"
            make_outdir(blocked_out, "network-xxe")
            CanaryHandler.hits = 0
            blocked_result = run_xslt(net_xml, blocked_out, nonet=True)
            blocked_hits = CanaryHandler.hits
            report["probes"]["external_network_entity_loopback"] = {
                "status": "CONFIRMED" if network_expanded and network_hits > 0 else "NOT_REPRODUCED",
                "without_nonet": network_result,
                "without_nonet_http_requests": network_hits,
                "with_nonet": blocked_result,
                "with_nonet_http_requests": blocked_hits,
                "network_canary_expanded": network_expanded,
                "safety_boundary": "Loopback HTTP only; no public network target used",
            }
            if network_expanded and network_hits:
                report["confirmed_findings"].append({"id":"SEC-03","finding":"External network entity loading without network restrictions","severity":"High","mitigation_tested":"xsltproc --nonet blocked the loopback HTTP request when verified by zero server hits","remediation_phase":8})
            report["probes"]["parser_hardening_options"] = {
                "review": "The baseline CLI uses --nonet; this blocks network retrieval but does not block local external general entities or local parameter DTDs. A hardened host must disable external entities and external DTD loading at the parser boundary; deny network and filesystem access as defense in depth."
            }
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

        # EXSLT path traversal from collection fileName. Writes remain inside the TemporaryDirectory.
        traversal_xml = work / "traversal.xml"
        baseline.create_fixture(traversal_xml, [("Traversal", "../outside", 1, {})])
        traversal_root = work / "traversal-output"
        make_outdir(traversal_root, "../outside")
        traversal_result = run_xslt(traversal_xml, traversal_root)
        escaped_file = work / "outside" / "image-001.svg.html"
        escaped = escaped_file.is_file()
        report["probes"]["relative_path_traversal"] = {
            "status": "CONFIRMED" if escaped else "NOT_REPRODUCED",
            "result": traversal_result,
            "wrote_outside_gallery_root": escaped,
            "destination_within_disposable_test_root": escaped_file.is_relative_to(work),
        }
        if escaped:
            report["confirmed_findings"].append({"id":"SEC-04","finding":"EXSLT relative output path traversal","severity":"High","mitigation_tested":"--nowrite is tested separately as an XSLT output-write restriction","remediation_phase":8})

        # Test libxslt's --nowrite XSLT security restriction against a fresh secondary destination.
        nowrite_xml = work / "traversal-nowrite.xml"
        baseline.create_fixture(nowrite_xml, [("Traversal", "../outside-nowrite", 1, {})])
        nowrite_dir = work / "outside-nowrite"
        nowrite_dir.mkdir()
        nowrite_root = work / "traversal-nowrite-output"
        make_outdir(nowrite_root, "../outside-nowrite")
        nowrite_result = run_xslt(nowrite_xml, nowrite_root, extra_args=("--nowrite",))
        nowrite_secondary = nowrite_dir / "image-001.svg.html"
        report["probes"]["xsltproc_nowrite_restriction"] = {
            "status": "BLOCKED_SECONDARY_WRITE" if not nowrite_secondary.exists() else "WRITE_NOT_BLOCKED",
            "result": nowrite_result,
            "secondary_exslt_output_created": nowrite_secondary.exists(),
            "primary_output_created": (nowrite_root / "index.html").exists(),
            "compatibility_note": "--nowrite is a coarse restriction that may prevent required EXSLT gallery pages; the test records the trade-off rather than claiming it is a drop-in safe mode.",
        }

        # Absolute EXSLT output path using a collection filename; output is still under temp.
        absolute_dir = work / "absolute-destination"
        absolute_dir.mkdir()
        absolute_slug = str(absolute_dir)
        absolute_xml = work / "absolute-path.xml"
        baseline.create_fixture(absolute_xml, [("Absolute", absolute_slug, 1, {})])
        absolute_out = work / "absolute-output"
        make_outdir(absolute_out, absolute_slug)
        absolute_result = run_xslt(absolute_xml, absolute_out)
        absolute_file = absolute_dir / "image-001.svg.html"
        absolute_created = absolute_file.is_file()
        report["probes"]["absolute_output_path"] = {
            "status": "CONFIRMED" if absolute_created else "NOT_REPRODUCED",
            "result": absolute_result,
            "absolute_destination_written": absolute_created,
            "destination_within_disposable_test_root": absolute_file.is_relative_to(work),
        }
        if absolute_created:
            report["confirmed_findings"].append({"id":"SEC-05","finding":"EXSLT absolute output destination influenced by XML filename","severity":"High","mitigation_tested":"None in original baseline","remediation_phase":8})

        # Existing generated output overwrite, tested only with a disposable sentinel file.
        overwrite_xml = work / "overwrite.xml"
        baseline.create_fixture(overwrite_xml, [("Overwrite", "overwrite", 1, {})])
        overwrite_out = work / "overwrite-output"
        make_outdir(overwrite_out, "overwrite")
        css = overwrite_out / "SimpleRounded" / "layout.css"
        css.write_text("DISPOSABLE-OVERWRITE-SENTINEL", encoding="utf-8")
        overwrite_result = run_xslt(overwrite_xml, overwrite_out)
        overwritten = css.is_file() and "DISPOSABLE-OVERWRITE-SENTINEL" not in css.read_text(encoding="utf-8")
        report["probes"]["existing_output_overwrite"] = {
            "status": "CONFIRMED" if overwritten else "NOT_REPRODUCED",
            "result": overwrite_result,
            "existing_file_replaced": overwritten,
            "test_file_disposable": True,
        }
        if overwritten:
            report["confirmed_findings"].append({"id":"SEC-06","finding":"EXSLT overwrites existing generated CSS output","severity":"Medium","mitigation_tested":"--nowrite restriction tested separately; original default invocation still overwrites","remediation_phase":8})

        # Confirm --nowrite prevents the stylesheet from replacing the CSS sentinel.
        css.write_text("DISPOSABLE-NOWRITE-SENTINEL", encoding="utf-8")
        nowrite_overwrite_result = run_xslt(overwrite_xml, overwrite_out, extra_args=("--nowrite",))
        nowrite_preserved = css.is_file() and "DISPOSABLE-NOWRITE-SENTINEL" in css.read_text(encoding="utf-8")
        report["probes"]["xsltproc_nowrite_overwrite_protection"] = {
            "status": "BLOCKED_OVERWRITE" if nowrite_preserved else "OVERWRITE_NOT_BLOCKED",
            "result": nowrite_overwrite_result,
            "sentinel_preserved": nowrite_preserved,
        }

        # Image filename traversal: full/@fileName is also an XML-controlled EXSLT destination.
        image_path_xml = work / "image-filename-traversal.xml"
        baseline.create_fixture(image_path_xml, [("ImagePath", "one", 1, {})])
        tree = ET.parse(image_path_xml)
        tree.find(".//full").set("fileName", "../../outside/image-filename-escape")
        tree.find(".//thumbnail").set("fileName", "../../outside/thumb-filename-escape.svg")
        tree.write(image_path_xml, encoding="utf-8", xml_declaration=True)
        image_path_out = work / "image-filename-output"
        make_outdir(image_path_out, "one")
        image_path_escape_root = work / "outside"
        image_path_escape_root.mkdir(exist_ok=True)
        image_path_result = run_xslt(image_path_xml, image_path_out)
        image_path_escaped_file = image_path_escape_root / "image-filename-escape.html"
        index_html = (image_path_out / "index.html").read_text(encoding="utf-8", errors="replace")
        image_filename_traversal_confirmed = image_path_escaped_file.is_file()
        thumbnail_path_emitted = "../../outside/thumb-filename-escape.svg" in index_html
        report["probes"]["image_filename_path_traversal"] = {
            "status": "CONFIRMED" if image_filename_traversal_confirmed else "NOT_REPRODUCED",
            "result": image_path_result,
            "wrote_outside_gallery_root": image_filename_traversal_confirmed,
            "destination_within_disposable_test_root": image_path_escaped_file.is_relative_to(work),
            "untrusted_thumbnail_reference_emitted": thumbnail_path_emitted,
        }
        if image_filename_traversal_confirmed:
            report["confirmed_findings"].append({
                "id": "SEC-08",
                "finding": "Image full filename controls EXSLT output path; thumbnail filename emits out-of-root resource reference",
                "severity": "High",
                "mitigation_tested": "--nowrite blocks stylesheet writes but also prevents required gallery outputs",
                "remediation_phase": 8,
            })

        # Unwritable output directory. Test as current runner identity, no real files.
        readonly_xml = work / "readonly.xml"
        baseline.create_fixture(readonly_xml, [("Readonly", "readonly", 1, {})])
        readonly_out = work / "readonly-output"
        make_outdir(readonly_out, "readonly")
        os.chmod(readonly_out, 0o555)
        os.chmod(readonly_out / "SimpleRounded", 0o555)
        os.chmod(readonly_out / "readonly", 0o555)
        readonly_result = run_xslt(readonly_xml, readonly_out)
        os.chmod(readonly_out, 0o755)
        os.chmod(readonly_out / "SimpleRounded", 0o755)
        os.chmod(readonly_out / "readonly", 0o755)
        report["probes"]["read_only_output_directory"] = {
            "status": "BLOCKED_WRITE" if readonly_result["returncode"] not in (0, None) else "WRITE_SUCCEEDED",
            "result": readonly_result,
            "caveat": "CI runner privilege model affects this result; not a substitute for a dedicated unprivileged integration test",
        }

        # URL schemes: all values are synthetic and emitted only to a temporary generated index.
        url_values = [
            "javascript:alert(1)", "data:text/html,probe", "file:///tmp/sr-canary",
            "http://example.invalid/", "https://example.invalid/", "relative/home.html",
            "http://[::1", " javascript:alert(2)",
            "JaVaScRiPt:alert(3)", "java%73cript:alert(4)", "jav%61script:alert(5)"
        ]
        url_results = []
        for idx, value in enumerate(url_values):
            url_xml = work / f"url-{idx}.xml"
            baseline.create_fixture(url_xml, [("URL", "url-probe", 1, {})])
            url_out = work / f"url-output-{idx}"
            make_outdir(url_out, "url-probe")
            params = dict(PARAMS)
            params["homepageUrl"] = value
            result = run_xslt(url_xml, url_out, params=params)
            html_text = (url_out / "index.html").read_text(encoding="utf-8", errors="replace") if (url_out / "index.html").exists() else ""
            parsed = ProbeParser()
            parsed.feed(html_text)
            emitted = any(href == value or href.strip() == value.strip() for href in parsed.hrefs)
            url_results.append({"input": value, "emitted_as_href": emitted, "returncode": result["returncode"]})
        report["probes"]["homepage_url_schemes"] = {
            "status": "SCHEMES_EMITTED_WITHOUT_POLICY",
            "cases": url_results,
            "policy": "Allow only relative gallery URLs and explicitly approved http/https URLs. Reject javascript:, data:, file:, control characters, malformed URL syntax, and leading/trailing whitespace after canonicalization.",
        }
        if any(item["input"].startswith(("javascript:", "data:", "file:")) and item["emitted_as_href"] for item in url_results):
            report["confirmed_findings"].append({"id":"SEC-07","finding":"Unsafe URL schemes are not filtered from homepageUrl","severity":"High","mitigation_tested":"None in original baseline","remediation_phase":8})

        # HTML and JS injection payload in metadata; verify XML text stays text, not active markup.
        payload = '<script>window.__metadataInjected=true</script><img src=x onerror="window.__metadataInjected=true">'
        injection_xml = work / "metadata-injection.xml"
        baseline.create_fixture(injection_xml, [(payload, "injection", 1, {"special": True})])
        # Exercise untrusted description, collection name and titlebar parameter values.
        tree = ET.parse(injection_xml)
        tree.find(".//description").text = payload
        tree.write(injection_xml, encoding="utf-8", xml_declaration=True)
        injection_out = work / "injection-output"
        make_outdir(injection_out, "injection")
        injection_params = dict(PARAMS)
        injection_params["titlebar"] = payload
        injection_result = run_xslt(injection_xml, injection_out, params=injection_params)
        page = injection_out / "injection" / "image-001.svg.html"
        html_outputs = list(injection_out.rglob("*.html"))
        injection_html = page.read_text(encoding="utf-8", errors="replace") if page.exists() else ""
        combined_injection_html = "\\n".join(p.read_text(encoding="utf-8", errors="replace") for p in html_outputs)
        parsed = ProbeParser()
        parsed.feed(injection_html)
        executed_payload = any("__metadataInjected" in script for script in parsed.scripts)
        active_img = bool(parsed.images_with_onerror)
        escaped_payload = (
            "&lt;script&gt;" in combined_injection_html
            and "&lt;img" in combined_injection_html
            and "<script>window.__metadataInjected" not in combined_injection_html
            and '<img src=x onerror=' not in combined_injection_html
        )
        injection_pass = bool(injection_result["returncode"] == 0 and not executed_payload and not active_img and escaped_payload)
        report["probes"]["html_javascript_metadata_injection"] = {
            "status": "ESCAPED" if injection_pass else "REVIEW_REQUIRED",
            "tested_contexts": ["image description text", "collection name text", "titlebar parameter in document title"],
            "generated_image_page_found": page.is_file(),
            "generated_html_files": [str(p.relative_to(injection_out)) for p in html_outputs],
            "payload_escaped_in_all_tested_text_contexts": escaped_payload,
            "payload_in_executable_script": executed_payload,
            "injected_img_onerror_attribute": active_img,
            "script_elements_in_image_page": len(parsed.scripts),
            "inline_script_is_static_in_template": True,
            "result": injection_result,
        }

        # Large input/resource tests. No media files are needed: only the output writer is exercised.
        resource_results = []
        for count in (1000, 5000):
            slug = f"stress-{count}"
            stress_xml = work / f"stress-{count}.xml"
            write_gallery(stress_xml, slug, count=count)
            stress_out = work / f"stress-output-{count}"
            make_outdir(stress_out, slug)
            params = dict(PARAMS)
            params["thumbnailsPerPage"] = "75"
            stress_result = run_xslt(stress_xml, stress_out, params=params, nonet=True, timeout=120, limits=True)
            generated_html = list(stress_out.rglob("*.html"))
            resource_results.append({
                "images": count,
                "result": stress_result,
                "generated_html_files": len(generated_html),
                "generated_file_count": sum(1 for p in stress_out.rglob("*") if p.is_file()),
                "generated_html_bytes": sum(p.stat().st_size for p in generated_html),
                "peak_rss_kib": stress_result.get("peak_rss_kib"),
                "bounded_limits": {"cpu_seconds": 60, "address_space_bytes": 536870912, "single_file_bytes": 67108864, "wall_timeout_seconds": 120},
            })
        report["probes"]["resource_exhaustion_bounded_stress"] = {
            "status": "COMPLETED" if all(not item["result"]["timed_out"] and item["result"]["returncode"] == 0 for item in resource_results) else "LIMIT_REACHED_OR_FAILED",
            "cases": resource_results,
            "interpretation": "This is bounded synthetic stress coverage at 1k and 5k images, not a proof against all resource-exhaustion inputs.",
        }

    # Project dependency inventory. The legacy application has no package/dependency manifest.
    manifest_names = ["package.json","package-lock.json","npm-shrinkwrap.json","requirements.txt","pyproject.toml","Pipfile","Cargo.toml","go.mod","composer.json"]
    present = []
    for filename in manifest_names:
        present.extend(str(path.relative_to(ROOT)) for path in ROOT.rglob(filename)
                       if ".git" not in path.parts and "node_modules" not in path.parts)
    report["dependency_inventory"] = {
        "manifests_found": sorted(set(present)),
        "application_dependencies": "No package/dependency manifest was found in the repository; the original application includes its bundled legacy JavaScript/CSS and XSLT. The CI test harness uses Ubuntu packages and test-only Python/Node tooling, which must be scanned separately.",
        "vulnerability_scan": "Application dependency SCA is not applicable to an absent manifest; operating-system and browser-test tool dependencies must be audited in CI. Do not interpret absence of a manifest as a clean CVE scan.",
    }

    report_path = ROOT / args.report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"SECURITY_REPORT: {report_path.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
