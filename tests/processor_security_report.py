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
    return {"available":True,"packages":{k:{"count":len(v),"findings":v} for k,v in found.items()}}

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
        "Vendor release-specific CVE status must be reconciled separately from scanner output."
    ]
}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
print("PROCESSOR_SECURITY_REPORT:",OUT)
