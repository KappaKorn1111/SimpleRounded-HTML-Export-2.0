#!/usr/bin/env python3
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
sys.path.insert(0,str(ROOT/"tests"))
from durable_publication import publish_durable
from gallery_pipeline import produce_gallery
import run_baseline as baseline

def main():
    if len(sys.argv)!=3:
        raise SystemExit("usage: prepare_production_browser_gallery.py QUOTA_ROOT PERSISTENT_PARENT")
    quota=Path(sys.argv[1]).resolve()
    persistent=Path(sys.argv[2]).resolve()
    persistent.mkdir(parents=True,exist_ok=True)
    xml=ET.fromstring((ROOT/"tests/fixtures/xml/multiple-images.xml").read_bytes())
    images=xml.findall("./collection/image")
    ET.SubElement(images[0],"original",{"fileName":"original-001.svg","width":"640","height":"480"})
    images[2].find("full").set("fileName","nested/image-003.svg")
    images[2].find("thumbnail").set("fileName","nested/thumb_image-003.svg")
    images[3].find("full").set("fileName","unicodé image-004.svg")
    images[3].find("thumbnail").set("fileName","thumb unicodé image-004.svg")
    data=ET.tostring(xml,encoding="utf-8")
    media=Path(tempfile.mkdtemp(prefix="sr-browser-media-",dir=persistent.parent))
    try:
        for image in images:
            for tag in ("full","thumbnail","original"):
                node=image.find(tag)
                if node is None or not node.get("fileName"):
                    continue
                target=media/"album"/node.get("fileName")
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(baseline.IMAGE_FIXTURE.read_bytes())
        source=produce_gallery(data,quota,"browser-bounded",media,baseline.PARAMS)
        output=publish_durable(source,persistent,"sr-browser-gallery")
        shutil.rmtree(source)
        print("PRODUCTION_BROWSER_GALLERY:",output)
    finally:
        shutil.rmtree(media,ignore_errors=True)
if __name__=="__main__":
    main()
