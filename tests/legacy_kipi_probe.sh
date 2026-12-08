#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/artifacts"
docker run --rm \
  -v "$ROOT:/workspace:ro" \
  -v "$ROOT/artifacts:/artifacts" \
  opensuse/leap:15.0 bash -lc '
set -euo pipefail
zypper --non-interactive rr -a >/dev/null 2>&1 || true
zypper --non-interactive ar -G https://download.opensuse.org/distribution/leap/15.0/repo/oss/ leap15-oss
zypper --non-interactive refresh
zypper --non-interactive --no-gpg-checks install --no-recommends \
  digikam showfoto kipi-plugins libxml2 libxslt1 xorg-x11-server dbus-1-x11 python3 >/tmp/install.log
{
  echo "{"
  echo "  \"distribution\": \"openSUSE Leap 15.0\","
  printf "  \"packages\": %s,\n" "$(rpm -q --qf "%{NAME}=%{VERSION}-%{RELEASE}\\n" digikam kipi-plugins libxml2 libxslt1 | python3 -c "import json,sys; print(json.dumps(sys.stdin.read().splitlines()))" 2>/dev/null || printf "[]")"
  printf "  \"digikam_version_output\": %s,\n" "$(QT_QPA_PLATFORM=offscreen digikam --version 2>&1 | head -20 | python3 -c "import json,sys; print(json.dumps(sys.stdin.read()))" 2>/dev/null || printf "\"\"")"
  printf "  \"htmlgallery_files\": %s,\n" "$(rpm -ql digikam kipi-plugins | grep -Ei "htmlgallery|html.gallery|simple.?rounded" | sort -u | python3 -c "import json,sys; print(json.dumps(sys.stdin.read().splitlines()))" 2>/dev/null || printf "[]")"
  printf "  \"simple_rounded_hits\": %s,\n" "$(grep -RIl "SimpleRounded\\|Simple Rounded" /usr/share 2>/dev/null | head -100 | python3 -c "import json,sys; print(json.dumps(sys.stdin.read().splitlines()))" 2>/dev/null || printf "[]")"
  printf "  \"digikam_ldd\": %s\n" "$(ldd /usr/bin/digikam 2>/dev/null | python3 -c "import json,sys; print(json.dumps(sys.stdin.read().splitlines()))" 2>/dev/null || printf "[]")"
  echo "}"
} >/artifacts/legacy-kipi-probe.json
cat /artifacts/legacy-kipi-probe.json
test -s /artifacts/legacy-kipi-probe.json
grep -q "5.9.0" /artifacts/legacy-kipi-probe.json
grep -Eqi "htmlgallery|SimpleRounded|simple.?rounded" /artifacts/legacy-kipi-probe.json
'
