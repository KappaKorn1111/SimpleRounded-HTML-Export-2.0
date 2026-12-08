import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from secure_export import export, DEFAULTS
import run_baseline as baseline

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.parent = Path(self.tmp.name)
        self.xml = (baseline.ROOT/"tests/fixtures/xml/single-image.xml").read_bytes()

    def reject(self, data, params=None):
        before = set(self.parent.iterdir())
        with self.assertRaises((ValueError, RuntimeError)):
            export(data, self.parent, params)
        self.assertEqual(before, set(self.parent.iterdir()))

    def test_sec01(self):
        secret = self.parent/"secret"
        secret.write_text("private-canary")
        self.reject(f'<!DOCTYPE collections [<!ENTITY x SYSTEM "{secret.as_uri()}">]><collections>&x;</collections>'.encode())

    def test_sec02(self):
        dtd = self.parent/"external.dtd"
        dtd.write_text('<!ENTITY x "canary">')
        self.reject(f'<!DOCTYPE collections [<!ENTITY % x SYSTEM "{dtd.as_uri()}">%x;]><collections/>'.encode())

    def test_sec03(self):
        self.reject(b'<!DOCTYPE collections SYSTEM "http://127.0.0.1:9/test"><collections/>')

    def test_sec04(self):
        self.reject(self.xml.replace(b"<fileName>one</fileName>",b"<fileName>../escape</fileName>"))

    def test_sec05(self):
        self.reject(self.xml.replace(b"<fileName>one</fileName>",b"<fileName>/tmp/escape</fileName>"))

    def test_sec06(self):
        first = export(self.xml,self.parent)
        sentinel = first/"SimpleRounded/layout.css"
        sentinel.write_text("sentinel")
        second = export(self.xml,self.parent)
        self.assertNotEqual(first,second)
        self.assertEqual(sentinel.read_text(),"sentinel")

    def test_sec07(self):
        for url in ("javascript:alert(1)","data:text/html,x","file:///tmp/x","//example.org","https://"):
            with self.subTest(url=url):
                self.reject(self.xml,{"homepageUrl":url})

    def test_sec08(self):
        self.reject(self.xml.replace(b'fileName="image-001.svg"',b'fileName="../escape.svg"'))

    def test_parameters(self):
        self.reject(self.xml,{"background":"red; background:url(http://example.org)"})
        self.reject(self.xml,{"thumbnailsPerPage":"0"})

    def test_fixtures(self):
        for name, definitions in baseline.scenarios().items():
            with self.subTest(name=name):
                data = (baseline.ROOT/"tests/fixtures/xml"/(name+".xml")).read_bytes()
                out = export(data,self.parent,baseline.PARAMS)
                for _, slug, count, options in definitions:
                    if options.get("missing_media"):
                        continue
                    for index in range(1, count+1):
                        _, refs = baseline.make_image(index, **options)
                        for ref in refs:
                            target = out / slug / ref
                            target.parent.mkdir(parents=True, exist_ok=True)
                            with target.open("xb") as handle:
                                handle.write(baseline.IMAGE_FIXTURE.read_bytes())
                if name=="empty-gallery":
                    result = baseline.inspect_empty_gallery(out,1)
                    self.assertEqual(result["dangling_navigation_links"],["CollectionsPage2.html"])
                else:
                    baseline.inspect_output(out,definitions,baseline.expected_for(definitions))

if __name__ == "__main__":
    unittest.main(verbosity=2)
