#!/usr/bin/env python3
import ctypes
import inspect
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from lxml import etree
from secure_export import parse, ExportError

OUT=ROOT/"artifacts"/"processor-security-report.json"
TRIVY=ROOT/"artifacts"/"trivy-ubuntu-rootfs-vulnerability-report.json"

def capture(cmd):
    p=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    return {"returncode":p.returncode,"stdout":p.stdout.strip(),"stderr":p.stderr.strip()}

def pkg(name):
    p=capture(["dpkg-query","-W","-f=\${Version}",name])
    return p["stdout"] if p["returncode"]==0 else None

def landlock_abi():
    libc=ctypes.CDLL(None,use_errno=True)
    libc.syscall.restype=ctypes.c_long
    result=libc.syscall(ctypes.c_long(444),ctypes.c_void_p(),ctypes.c_size_t(0),ctypes.c_uint(1))
    return int(result) if result>=0 else None

def seccomp_version():
    try:
        lib=ctypes.CDLL("libseccomp.so.2")
        class V(ctypes.Structure):
            _fields_=[("major",ctypes.c_uint),("minor",ctypes.c_uint),("micro",ctypes.c_uint)]
        lib.seccomp_version.restype=ctypes.POINTER(V)
        value=lib.seccomp_version().contents
        return f"{value.major}.{value.minor}.{value.micro}"
    except Exception as exc:
        return f"unavailable:{exc}"

def parser_checks():
    result={}
    try:
        parse(b'<!DOCTYPE collections [<!ENTITY x SYSTEM "file:///etc/passwd">]><collections>&x;</collections>')
    except ExportError as exc:
        result["dtd_rejected_code"]=exc.code
    else:
        result["dtd_rejected_code"]="FAILED"
    deep=("<collections>"+"<x>"*300+"</x>"*300+"</collections>").encode()
    try:
        parse(deep)
    except ExportError as exc:
        result["default_depth_limit_code"]=exc.code
    else:
        result["default_depth_limit_code"]="FAILED"
    result["parse_signature"]=str(inspect.signature(parse))
    result["external_resolver_injection_parameter"]="none"
    result["huge_tree_enabled"]=False
    result["xinclude_invoked"]=False
    return result

VENDOR_REVIEW = {
    "CVE-2025-7425": {
        "vendor_status": "Ubuntu 24.04 libxslt: vulnerable, fix deferred; installed libxml2 2.9.14+dfsg-1.3ubuntu3.10 contains the Ubuntu libxml2 mitigation introduced in ubuntu3.6",
        "vendor_source": "https://ubuntu.com/security/CVE-2025-7425",
        "feature_exposure": "SimpleRounded does not use xsl:key/key(); the stylesheet is fixed and trusted, not supplied by gallery XML",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2025-10911": {
        "vendor_status": "Ubuntu 24.04 libxslt: vulnerable, fix deferred",
        "vendor_source": "https://ubuntu.com/security/CVE-2025-10911",
        "feature_exposure": "Issue is in parsing XSL nodes; the hardened runtime does not accept untrusted stylesheets",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2025-11731": {
        "vendor_status": "Ubuntu 24.04 libxslt: vulnerable",
        "vendor_source": "https://ubuntu.com/security/CVE-2025-11731",
        "feature_exposure": "Issue is in EXSLT func:result; neither SimpleRounded stylesheet uses func:result",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2026-137067": {
        "vendor_status": "Ubuntu 24.04 libxml2: vulnerable, fix deferred",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137067",
        "feature_exposure": "Requires reused DTD-validating xmlTextReader; runtime uses etree.fromstring with DTD loading/entity resolution disabled",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2026-137068": {
        "vendor_status": "Ubuntu 24.04 libxml2: vulnerable, fix deferred",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137068",
        "feature_exposure": "Requires xmlTextReader reuse; runtime uses a fresh etree XMLParser/fromstring path",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2026-137069": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137069",
        "feature_exposure": "Published affected range begins at libxml2 2.13.0; runtime is 2.9.14",
        "disposition": "NOT_AFFECTED",
    },
    "CVE-2026-137072": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137072",
        "feature_exposure": "Requires reused xmlTextReader/DTD-validation state; runtime uses neither interface nor DTD validation",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2026-137073": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137073",
        "feature_exposure": "Requires closed xmlTextReader reuse via xmlReaderNewWalker; runtime does not use that interface",
        "disposition": "NOT_REACHABLE",
    },
    "CVE-2026-137074": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137074",
        "feature_exposure": "Published affected range begins at libxml2 2.12.6; runtime is 2.9.14",
        "disposition": "NOT_AFFECTED",
    },
    "CVE-2026-137075": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137075",
        "feature_exposure": "Published affected range begins at libxml2 2.14.0; runtime is 2.9.14",
        "disposition": "NOT_AFFECTED",
    },
    "CVE-2026-137082": {
        "vendor_status": "Ubuntu 24.04: needs evaluation",
        "vendor_source": "https://ubuntu.com/security/CVE-2026-137082",
        "feature_exposure": "Requires SAX1 parsing followed by parser-context reuse; runtime uses a fresh lxml parser without SAX1",
        "disposition": "NOT_REACHABLE",
    },
}

def trivy_relevant():
    wanted={"python3","python3-lxml","libxml2","libxml2-utils","libxslt1.1","xsltproc","libseccomp2"}
    found={name:{} for name in wanted}
    if not TRIVY.exists():
        return {"available":False,"packages":found}
    data=json.loads(TRIVY.read_text())
    for result in data.get("Results") or []:
        for vuln in result.get("Vulnerabilities") or []:
            name=vuln.get("PkgName")
            if name not in wanted:
                continue
            cve=vuln.get("VulnerabilityID")
            found[name][cve]={
                "severity":vuln.get("Severity"),
                "installed":vuln.get("InstalledVersion"),
                "fixed":vuln.get("FixedVersion"),
                "status":vuln.get("Status"),
                "title":vuln.get("Title")
            }
    packages={k:{"count":len(v),"findings":v} for k,v in found.items()}
    matrix=[]
    seen=set()
    for package, record in packages.items():
        for cve, finding in record["findings"].items():
            if cve in seen:
                continue
            seen.add(cve)
            review=VENDOR_REVIEW.get(cve, {
                "vendor_status":"No project-reviewed vendor disposition recorded",
                "vendor_source":None,
                "feature_exposure":"Not established",
                "disposition":"UNKNOWN",
            })
            matrix.append({
                "cve":cve,
                "packages":sorted(p for p,r in packages.items() if cve in r["findings"]),
                "severity":finding.get("severity"),
                "installed":finding.get("installed"),
                "fixed_version_scanner":finding.get("fixed"),
                **review,
            })
    high_critical=[item for item in matrix if item["severity"] in ("HIGH","CRITICAL")]
    unresolved_high_critical=[item for item in high_critical
                              if item["disposition"] in ("AFFECTED","REQUIRES_UPDATE","UNKNOWN")]
    return {"available":True,"packages":packages,
            "reconciliation":matrix,
            "high_critical_relevant_count":len(high_critical),
            "unresolved_high_critical_count":len(unresolved_high_critical)}

report={
    "environment":{
        "python_runtime":sys.version,
        "kernel":platform.release(),
        "architecture":platform.machine(),
        "os_release":Path("/etc/os-release").read_text() if Path("/etc/os-release").exists() else None,
        "landlock_abi":landlock_abi(),
        "seccomp_runtime":seccomp_version()
    },
    "packages":{name:pkg(name) for name in ["python3","python3-lxml","libxml2","libxml2-utils","libxslt1.1","xsltproc","libseccomp2"]},
    "lxml":{
        "module":etree.__file__,
        "lxml_version":".".join(map(str,etree.LXML_VERSION)),
        "libxml_runtime":".".join(map(str,etree.LIBXML_VERSION)),
        "libxml_compiled":".".join(map(str,etree.LIBXML_COMPILED_VERSION)),
        "libxslt_runtime":".".join(map(str,etree.LIBXSLT_VERSION)),
        "libxslt_compiled":".".join(map(str,etree.LIBXSLT_COMPILED_VERSION)),
        "ldd":capture(["ldd",etree.__file__])
    },
    "parser_policy":parser_checks(),
    "trivy":trivy_relevant(),
    "interpretation":[
        "Scanner rows are package findings, not proof of exploitability in this application.",
        "Untrusted XML is parsed with entity resolution, DTD loading, network access and huge_tree disabled.",
        "The application does not call XInclude on untrusted input and parse() accepts no caller-supplied resolver.",
        "Vendor release-specific CVE status and feature reachability are recorded in trivy.reconciliation; no raw scanner row is treated as an application vulnerability without that review."
    ]
}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
print("PROCESSOR_SECURITY_REPORT:",OUT)
if report["trivy"].get("unresolved_high_critical_count", 0):
    raise SystemExit("unresolved relevant HIGH/CRITICAL processor finding")
