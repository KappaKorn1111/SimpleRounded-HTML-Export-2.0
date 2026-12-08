import hashlib
import os
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
sys.path.insert(0, str(ROOT/"tests"))

from durable_publication import DurablePublicationError, publish_durable
from gallery_pipeline import produce_gallery
from quota_storage import StorageError, require_quota_root
import run_baseline as baseline

if len(sys.argv) < 3:
    raise SystemExit("usage: test_durable_publication.py <quota-tmpfs> <persistent-parent>")
QUOTA = require_quota_root(sys.argv.pop(1))
PERSISTENT = Path(sys.argv.pop(1)).resolve()
PERSISTENT.mkdir(parents=True, exist_ok=True)
ASSET = baseline.IMAGE_FIXTURE.read_bytes()

class DurablePublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.media = Path(self.tmp.name)/"media"
        self.media.mkdir()
        self.created = []

    def tearDown(self):
        for path in self.created:
            if path.exists():
                shutil.rmtree(path)
        for stage in PERSISTENT.glob(".sr-stage-*"):
            shutil.rmtree(stage)
        for stage in QUOTA.glob("gallery-*"):
            shutil.rmtree(stage)

    def data(self):
        return (ROOT/"tests/fixtures/xml/multiple-images.xml").read_bytes()

    def prepare_media(self):
        album = self.media/"album"
        album.mkdir()
        for index in range(1,5):
            for name in (f"image-{index:03d}.svg", f"thumb_image-{index:03d}.svg"):
                (album/name).write_bytes(ASSET)

    def source(self, name):
        self.prepare_media()
        result = produce_gallery(self.data(), QUOTA, name, self.media, baseline.PARAMS)
        self.created.append(result)
        return result

    def durable(self, source, name):
        result = publish_durable(source, PERSISTENT, name)
        self.created.append(result)
        return result

    def test_successful_persistent_publication(self):
        result = self.durable(self.source("source-success"), "durable-success")
        self.assertTrue((result/"index.html").is_file())
        self.assertTrue((result/"album/image-001.svg").is_file())
        manifest = json.loads((result/"gallery-manifest.json").read_text())
        self.assertEqual(manifest["manifest"]["path"], "gallery-manifest.json")
        for item in manifest["files"]:
            path = result/item["path"]
            self.assertEqual(path.stat().st_size, item["bytes"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["sha256"])

    def test_existing_destination_preserved(self):
        source = self.source("source-existing")
        first = self.durable(source, "durable-existing")
        before = (first/"index.html").read_bytes()
        with self.assertRaises(StorageError) as error:
            publish_durable(source, PERSISTENT, "durable-existing")
        self.assertEqual(error.exception.code, "DESTINATION_EXISTS")
        self.assertEqual((first/"index.html").read_bytes(), before)

    def test_concurrent_publication(self):
        source = self.source("source-concurrent")
        outcomes = []
        def run():
            try:
                outcomes.append(("ok", publish_durable(source, PERSISTENT, "durable-concurrent")))
            except StorageError as exc:
                outcomes.append((exc.code, None))
        threads=[threading.Thread(target=run) for _ in range(2)]
        for item in threads: item.start()
        for item in threads: item.join()
        self.assertEqual(sorted(status for status,_ in outcomes), ["DESTINATION_EXISTS","ok"])
        result = PERSISTENT/"durable-concurrent"
        self.created.append(result)
        self.assertTrue((result/"gallery-manifest.json").is_file())

    def test_manifest_size_mismatch(self):
        source = self.source("source-manifest-mismatch")
        manifest = json.loads((source/"gallery-manifest.json").read_text())
        manifest["files"][0]["bytes"] += 1
        (source/"gallery-manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-manifest-mismatch")
        self.assertIn(error.exception.code, ("MANIFEST_MISMATCH","DIGEST_MISMATCH"))
        self.assertFalse((PERSISTENT/"durable-manifest-mismatch").exists())

    def test_digest_mismatch(self):
        source = self.source("source-digest-mismatch")
        target = source/"album/image-001.svg"
        target.write_bytes(target.read_bytes()+b"tamper")
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-digest-mismatch")
        self.assertIn(error.exception.code, ("MANIFEST_MISMATCH","DIGEST_MISMATCH"))
        self.assertFalse((PERSISTENT/"durable-digest-mismatch").exists())

    def test_quota_policy_violation(self):
        source = self.source("source-quota-policy")
        manifest = json.loads((source/"gallery-manifest.json").read_text())
        manifest["files"][0]["bytes"] = 128*1024*1024
        (source/"gallery-manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-quota-policy")
        self.assertEqual(error.exception.code, "STORAGE_QUOTA")
        self.assertFalse((PERSISTENT/"durable-quota-policy").exists())

    def test_copy_failure_cleanup(self):
        source = self.source("source-copy-failure")
        with mock.patch("durable_publication._digest_stream", side_effect=OSError("injected copy failure")):
            with self.assertRaises(OSError):
                publish_durable(source, PERSISTENT, "durable-copy-failure")
        self.assertFalse((PERSISTENT/"durable-copy-failure").exists())
        self.assertEqual(list(PERSISTENT.glob(".sr-stage-*")), [])

    def test_interruption_before_publication_cleanup(self):
        source = self.source("source-interrupted")
        with mock.patch("durable_publication._fsync_tree", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                publish_durable(source, PERSISTENT, "durable-interrupted")
        self.assertFalse((PERSISTENT/"durable-interrupted").exists())
        self.assertEqual(list(PERSISTENT.glob(".sr-stage-*")), [])

    def test_publication_failure_cleanup(self):
        source = self.source("source-publish-failure")
        with mock.patch("durable_publication.publish_noreplace",
                        side_effect=StorageError("PUBLICATION_FAILURE","injected")):
            with self.assertRaises(StorageError) as error:
                publish_durable(source, PERSISTENT, "durable-publish-failure")
        self.assertEqual(error.exception.code, "PUBLICATION_FAILURE")
        self.assertFalse((PERSISTENT/"durable-publish-failure").exists())
        self.assertEqual(list(PERSISTENT.glob(".sr-stage-*")), [])

    def test_manifest_digest_syntax(self):
        source = self.source("source-bad-digest")
        manifest = json.loads((source/"gallery-manifest.json").read_text())
        manifest["files"][0]["sha256"] = "z" * 64
        (source/"gallery-manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-bad-digest")
        self.assertEqual(error.exception.code, "MANIFEST_MISMATCH")
        self.assertFalse((PERSISTENT/"durable-bad-digest").exists())

    def test_individual_file_policy_preflight(self):
        source = self.source("source-file-limit")
        manifest = json.loads((source/"gallery-manifest.json").read_text())
        manifest["files"][0]["bytes"] = 16 * 1024 * 1024 + 1
        (source/"gallery-manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-file-limit")
        self.assertEqual(error.exception.code, "FILE_SIZE_LIMIT")
        self.assertFalse((PERSISTENT/"durable-file-limit").exists())

    def test_intermediate_source_symlink_rejected(self):
        source = self.source("source-dir-symlink")
        album = source/"album"
        outside = Path(self.tmp.name)/"outside-album"
        album.rename(outside)
        album.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, PERSISTENT, "durable-dir-symlink")
        self.assertEqual(error.exception.code, "MANIFEST_MISMATCH")
        self.assertFalse((PERSISTENT/"durable-dir-symlink").exists())

    def test_destination_parent_symlink_rejected(self):
        source = self.source("source-parent-symlink")
        real = Path(self.tmp.name)/"real-persistent"
        real.mkdir()
        link = Path(self.tmp.name)/"persistent-link"
        link.symlink_to(real, target_is_directory=True)
        with self.assertRaises(DurablePublicationError) as error:
            publish_durable(source, link, "durable-parent-symlink")
        self.assertEqual(error.exception.code, "INVALID_DESTINATION")
        self.assertFalse((real/"durable-parent-symlink").exists())

    def test_directory_objects_count_toward_policy(self):
        source = Path(self.tmp.name)/"manual-source"
        target = source/"a"/"b"/"payload"
        target.parent.mkdir(parents=True)
        payload = b"x"
        target.write_bytes(payload)
        manifest = {
            "schema": 1,
            "manifest": {"path": "gallery-manifest.json"},
            "files": [{"path": "a/b/payload", "bytes": 1,
                       "sha256": hashlib.sha256(payload).hexdigest()}],
        }
        (source/"gallery-manifest.json").write_text(json.dumps(manifest))
        with mock.patch("durable_publication.MAX_INODES", 4):
            with self.assertRaises(DurablePublicationError) as error:
                publish_durable(source, PERSISTENT, "durable-object-limit")
        self.assertEqual(error.exception.code, "FILE_COUNT_LIMIT")

    def test_post_rename_fsync_reports_published_state(self):
        source = self.source("source-fsync-state")
        with mock.patch("durable_publication._fsync_parent", side_effect=OSError("injected fsync failure")):
            with self.assertRaises(DurablePublicationError) as error:
                publish_durable(source, PERSISTENT, "durable-fsync-state")
        self.assertEqual(error.exception.code, "PUBLISHED_DURABILITY_UNCERTAIN")
        self.assertEqual(error.exception.published_path, PERSISTENT/"durable-fsync-state")
        published = PERSISTENT/"durable-fsync-state"
        self.created.append(published)
        self.assertTrue((published/"gallery-manifest.json").is_file())
        self.assertEqual(list(PERSISTENT.glob(".sr-stage-*")), [])


if __name__=="__main__":
    unittest.main(verbosity=2)
