#!/usr/bin/env python3
import shutil,sys,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
sys.path.insert(0,str(ROOT/"tests"))
from gallery_pipeline import produce_gallery
from durable_publication import publish_durable
import run_baseline as baseline
if len(sys.argv)!=3: raise SystemExit("usage: prepare_browser_perf_hardened.py QUOTA PERSISTENT")
quota=Path(sys.argv[1]); persistent=Path(sys.argv[2])
data=(ROOT/"tests/fixtures/xml/multiple-images.xml").read_bytes()
root=ET.fromstring(data)
media=Path(tempfile.mkdtemp(prefix="sr-browser-perf-media-",dir=persistent.parent))
try:
    for collection in root.findall("collection"):
        slug=collection.findtext("fileName")
        for image in collection.findall("image"):
            for tag in ("full","thumbnail","original"):
                node=image.find(tag)
                if node is None or not node.get("fileName"): continue
                rel=node.get("fileName").removeprefix("./")
                target=media/slug/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(baseline.IMAGE_FIXTURE.read_bytes())
    source=produce_gallery(data,quota,"browser-perf-source",media,baseline.PARAMS)
    out=publish_durable(source,persistent,"sr-browser-perf-hardened")
    shutil.rmtree(source)
    print(out)
finally:
    shutil.rmtree(media,ignore_errors=True)
