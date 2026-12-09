#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/artifacts"

docker run --rm -i --shm-size=256m \
  -v "$ROOT:/workspace:ro" \
  -v "$ROOT/artifacts:/artifacts" \
  opensuse/leap:15.0 bash -s <<'INNER'
set -euo pipefail
export LANG=C.UTF-8
export QT_QPA_PLATFORM=xcb
export QT_OPENGL=software
export LIBGL_ALWAYS_SOFTWARE=1
export QTWEBENGINE_CHROMIUM_FLAGS=--disable-gpu
zypper --non-interactive rr -a >/dev/null 2>&1 || true
zypper --non-interactive ar -G https://download.opensuse.org/distribution/leap/15.0/repo/oss/ leap15-oss
zypper --non-interactive refresh
zypper --non-interactive --no-gpg-checks install --no-recommends \
  digikam showfoto kipi-plugins libxml2 libxslt1 xorg-x11-server dbus-1-x11 \
  python3 xdotool openbox >/tmp/legacy-install.log 2>&1 || { cat /tmp/legacy-install.log; exit 1; }
for cmd in showfoto digikam Xvfb xdotool openbox python3; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "LEGACY_DEPENDENCY_MISSING: $cmd" >&2
    rpm -qa | grep -Ei 'digikam|showfoto|kipi|xorg|xvfb|xdotool|python3' | sort >&2 || true
    exit 1
  fi
done

export XDG_DATA_HOME=/tmp/legacy-xdg-data
export XDG_CONFIG_HOME=/tmp/legacy-xdg-config
export XDG_CACHE_HOME=/tmp/legacy-xdg-cache
export XDG_RUNTIME_DIR=/tmp/legacy-runtime
mkdir -p "$XDG_DATA_HOME/digikam/themes/SimpleRounded" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
printf '[System]\\nsoftwareOpenGL=true\\n' >"$XDG_CONFIG_HOME/digikam_systemrc"
THEME="$XDG_DATA_HOME/digikam/themes/SimpleRounded"
cp /workspace/SimpleRounded/SimpleRounded.desktop "$THEME/SimpleRounded.desktop"
cp /workspace/SimpleRounded/niftyCorners.css "$THEME/niftyCorners.css"
cp /workspace/SimpleRounded/niftycube.js "$THEME/niftycube.js"
if test -f /workspace/SimpleRounded/preview.png; then
  cp /workspace/SimpleRounded/preview.png "$THEME/preview.png"
elif test -f /usr/share/digikam/themes/simplerounded/preview.png; then
  cp /usr/share/digikam/themes/simplerounded/preview.png "$THEME/preview.png"
fi

mkdir -p /tmp/legacy-input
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
root=Path("/tmp/legacy-input")
for name in ("alpha.png","beta space.png","gamma.png","unicodé-δ.png"):
    (root/name).write_bytes(png)
    assert (root/name).stat().st_size == len(png)
PY

write_config() {
  local dest="$1"
  cat >"$XDG_CONFIG_HOME/digikamrc" <<EOF
[General Settings]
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
destUrl=file://$dest
openInBrowser=0
imageSelectionTitle=Legacy Host Unicode Δ

[Theme SimpleRounded.desktop]
titlebar=Legacy Host Gallery
thumbnailsPerPage=2
homepage=Home
homepageUrl=https://example.invalid/
background=#3e674c
content-bgc=#d8ffd3
listBackground=#78ca97
navigationColor=#a7dccf
thumbBorderColor=#41696d
urlColor=#519e64
EOF
  # Also provide the historically common lowercase group in case this package build uses it.
  cat >>"$XDG_CONFIG_HOME/digikamrc" <<EOF

[general]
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
destUrl=file://$dest
openInBrowser=0
imageSelectionTitle=Legacy Host Unicode Δ
EOF
}

run_showfoto_gallery() {
  local mode="$1" template="$2" dest="$3"
  rm -rf "$dest"
  cp "$template" "$THEME/template.xsl"
  write_config "$dest"
  rm -f /tmp/showfoto.log /tmp/xvfb.log
  Xvfb :99 -screen 0 1280x1024x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
  local xvfb=$!
  export DISPLAY=:99
  export LEGACY_DEST="$dest"
  sleep 1

  set +e
  dbus-run-session -- bash -s <<'GUI'
set -eEuo pipefail
openbox --sm-disable >/tmp/openbox.log 2>&1 &
wm=$!
sleep 1
trap 'rc=$?; echo "LEGACY_GUI_STEP_FAILED: rc=$rc command=$BASH_COMMAND" >&2; echo "LEGACY_VISIBLE_WINDOWS:" >&2; xdotool search --onlyvisible --name ".*" getwindowname >&2 || true; exit "$rc"' ERR
showfoto \
  /tmp/legacy-input/alpha.png \
  "/tmp/legacy-input/beta space.png" \
  /tmp/legacy-input/gamma.png \
  "/tmp/legacy-input/unicodé-δ.png" >/tmp/showfoto.log 2>&1 &
app=$!
cleanup() {
  kill "$wm" 2>/dev/null || true
  wait "$wm" 2>/dev/null || true
  kill "$app" 2>/dev/null || true
  wait "$app" 2>/dev/null || true
}
trap cleanup EXIT

win=""
for i in $(seq 1 80); do
  win=$(xdotool search --onlyvisible --name '[Ss]how[Ff]oto' 2>/dev/null | head -1 || true)
  test -n "$win" && break
  if ! kill -0 "$app" 2>/dev/null; then
    set +e
    wait "$app"
    app_rc=$?
    set -e
    echo "LEGACY_SHOWFOTO_EXITED_BEFORE_WINDOW: rc=$app_rc" >&2
    cat /tmp/showfoto.log >&2 || true
    exit 24
  fi
  sleep 0.5
done
if test -z "$win"; then
  echo "LEGACY_SHOWFOTO_WINDOW_NOT_FOUND" >&2
  ps -p "$app" -o pid,ppid,state,etime,args >&2 || true
  echo "LEGACY_ALL_X11_WINDOWS:" >&2
  xdotool search --name '.*' getwindowname >&2 || true
  echo "LEGACY_VISIBLE_X11_WINDOWS:" >&2
  xdotool search --onlyvisible --name '.*' getwindowname >&2 || true
  cat /tmp/showfoto.log >&2 || true
  echo "LEGACY_WINDOW_MANAGER_LOG:" >&2
  cat /tmp/openbox.log >&2 || true
  echo "LEGACY_PROCESS_WAIT_CHANNELS:" >&2
  for task in /proc/"$app"/task/*/wchan; do
    test -r "$task" && { printf '%s: ' "$task" >&2; cat "$task" >&2; echo >&2; }
  done
  exit 23
fi
echo "LEGACY_SHOWFOTO_WINDOW_ID=$win"
xdotool windowactivate --sync "$win"
# Dismiss optional nonfatal splash/repository dialogs, then invoke the 5.9 shortcut.
xdotool key Escape || true
sleep 0.5
xdotool key --window "$win" ctrl+alt+shift+h

wiz=""
for i in $(seq 1 80); do
  wiz=$(xdotool search --onlyvisible --name 'Create HTML Gallery' 2>/dev/null | head -1 || true)
  test -n "$wiz" && break
  sleep 0.5
done
if test -z "$wiz"; then
  echo "LEGACY_WIZARD_NOT_FOUND: ShowFoto HTML Gallery command did not open wizard" >&2
  xdotool search --onlyvisible --name '.*' getwindowname >&2 || true
  cat /tmp/showfoto.log >&2 || true
  exit 22
fi
echo "LEGACY_WIZARD_WINDOW_ID=$wiz"
xdotool windowactivate --sync "$wiz"

# Intro -> Selection -> Theme -> Parameters -> Image Settings -> Output -> Final.
for page in 1 2 3 4 5 6; do
  xdotool key --window "$wiz" alt+n
  sleep 1
done

for i in $(seq 1 160); do
  test -s "$LEGACY_DEST/index.html" && test -s "$LEGACY_DEST/gallery.xml" && exit 0
  sleep 0.5
done
echo "HTML Gallery output was not produced" >&2
xdotool getwindowname "$wiz" >&2 || true
cat /tmp/showfoto.log >&2 || true
exit 1
GUI
  rc=$?
  set -e
  kill "$xvfb" 2>/dev/null || true
  wait "$xvfb" 2>/dev/null || true
  if test "$rc" -ne 0; then
    echo "LEGACY_GUI_AUTOMATION_FAILED: mode=$mode rc=$rc" >&2
    echo "--- showfoto log ---" >&2
    cat /tmp/showfoto.log >&2 || true
    echo "--- xvfb log ---" >&2
    cat /tmp/xvfb.log >&2 || true
    exit "$rc"
  fi

  python3 - "$mode" "$dest" <<'PY'
import json,sys
from pathlib import Path
import xml.etree.ElementTree as ET
mode=sys.argv[1]; root=Path(sys.argv[2])
xml=ET.parse(root/"gallery.xml").getroot()
images=xml.findall(".//image")
refs=[]
for image in images:
    for tag in ("full","thumbnail","original"):
        node=image.find(tag)
        if node is not None and node.get("fileName"):
            refs.append((tag,node.get("fileName")))
collections=xml.findall("collection")
slug=collections[0].findtext("fileName") if collections else None
missing=[]
for tag,ref in refs:
    p=root/slug/ref if slug else root/ref
    if not p.exists(): missing.append(str(p.relative_to(root)))
html=sorted(root.rglob("*.html"))
report={
 "mode":mode,
 "collections":len(collections),
 "images":len(images),
 "collection_slug":slug,
 "html_files":[str(p.relative_to(root)) for p in html],
 "theme_copy_exists":(root/"SimpleRounded/template.xsl").is_file(),
 "layout_css_exists":(root/"SimpleRounded/layout.css").is_file(),
 "secondary_output_count":max(0,len(html)-1),
 "media_refs":refs,
 "missing_media_refs":missing,
 "pagination_present":any("Page2.html" in str(p) for p in html),
 "unicode_or_space_ref_seen":any((" " in ref or any(ord(c)>127 for c in ref)) for _,ref in refs),
 "gallery_xml_contains_unicode":any(ord(c)>127 for c in (root/"gallery.xml").read_text(encoding="utf-8",errors="replace")),
}
assert report["images"]==4, report
assert report["theme_copy_exists"] and report["layout_css_exists"], report
assert report["secondary_output_count"]>=4, report
assert report["pagination_present"], report
assert not missing, report
Path(f"/artifacts/legacy-host-{mode}.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(report,indent=2,ensure_ascii=False))
PY
}

run_showfoto_gallery original /workspace/SimpleRounded/template.xsl /tmp/out-original
run_showfoto_gallery hardened /workspace/SimpleRounded/template-hardened.xsl /tmp/out-hardened

python3 - <<'PY'
import configparser,json,os,re,subprocess
from pathlib import Path
desktop=Path("/tmp/legacy-xdg-data/digikam/themes/SimpleRounded/SimpleRounded.desktop")
cp=configparser.ConfigParser(interpolation=None)
cp.optionxform=str
cp.read(desktop,encoding="utf-8")
params=[]
for section in cp.sections():
    prefix="X-HTMLExport Parameter "
    if section.startswith(prefix):
        params.append({
          "name":section[len(prefix):],
          "type":cp[section].get("Type"),
          "default":cp[section].get("Default",""),
          "min":cp[section].get("Min"),
          "max":cp[section].get("Max")
        })
packages={}
for line in subprocess.check_output(["rpm","-qa","--qf","%{NAME}=%{VERSION}-%{RELEASE}\\n"],text=True).splitlines():
    if re.search(r"^(digikam|showfoto|kipi-plugins|libKF5Kipi|libkipi|libxml2|libxslt|libQt5Core|libKF5)",line,re.I):
        k,v=line.split("=",1); packages[k]=v
env={**os.environ,"QT_QPA_PLATFORM":"offscreen"}
original=json.loads(Path("/artifacts/legacy-host-original.json").read_text())
hardened=json.loads(Path("/artifacts/legacy-host-hardened.json").read_text())
report={
 "distribution":"openSUSE Leap 15.0",
 "packages":packages,
 "digikam_version":subprocess.run(["digikam","--version"],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env).stdout.strip(),
 "showfoto_version":subprocess.run(["showfoto","--version"],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env).stdout.strip(),
 "theme_directory":"/tmp/legacy-xdg-data/digikam/themes/SimpleRounded",
 "theme_internal_name":"SimpleRounded.desktop",
 "theme_parameter_contract":params,
 "original":original,
 "hardened":hardened,
 "output_structure_compatible":(
   original["images"]==hardened["images"] and
   original["collections"]==hardened["collections"] and
   original["pagination_present"]==hardened["pagination_present"] and
   original["secondary_output_count"]==hardened["secondary_output_count"]
 ),
 "host_security":{
   "standalone_sandbox_invoked":False,
   "xml_parser":"digiKam 5.9 GalleryGenerator uses xmlParseFile",
   "xslt_parser":"digiKam 5.9 GalleryGenerator uses xsltParseStylesheetFile",
   "xslt_execution":"xsltApplyStylesheet with exsltRegisterAll",
   "status":"Legacy host actually executed; standalone Landlock/seccomp protections do not apply to this host code path."
 }
}
expected={"titlebar","thumbnailsPerPage","homepage","homepageUrl","background","content-bgc","listBackground","navigationColor","thumbBorderColor","urlColor"}
assert "5.9.0" in (report["digikam_version"]+" "+json.dumps(packages)), report
assert report["output_structure_compatible"], report
assert {p["name"] for p in params}==expected, params
Path("/artifacts/legacy-kipi-integration.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(report,indent=2,ensure_ascii=False))
PY
INNER

for evidence in   "$ROOT/artifacts/legacy-host-original.json"   "$ROOT/artifacts/legacy-host-hardened.json"   "$ROOT/artifacts/legacy-kipi-integration.json"; do
  test -s "$evidence" || { echo "ERROR: mandatory legacy evidence missing: $evidence" >&2; exit 1; }
  python3 -m json.tool "$evidence" >/dev/null
  echo "LEGACY_EVIDENCE_OK: $evidence"
done
