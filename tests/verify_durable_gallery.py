#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=2: raise SystemExit("usage: verify_durable_gallery.py GALLERY")
root=Path(sys.argv[1]).resolve(strict=True)
manifest=json.loads((root/"gallery-manifest.json").read_text())
assert manifest["schema"]==1
assert manifest["manifest"]["path"]=="gallery-manifest.json"
for item in manifest["files"]:
    path=root/item["path"]
    assert path.is_file() and not path.is_symlink(), item["path"]
    assert path.stat().st_size==item["bytes"], item["path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item["sha256"], item["path"]
print("DURABLE_GALLERY_VERIFIED:",root)
