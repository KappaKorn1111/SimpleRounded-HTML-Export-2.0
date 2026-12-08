"""Production gallery pipeline integration tests on externally provisioned quota mounts."""
import json
import hashlib
import subprocess
from unittest import mock
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from gallery_pipeline import GalleryError, produce_gallery
from quota_storage import StorageError, require_quota_root
from secure_export import ExportError
import run_baseline as baseline

if len(sys.argv) < 3:
    raise SystemExit("Usage: test_gallery_pipeline.py <quota-tmpfs> <small-inode-quota-tmpfs>")
QUOTA = require_quota_root(sys.argv.pop(1))
SMALL = require_quota_root(sys.argv.pop(1))
ASSET = baseline.IMAGE_FIXTURE.read_bytes()

class GalleryPipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.media = Path(self.temp.name) / "media"
        self.media.mkdir()
        self.outputs = []

    def tearDown(self):
        for path in self.outputs:
            if path.is_dir():
                shutil.rmtree(path)
        self.assertEqual(list(QUOTA.glob("gallery-*")), [])

    def xml(self, name="single-image"):
        return (ROOT / "tests/fixtures/xml" / (name+".xml")).read_bytes()

    def prepare(self, data, *, large=False):
        xml = ET.fromstring(data)
        for collection in xml.findall("collection"):
            slug = collection.findtext("fileName")
            for image in collection.findall("image"):
                for tag in ("full","thumbnail","original"):
                    element = image.find(tag)
                    if element is None or not element.get("fileName"):
                        continue
                    relative = element.get("fileName").removeprefix("./")
                    target = self.media / slug / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if not target.exists():
                        with target.open("xb") as out:
                            if large and tag == "full":
                                out.truncate(15 * 1024 * 1024)
                            else:
                                out.write(ASSET)

    def publish(self, data, name, *, quota=QUOTA):
        path = produce_gallery(data, quota, name, self.media, baseline.PARAMS)
        self.outputs.append(path)
        return path

    def test_valid_complete_fixtures(self):
        for name in ("single-image","multiple-images","multiple-collections",
                     "large-pagination","unicode-filenames","special-metadata",
                     "missing-metadata","relative-media-paths"):
            with self.subTest(name=name):
                data = self.xml(name)
                self.prepare(data)
                result = self.publish(data, "test-"+name)
                manifest = json.loads((result / "gallery-manifest.json").read_text())
                self.assertTrue(manifest["files"])
                for entry in manifest["files"]:
                    actual = result / entry["path"]
                    self.assertEqual(actual.stat().st_size, entry["bytes"])
                    self.assertEqual(hashlib.sha256(actual.read_bytes()).hexdigest(), entry["sha256"])
                self.assertTrue((result / "SimpleRounded/layout.css").is_file())
                self.assertTrue((result / "one/index.html").exists() or
                                (result / "index.html").exists())
                self.assertFalse((result / ".sr-media.json").exists())

    def test_nested_and_original_media(self):
        root = ET.fromstring(self.xml())
        image = root.find("./collection/image")
        image.find("full").set("fileName", "nested/final image.svg")
        image.find("thumbnail").set("fileName", "nested/thumb final image.svg")
        ET.SubElement(image, "original", {
            "fileName": "nested/original image.svg", "width":"640", "height":"480"
        })
        data = ET.tostring(root, encoding="utf-8")
        self.prepare(data)
        result = self.publish(data, "test-nested")
        self.assertTrue((result/"one/nested/final image.svg.html").is_file())
        self.assertTrue((result/"one/nested/original image.svg").is_file())

    def test_existing_destination_noreplace(self):
        data = self.xml()
        self.prepare(data)
        published = self.publish(data,"test-noreplace")
        prior = (published/"index.html").read_bytes()
        with self.assertRaises(StorageError) as rejection:
            self.publish(data,"test-noreplace")
        self.assertEqual(rejection.exception.code,"DESTINATION_EXISTS")
        self.assertEqual((published/"index.html").read_bytes(),prior)

    def test_concurrent_publication(self):
        data = self.xml()
        self.prepare(data)
        outcomes = []
        def run():
            try:
                outcomes.append(("ok",self.publish(data,"test-concurrent")))
            except StorageError as error:
                outcomes.append((error.code,None))
        threads = [threading.Thread(target=run) for _ in range(2)]
        for item in threads: item.start()
        for item in threads: item.join()
        self.assertEqual(sorted(status for status,_ in outcomes),["DESTINATION_EXISTS","ok"])

    def test_missing_media_cleanup(self):
        with self.assertRaises(GalleryError) as rejection:
            self.publish(self.xml(),"test-missing")
        self.assertEqual(rejection.exception.code,"MISSING_MEDIA")
        self.assertFalse((QUOTA/"test-missing").exists())

    def test_symlink_media_escape(self):
        self.prepare(self.xml())
        source = self.media/"one/image-001.svg"
        source.unlink()
        outside = Path(self.temp.name)/"outside"
        outside.write_bytes(b"secret")
        source.symlink_to(outside)
        with self.assertRaises(GalleryError) as rejection:
            self.publish(self.xml(),"test-symlink")
        self.assertEqual(rejection.exception.code,"MISSING_MEDIA")
        self.assertFalse((QUOTA/"test-symlink").exists())

    def test_generated_file_collision(self):
        root = ET.fromstring(self.xml())
        root.find("./collection/image/thumbnail").set("fileName","image-001.svg.html")
        data = ET.tostring(root,encoding="utf-8")
        self.prepare(data)
        with self.assertRaises(GalleryError) as rejection:
            self.publish(data,"test-collision")
        self.assertEqual(rejection.exception.code,"OUTPUT_COLLISION")

    def test_media_file_size_limit(self):
        self.prepare(self.xml())
        with (self.media/"one/image-001.svg").open("wb") as out:
            out.truncate(16*1024*1024+1)
        with self.assertRaises(GalleryError) as rejection:
            self.publish(self.xml(),"test-file-size")
        self.assertEqual(rejection.exception.code,"FILE_SIZE_LIMIT")

    def test_normalized_directory_collision(self):
        root = ET.fromstring(self.xml())
        first = root.find("./collection/image")
        first.find("full").set("fileName", "Sub/image-001.svg")
        second = ET.fromstring(ET.tostring(first))
        second.find("full").set("fileName", "sub/image-002.svg")
        second.find("thumbnail").set("fileName", "sub/thumb-image-002.svg")
        root.find("collection").append(second)
        data = ET.tostring(root, encoding="utf-8")
        with self.assertRaises(GalleryError) as rejection:
            self.publish(data, "test-normalized-dir")
        self.assertEqual(rejection.exception.code, "OUTPUT_COLLISION")

    def test_media_directory_collision(self):
        root = ET.fromstring(self.xml())
        image = root.find("./collection/image")
        image.find("full").set("fileName", "nested/photo.svg")
        image.find("thumbnail").set("fileName", "nested")
        data = ET.tostring(root, encoding="utf-8")
        with self.assertRaises(GalleryError) as rejection:
            self.publish(data, "test-media-dir")
        self.assertEqual(rejection.exception.code, "OUTPUT_COLLISION")

    def test_cli_complete_gallery(self):
        data = self.xml()
        self.prepare(data)
        xml = Path(self.temp.name)/"input.xml"
        xml.write_bytes(data)
        command = [sys.executable, str(ROOT/"scripts/gallery_pipeline.py"),
                   str(xml), str(QUOTA), "test-cli", str(self.media),
                   "--param", "homepageUrl=https://example.invalid"]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        output = Path(result.stdout.strip())
        self.outputs.append(output)
        self.assertEqual(output, QUOTA/"test-cli")
        self.assertTrue((output/"one/thumb_image-001.svg").is_file())
        self.assertTrue((output/"gallery-manifest.json").is_file())

    def test_aggregate_quota_exhaustion(self):
        root = ET.Element("collections")
        collection = ET.SubElement(root,"collection")
        ET.SubElement(collection,"name").text="Large"
        ET.SubElement(collection,"fileName").text="large"
        for i in range(9):
            image = ET.SubElement(collection,"image")
            ET.SubElement(image,"title").text=str(i)
            ET.SubElement(image,"full",fileName=f"image{i}.svg",width="200",height="100")
            ET.SubElement(image,"thumbnail",fileName=f"thumb{i}.svg",width="120",height="90")
        data = ET.tostring(root,encoding="utf-8")
        self.prepare(data,large=True)
        with self.assertRaises(GalleryError) as rejection:
            self.publish(data,"test-exhausted")
        self.assertEqual(rejection.exception.code,"STORAGE_QUOTA")
        self.assertFalse((QUOTA/"test-exhausted").exists())

    def test_quota_unavailable_fails_closed(self):
        with self.assertRaises(StorageError) as error:
            produce_gallery(self.xml(), self.media, "not-bounded", self.media)
        self.assertEqual(error.exception.code, "STORAGE_UNAVAILABLE")

    def test_worker_timeout_cleanup(self):
        self.prepare(self.xml())
        with mock.patch("secure_export.subprocess.run",
                        side_effect=subprocess.TimeoutExpired("worker", 30)):
            with self.assertRaises(subprocess.TimeoutExpired):
                self.publish(self.xml(), "test-timeout")
        self.assertFalse((QUOTA/"test-timeout").exists())

    def test_interrupted_media_copy_cleanup(self):
        self.prepare(self.xml())
        with mock.patch("gallery_pipeline.copy_media", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.publish(self.xml(), "test-interrupted-copy")
        self.assertFalse((QUOTA/"test-interrupted-copy").exists())

    def test_failed_publication_cleanup(self):
        self.prepare(self.xml())
        with mock.patch("gallery_pipeline.publish_noreplace",
                        side_effect=StorageError("PUBLICATION_FAILURE","injected failure")):
            with self.assertRaises(StorageError) as error:
                self.publish(self.xml(), "test-injected-publish")
        self.assertEqual(error.exception.code, "PUBLICATION_FAILURE")
        self.assertFalse((QUOTA/"test-injected-publish").exists())

    def test_empty_gallery_is_not_published(self):
        with self.assertRaises(GalleryError) as error:
            self.publish(self.xml("empty-gallery"),"test-empty")
        self.assertEqual(error.exception.code, "OUTPUT_INTEGRITY")

    def test_unicode_spaces_special_chars(self):
        root = ET.fromstring(self.xml())
        image = root.find("./collection/image")
        image.find("full").set("fileName","nested/café & snow 雪.svg")
        image.find("thumbnail").set("fileName","nested/thumb café & snow 雪.svg")
        data = ET.tostring(root,encoding="utf-8")
        self.prepare(data)
        result = self.publish(data,"test-unicode-special")
        self.assertTrue((result/"one/nested/café & snow 雪.svg").is_file())
        self.assertTrue((result/"one/nested/café & snow 雪.svg.html").is_file())

    def test_inode_quota_exhaustion(self):
        data = self.xml("large-pagination")
        self.prepare(data)
        with self.assertRaises((ExportError,GalleryError)) as rejection:
            self.publish(data,"test-inode",quota=SMALL)
        self.assertEqual(rejection.exception.code, "STORAGE_QUOTA")
        self.assertFalse((SMALL/"test-inode").exists())
        self.assertEqual(list(SMALL.glob("gallery-*")), [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
