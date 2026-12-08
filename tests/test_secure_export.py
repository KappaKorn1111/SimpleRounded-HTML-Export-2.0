import sys
import subprocess
import socket
import time
import statistics
import json
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from secure_export import export, DEFAULTS, ExportError
import run_baseline as baseline

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.parent = Path(self.tmp.name)
        self.xml = (baseline.ROOT/"tests/fixtures/xml/single-image.xml").read_bytes()

    def reject(self, data, code, params=None):
        before = set(self.parent.iterdir())
        with self.assertRaises(ExportError) as error:
            export(data, self.parent, params)
        self.assertEqual(error.exception.code, code)
        self.assertEqual(before, set(self.parent.iterdir()))

    def test_valid_export(self):
        self.assertTrue((export(self.xml,self.parent)/"index.html").is_file())

    def test_sec01(self):
        secret = self.parent/"secret"
        secret.write_text("private-canary")
        self.reject(f'<!DOCTYPE collections [<!ENTITY x SYSTEM "{secret.as_uri()}">]><collections>&x;</collections>'.encode(), "DTD")

    def test_sec02(self):
        dtd = self.parent/"external.dtd"
        dtd.write_text('<!ENTITY x "canary">')
        self.reject(f'<!DOCTYPE collections [<!ENTITY % x SYSTEM "{dtd.as_uri()}">%x;]><collections/>'.encode(), "DTD")

    def test_sec03(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1",0))
            listener.listen()
            listener.settimeout(0.2)
            port = listener.getsockname()[1]
            with socket.create_connection(("127.0.0.1",port),timeout=1):
                connection, _ = listener.accept()
                connection.close()
            self.reject(f'<!DOCTYPE collections SYSTEM "http://127.0.0.1:{port}/test"><collections/>'.encode(), "DTD")
            with self.assertRaises(TimeoutError):
                listener.accept()

    def test_socket_policy(self):
        import os
        code = """import socket, errno
from pathlib import Path
from linux_confinement import confine_writes, deny_sockets
for family, kind in ((socket.AF_INET,socket.SOCK_STREAM),(socket.AF_INET,socket.SOCK_DGRAM),(socket.AF_UNIX,socket.SOCK_STREAM)):
    with socket.socket(family,kind):
        pass
confine_writes(Path.cwd())
deny_sockets()
for family, kind in ((socket.AF_INET,socket.SOCK_STREAM),(socket.AF_INET,socket.SOCK_DGRAM),(socket.AF_UNIX,socket.SOCK_STREAM)):
    try:
        socket.socket(family,kind)
    except OSError as exc:
        assert exc.errno == errno.EPERM, exc
    else:
        raise AssertionError("socket creation unexpectedly allowed")
"""
        env = {"PATH":"/usr/bin:/bin","PYTHONPATH":str(baseline.ROOT/"scripts")}
        subprocess.run([sys.executable,"-c",code],cwd=self.parent,env=env,check=True)

    def test_os_confinement(self):
        inside = self.parent/"inside"
        inside.mkdir()
        outside = self.parent/"sentinel"
        outside.write_text("unchanged")
        (inside/"link").symlink_to(outside)
        code = """from linux_confinement import confine_writes
from pathlib import Path
import sys
root, outside = map(Path,sys.argv[1:])
confine_writes(root)
(root/'allowed').write_text('ok')
for target in (outside, root/'link', root/'../escape'):
    try:
        target.write_text('bad')
    except PermissionError:
        continue
    raise AssertionError('write escaped confinement')
"""
        import os
        env = {**os.environ,"PYTHONPATH":str(baseline.ROOT/"scripts")}
        subprocess.run([sys.executable,"-c",code,str(inside),str(outside)],env=env,check=True)
        self.assertEqual(outside.read_text(),"unchanged")
        self.assertFalse((self.parent/"escape").exists())

    def test_limits(self):
        self.reject(b" "*(16*1024*1024+1), "INPUT_LIMIT")
        self.reject(b"<collections>"+b"".join(f"<collection><fileName>c{i}</fileName></collection>".encode() for i in range(501))+b"</collections>", "GALLERY_LIMIT")

    def test_sec04(self):
        self.reject(self.xml.replace(b"<fileName>one</fileName>",b"<fileName>../escape</fileName>"), "INVALID_PATH")

    def test_sec05(self):
        self.reject(self.xml.replace(b"<fileName>one</fileName>",b"<fileName>/tmp/escape</fileName>"), "INVALID_PATH")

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
                self.reject(self.xml,"INVALID_URL",{"homepageUrl":url})

    def test_sec08(self):
        self.reject(self.xml.replace(b'fileName="image-001.svg"',b'fileName="../escape.svg"'), "INVALID_PATH")

    def test_parameters(self):
        self.reject(self.xml,"INVALID_PARAMETER",{"background":"red; background:url(http://example.org)"})
        self.reject(self.xml,"INVALID_PARAMETER",{"thumbnailsPerPage":"0"})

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
                (out / ".sr-media.json").unlink()
                if name=="empty-gallery":
                    result = baseline.inspect_empty_gallery(out,1)
                    self.assertEqual(result["dangling_navigation_links"],["CollectionsPage2.html"])
                else:
                    baseline.inspect_output(out,definitions,baseline.expected_for(definitions))

if __name__ == "__main__":
    unittest.main(verbosity=2)
