#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/artifacts"
rm -f "$ROOT/artifacts/legacy-digikam-multialbum.json" "$ROOT/artifacts/legacy-digikam-multialbum-"*.png 2>/dev/null || true

docker run --rm -i --shm-size=256m \
  -v "$ROOT:/workspace:ro" \
  -v "$ROOT/artifacts:/artifacts" \
  opensuse/leap:15.0 bash -s <<'INNER'
set -euo pipefail
export LANG=C.UTF-8
zypper --non-interactive rr -a >/dev/null 2>&1 || true
zypper --non-interactive ar -G https://download.opensuse.org/distribution/leap/15.0/repo/oss/ leap15-oss
zypper --non-interactive refresh >/tmp/zypper-refresh.log 2>&1
zypper --non-interactive --no-gpg-checks install --no-recommends \
  digikam showfoto kipi-plugins libxml2 libxslt1 xorg-x11-server dbus-1-x11 \
  python3 xdotool sqlite3 ImageMagick >/tmp/legacy-multi-install.log 2>&1 || {
    cat /tmp/legacy-multi-install.log >&2
    exit 1
  }

export XDG_DATA_HOME=/tmp/dk-xdg-data
export XDG_CONFIG_HOME=/tmp/dk-xdg-config
export XDG_CACHE_HOME=/tmp/dk-xdg-cache
export XDG_RUNTIME_DIR=/tmp/dk-runtime
mkdir -p "$XDG_DATA_HOME/digikam/themes/SimpleRounded" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
THEME="$XDG_DATA_HOME/digikam/themes/SimpleRounded"
cp /workspace/SimpleRounded/SimpleRounded.desktop "$THEME/SimpleRounded.desktop"
cp /workspace/SimpleRounded/template-hardened.xsl "$THEME/template.xsl"
cp /workspace/SimpleRounded/niftyCorners.css "$THEME/niftyCorners.css"
cp /workspace/SimpleRounded/niftycube.js "$THEME/niftycube.js"
if test -f /workspace/SimpleRounded/preview.png; then
  cp /workspace/SimpleRounded/preview.png "$THEME/preview.png"
elif test -f /usr/share/digikam/themes/simplerounded/preview.png; then
  cp /usr/share/digikam/themes/simplerounded/preview.png "$THEME/preview.png"
fi

COLLECTION=/tmp/digikam-collection
DBDIR=/tmp/digikam-db
OUT=/tmp/digikam-multi-output
mkdir -p "$COLLECTION/Album One" "$COLLECTION/Album Two" "$DBDIR"
rm -rf "$OUT"
python3 - <<'PY'
import struct
import zlib
from pathlib import Path
def chunk(kind, body):
    return struct.pack("!I",len(body))+kind+body+struct.pack("!I",zlib.crc32(kind+body)&0xffffffff)
png=(b"\\x89PNG\\r\\n\\x1a\\n"
     +chunk(b"IHDR",struct.pack("!2I5B",8,8,8,2,0,0,0))
     +chunk(b"IDAT",zlib.compress(b"".join(b"\\x00"+b"\\xff\\x80\\x20"*8 for _ in range(8))))
     +chunk(b"IEND",b""))
root=Path("/tmp/digikam-collection")
for rel in ("Album One/alpha.png","Album One/beta space.png","Album Two/gamma.png","Album Two/unicodé-δ.png"):
    (root/rel).write_bytes(png)
    assert (root/rel).stat().st_size == len(png)
PY

cat >"$XDG_CONFIG_HOME/digikamrc" <<EOF
[General Settings]
Version=5.9.0
Locale=UTF-8
theme=SimpleRounded.desktop
useOriginalImageAsFullImage=false
fullResize=true
fullSize=640
fullFormat=1
fullQuality=90
copyOriginalImage=true
thumbnailSize=120
thumbnailFormat=1
thumbnailQuality=90
thumbnailSquare=true
destUrl=file://$OUT
openInBrowser=0
imageSelectionTitle=Legacy Multi Album

[Album Settings]
InitializedForTest=true

[Theme SimpleRounded.desktop]
titlebar=Legacy Multi Album
thumbnailsPerPage=1
homepage=Home
homepageUrl=https://example.invalid/
background=#3e674c
content-bgc=#d8ffd3
listBackground=#78ca97
navigationColor=#a7dccf
thumbBorderColor=#41696d
urlColor=#519e64
EOF

Xvfb :98 -screen 0 1280x1024x24 -nolisten tcp >/tmp/dk-xvfb.log 2>&1 &
XVFB=$!
trap 'kill "$XVFB" 2>/dev/null || true' EXIT
export DISPLAY=:98
sleep 1

dbus-run-session -- bash -s <<'GUI'
set -euo pipefail
export DISPLAY=:98
run_app() {
  digikam --database-directory /tmp/digikam-db >/tmp/digikam-main.log 2>&1 &
  APP=$!
  WIN=""
  for i in $(seq 1 100); do
    WIN=$(xdotool search --onlyvisible --name 'digiKam' 2>/dev/null | head -1 || true)
    test -n "$WIN" && break
    xdotool key Escape >/dev/null 2>&1 || true
    sleep 0.5
  done
  test -n "$WIN" || { cat /tmp/digikam-main.log >&2; return 1; }
}
stop_app() {
  kill "\${APP:-}" 2>/dev/null || true
  wait "\${APP:-}" 2>/dev/null || true
}

run_app
sleep 3
import -window root /artifacts/legacy-digikam-multialbum-initial.png >/dev/null 2>&1 || true
stop_app

DB=/tmp/digikam-db/digikam4.db
test -s "$DB"
sqlite3 "$DB" "SELECT name FROM sqlite_master WHERE type='table' AND name='AlbumRoots';" | grep -qx AlbumRoots
sqlite3 "$DB" "DELETE FROM AlbumRoots; INSERT INTO AlbumRoots(type,label,status,identifier,specificPath) VALUES(1,'LegacyRoot',0,'volumeid:?path=/tmp/digikam-collection','/');"

run_app
for i in $(seq 1 120); do
  ALBUMS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM Albums WHERE relativePath IN ('/Album One','/Album Two');" 2>/dev/null || echo 0)
  IMAGES=$(sqlite3 "$DB" "SELECT COUNT(*) FROM Images WHERE status=1;" 2>/dev/null || echo 0)
  if test "$ALBUMS" -ge 2 && test "$IMAGES" -ge 4; then break; fi
  xdotool key --window "$WIN" F5 >/dev/null 2>&1 || true
  sleep 0.5
done
test "\${ALBUMS:-0}" -ge 2 || { sqlite3 "$DB" "SELECT id,albumRoot,relativePath FROM Albums;" >&2; cat /tmp/digikam-main.log >&2; exit 1; }
test "\${IMAGES:-0}" -ge 4 || { sqlite3 "$DB" "SELECT id,album,name,status FROM Images;" >&2; cat /tmp/digikam-main.log >&2; exit 1; }
import -window root /artifacts/legacy-digikam-multialbum-scanned.png >/dev/null 2>&1 || true

xdotool windowactivate --sync "$WIN"
xdotool key Escape >/dev/null 2>&1 || true
xdotool key --window "$WIN" ctrl+alt+shift+h

WIZ=""
for i in $(seq 1 80); do
  WIZ=$(xdotool search --onlyvisible --name 'Create HTML Gallery' 2>/dev/null | head -1 || true)
  test -n "$WIZ" && break
  sleep 0.5
done
if test -z "$WIZ"; then
  echo "LEGACY_WIZARD_NOT_FOUND: digiKam HTML Gallery command did not open wizard" >&2
  xdotool search --onlyvisible --name '.*' getwindowname >&2 || true
  cat /tmp/digikam-main.log >&2 || true
  exit 22
fi
xdotool windowactivate --sync "$WIZ"
import -window root /artifacts/legacy-digikam-multialbum-intro.png >/dev/null 2>&1 || true

xdotool key --window "$WIZ" alt+c
xdotool key --window "$WIZ" Home
xdotool key --window "$WIZ" alt+n
sleep 1
import -window root /artifacts/legacy-digikam-multialbum-selection-before.png >/dev/null 2>&1 || true

xdotool key --window "$WIZ" Tab
xdotool key --window "$WIZ" Home
for i in $(seq 1 8); do
  xdotool key --window "$WIZ" space
  xdotool key --window "$WIZ" Down
done
import -window root /artifacts/legacy-digikam-multialbum-selection-after.png >/dev/null 2>&1 || true
xdotool key --window "$WIZ" alt+n
sleep 1
for page in 1 2 3 4 5; do
  xdotool key --window "$WIZ" alt+n
  sleep 1
done
for i in $(seq 1 180); do
  test -s /tmp/digikam-multi-output/index.html && test -s /tmp/digikam-multi-output/gallery.xml && break
  sleep 0.5
done
test -s /tmp/digikam-multi-output/index.html || {
  import -window root /artifacts/legacy-digikam-multialbum-failure.png >/dev/null 2>&1 || true
  cat /tmp/digikam-main.log >&2
  exit 1
}
test -s /tmp/digikam-multi-output/gallery.xml
stop_app
GUI

python3 - <<'PY'
import json, xml.etree.ElementTree as ET
from pathlib import Path
root=Path("/tmp/digikam-multi-output")
xml=ET.parse(root/"gallery.xml").getroot()
collections=xml.findall("collection")
report={
  "host":"digiKam 5.9.0 main application",
  "collections":len(collections),
  "collection_names":[c.findtext("name") for c in collections],
  "collection_file_names":[c.findtext("fileName") for c in collections],
  "images_per_collection":[len(c.findall("image")) for c in collections],
  "html_files":sorted(str(p.relative_to(root)) for p in root.rglob("*.html")),
  "pagination_present":any("Page2.html" in str(p) for p in root.rglob("*.html")),
  "missing_refs":[],
}
for c in collections:
    slug=c.findtext("fileName")
    for image in c.findall("image"):
        for tag in ("full","thumbnail","original"):
            node=image.find(tag)
            if node is not None and node.get("fileName"):
                target=root/slug/node.get("fileName")
                if not target.exists(): report["missing_refs"].append(str(target.relative_to(root)))
assert len(collections)>=2, report
assert all(n>=1 for n in report["images_per_collection"]), report
assert not report["missing_refs"], report
Path("/artifacts/legacy-digikam-multialbum.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(report,indent=2,ensure_ascii=False))
PY
INNER

test -s "$ROOT/artifacts/legacy-digikam-multialbum.json"
python3 -m json.tool "$ROOT/artifacts/legacy-digikam-multialbum.json" >/dev/null
echo "LEGACY_MULTIALBUM_EVIDENCE_OK: $ROOT/artifacts/legacy-digikam-multialbum.json"
