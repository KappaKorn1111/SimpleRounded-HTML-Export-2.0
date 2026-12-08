#!/usr/bin/env python3
"""Record whether this CI runner offers a real KIPI-capable digiKam environment."""
from __future__ import annotations
import json
import platform
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "artifacts" / "kipi-environment-report.json"

def capture(command):
    if not shutil.which(command[0]):
        return {"available": False, "exit_code": None, "stdout": "", "stderr": "command not installed"}
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return {"available": True, "exit_code": result.returncode,
            "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}

def main():
    package_names = [
        "digikam", "kipi-plugins", "libkipi-data", "libkf5kipi-data",
        "libkf6kipi-data", "libkf5kipi-dev", "libkf6kipi-dev",
    ]
    installed = {}
    candidates = {}
    for package in package_names:
        installed[package] = capture(["dpkg-query", "-W", "-f=" + "${Status} ${Version}", package])
        candidates[package] = capture(["apt-cache", "policy", package])
    search = capture(["apt-cache", "search", "kipi"])
    os_release = Path("/etc/os-release").read_text(encoding="utf-8") if Path("/etc/os-release").exists() else ""
    legacy_installed = (
        "install ok installed" in installed["digikam"]["stdout"]
        and "5.9.0" in installed["digikam"]["stdout"]
        and "install ok installed" in installed["kipi-plugins"]["stdout"]
    )
    report = {
        "environment": {
            "os": platform.platform(),
            "python": platform.python_version(),
            "os_release": os_release,
        },
        "installed_package_status": installed,
        "apt_package_candidates": candidates,
        "kipi_search": search,
        "legacy_digikam_5_9_with_kipi_plugin_installed": legacy_installed,
        "integration_status": "AVAILABLE" if legacy_installed else "BLOCKED_NO_VERIFIED_LEGACY_KIPI_HOST",
        "interpretation": (
            "This runner package inventory is not a KIPI integration test. A compatible host requires digiKam 5.9.0 plus its KIPI HTML-export plugin and a real export session. "
            "A newer digiKam package using DPlugins is not a substitute."
        ),
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("KIPI_ENVIRONMENT_REPORT: artifacts/kipi-environment-report.json")

if __name__ == "__main__":
    main()
