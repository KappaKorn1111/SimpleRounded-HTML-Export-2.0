"""Standalone export into a new private gallery directory; never use untrusted XSLT."""
import argparse
import base64
import json
import subprocess
import sys
import resource
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit
from lxml import etree

THEME = Path(__file__).resolve().parents[1] / "SimpleRounded"
DEFAULTS = dict(titlebar="Gallery", thumbnailsPerPage="15", homepage="", homepageUrl="",
                background="#3e674c", navigationColor="#a7dccf", urlColor="#519e64",
                listBackground="#78ca97", thumbBorderColor="#41696d",
                i18nCollectionList="Collections", i18nNext="Next",
                i18nPrevious="Previous", i18nOriginalImage="Original image")
DEFAULTS["content-bgc"] = "#d8ffd3"

class ExportError(ValueError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)

class DenyResolver(etree.Resolver):
    def resolve(self, url, public_id, context):
        raise ExportError("EXTERNAL_RESOURCE", "External resource denied")

def parse(data):
    if len(data) > 16 * 1024 * 1024:
        raise ExportError("INPUT_LIMIT", "XML size limit exceeded")
    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True,
                             huge_tree=False, recover=False)
    parser.resolvers.add(DenyResolver())
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError as exc:
        raise ExportError("INVALID_XML", str(exc)) from exc
    if root.getroottree().docinfo.doctype:
        raise ExportError("DTD", "DTD forbidden")
    return root

def path_parts(value, nested=False):
    if not value or any(c in value for c in "\\:%?#") or any(ord(c)<32 or ord(c)==127 for c in value):
        raise ExportError("INVALID_PATH", "Unsafe path")
    if nested and value.startswith("./"):
        value = value[2:]
    parts = value.split("/")
    if any(p in ("", ".", "..") or p.endswith((".", " ")) for p in parts) or (not nested and len(parts)!=1):
        raise ExportError("INVALID_PATH", "Unsafe path")
    return parts

def validate(root, params):
    if root.tag != "collections":
        raise ExportError("INVALID_XML", "Invalid gallery root")
    if not re.fullmatch(r"[0-9]{1,2}", params["thumbnailsPerPage"]) or not 1 <= int(params["thumbnailsPerPage"]) <= 75:
        raise ExportError("INVALID_PARAMETER", "Invalid page size")
    for k in ("background","navigationColor","urlColor","listBackground","thumbBorderColor","content-bgc"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", params[k]):
            raise ExportError("INVALID_PARAMETER", "Invalid color")
    url = params["homepageUrl"]
    if url:
        u = urlsplit(url)
        if u.scheme not in ("http","https") or not u.hostname or u.username or u.password or any(c.isspace() or ord(c)<32 or c=="\\" for c in url):
            raise ExportError("INVALID_URL", "Unsafe homepage URL")
    dirs = set()
    for collection in root.findall("collection"):
        names = collection.findall("fileName")
        if len(names)!=1:
            raise ExportError("INVALID_PATH", "Invalid collection filename")
        slug = path_parts(names[0].text or "")[0]
        if slug.casefold() in dirs or slug.casefold() in ("simplerounded","index.html"):
            raise ExportError("COLLISION", "Collection collision")
        dirs.add(slug.casefold())
        pages = set()
        for image in collection.findall("image"):
            for tag in ("full","thumbnail","original"):
                nodes = image.findall(tag)
                if len(nodes)>1 or (tag!="original" and len(nodes)!=1):
                    raise ExportError("INVALID_XML", "Invalid media element")
                if not nodes:
                    continue
                node = nodes[0]
                value = node.get("fileName","")
                if tag=="original" and not value:
                    continue
                parts = path_parts(value, nested=True)
                if tag=="full":
                    page = "/".join(parts).casefold()+".html"
                    if page in pages:
                        raise ExportError("COLLISION", "Image page collision")
                    pages.add(page)
                for dim in ("width","height"):
                    if not re.fullmatch(r"[0-9]{1,6}", node.get(dim,"")):
                        raise ExportError("INVALID_PARAMETER", "Invalid image dimension")
    # Reject unexpected nested collection/image elements used by global XPath.
    if len(root.xpath("//collection")) != len(root.findall("collection")) or len(root.xpath("//image")) != sum(len(c.findall("image")) for c in root.findall("collection")):
        raise ExportError("INVALID_XML", "Unexpected gallery structure")

def export(data, parent, params=None):
    """Return a fresh export directory under a trusted, caller-selected parent.
    Media are not copied; the caller must supply trusted media separately.
    No existing gallery is overwritten.
    """
    params = {**DEFAULTS, **(params or {})}
    if set(params) != set(DEFAULTS):
        raise ExportError("INVALID_PARAMETER", "Unknown parameter")
    if len(data) > 16*1024*1024:
        raise ExportError("INPUT_LIMIT", "XML size limit exceeded")
    out = Path(tempfile.mkdtemp(prefix="gallery-", dir=Path(parent).resolve(strict=True)))
    try:
        (out/"SimpleRounded").mkdir()
        for name in ("niftyCorners.css","niftycube.js"):
            shutil.copyfile(THEME/name,out/"SimpleRounded"/name)
        payload = json.dumps({"xml": base64.b64encode(data).decode("ascii"), "params": params})
        result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker"],
                                input=payload, text=True, cwd=out,
                                capture_output=True, timeout=30, close_fds=True)
        if result.returncode:
            disk = os.statvfs(out)
            if disk.f_bavail == 0 or disk.f_favail == 0:
                raise ExportError("STORAGE_QUOTA", "Worker exhausted hard storage or inode quota")
            if result.returncode == 42:
                error = json.loads(result.stderr)
                raise ExportError(error["code"], error["detail"])
            raise RuntimeError("Worker initialization or execution failed: " + result.stderr[-2000:])
        if sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) > 128*1024*1024:
            raise ExportError("OUTPUT_LIMIT", "Output volume limit exceeded")
        return out
    except BaseException:
        shutil.rmtree(out)
        raise

def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_AS, (512*1024*1024, 512*1024*1024))
    resource.setrlimit(resource.RLIMIT_FSIZE, (16*1024*1024, 16*1024*1024))
    style = parse((THEME / "template-hardened.xsl").read_bytes())
    from linux_confinement import confine_writes, deny_sockets
    confine_writes(Path.cwd())
    deny_sockets()
    payload = json.load(sys.stdin)
    root = parse(base64.b64decode(payload["xml"], validate=True))
    if len(root.xpath("//image")) > 5000 or len(root.findall("collection")) > 500:
        raise ExportError("GALLERY_LIMIT", "Gallery size limit exceeded")
    validate(root, payload["params"])
    media = []
    for c in root.findall("collection"):
        slug = c.findtext("fileName")
        for image in c.findall("image"):
            for tag in ("full", "thumbnail", "original"):
                node = image.find(tag)
                if node is not None and node.get("fileName"):
                    rel = "/".join(path_parts(node.get("fileName"), nested=True))
                    media.append(slug + "/" + rel)
    # A private control file consumed by the trusted parent after worker exit.
    with open(".sr-media.json", "x", encoding="utf-8") as manifest:
        json.dump({"version": 1, "media": sorted(set(media))}, manifest)
    for c in root.findall("collection"):
        base = Path(c.findtext("fileName"))
        base.mkdir()
        for image in c.findall("image"):
            parts = path_parts(image.find("full").get("fileName"), nested=True)
            base.joinpath(*parts).parent.mkdir(parents=True, exist_ok=True)
    transform = etree.XSLT(style, access_control=etree.XSLTAccessControl(
        read_file=False, read_network=False, write_network=False,
        write_file=True, create_dir=False))
    result = transform(root, **{k:etree.XSLT.strparam(v) for k,v in payload["params"].items()})
    with open("index.html","xb") as handle:
        handle.write(bytes(result))

if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        try:
            worker()
        except ExportError as exc:
            print(json.dumps({"code": exc.code, "detail": str(exc)}), file=sys.stderr)
            sys.exit(42)
        sys.exit(0)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("xml", type=Path)
    cli.add_argument("parent", type=Path)
    args = cli.parse_args()
    with args.xml.open("rb") as handle:
        print(export(handle.read(16*1024*1024+1), args.parent))
