#!/usr/bin/env python3
import json,math,os,shutil,statistics,subprocess,sys,tempfile,time
from pathlib import Path
from lxml import etree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
import run_baseline as baseline

if len(sys.argv)!=3:
    raise SystemExit("usage: phase3_benchmark.py QUOTA_ROOT PERSISTENT_PARENT")
QUOTA=Path(sys.argv[1]).resolve()
PERSISTENT=Path(sys.argv[2]).resolve()
PERSISTENT.mkdir(parents=True,exist_ok=True)
ART=ROOT/"artifacts"/"phase3-paired-performance.json"
ASSET=baseline.IMAGE_FIXTURE

WORKLOADS=[
    {"name":"small","images":1,"repetitions":5},
    {"name":"normal","images":76,"repetitions":5},
    {"name":"1000-images","images":1000,"repetitions":3},
    {"name":"5000-images","images":5000,"repetitions":3},
]

def make_xml(count,path):
    parts=['<?xml version="1.0" encoding="UTF-8"?><collections><collection><name>Album</name><fileName>album</fileName><comment>benchmark</comment>']
    for i in range(1,count+1):
        parts.append(f'<image><title>image-{i:05d}.svg</title><description>Benchmark {i}</description><date>2026-01-01T00:00:00</date><full fileName="image-{i:05d}.svg" width="640" height="480"/><thumbnail fileName="thumb-{i:05d}.svg" width="120" height="90"/></image>')
    parts.append('</collection></collections>')
    path.write_text("".join(parts),encoding="utf-8")

def prepare_media(count,root):
    album=root/"album"; album.mkdir(parents=True)
    for i in range(1,count+1):
        for name in (f"image-{i:05d}.svg",f"thumb-{i:05d}.svg"):
            os.link(ASSET,album/name)

def file_stats(root):
    files=[p for p in root.rglob("*") if p.is_file()]
    html_css=[p for p in files if p.suffix.lower() in (".html",".css")]
    return len(files),sum(p.stat().st_size for p in files),sum(p.stat().st_size for p in html_css)

def validate_transform(root,count):
    html=list(root.rglob("*.html"))
    expected=count+math.ceil(count/int(baseline.PARAMS["thumbnailsPerPage"]))
    if len(html)!=expected or not (root/"SimpleRounded/layout.css").is_file():
        return False
    parser=etree.XMLParser(resolve_entities=False,load_dtd=False,no_network=True,recover=False)
    try:
        for page in html:
            etree.fromstring(page.read_bytes(),parser)
    except Exception:
        return False
    return True

def time_command(command,cwd=None):
    metric=Path(tempfile.mkstemp(prefix="sr-time-",suffix=".txt")[1])
    try:
        wrapped=["/usr/bin/time","-o",str(metric),"-f","%e %M"]+command
        started=time.perf_counter()
        p=subprocess.run(wrapped,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        elapsed=time.perf_counter()-started
        raw=metric.read_text().strip().split()
        return {
            "returncode":p.returncode,
            "wall_seconds":elapsed,
            "gnu_time_wall_seconds":float(raw[0]) if raw else None,
            "peak_rss_kib":int(raw[1]) if len(raw)>1 else None,
            "stderr":p.stderr[-1000:]
        }
    finally:
        metric.unlink(missing_ok=True)

def xslt_run(xml,stylesheet,count):
    out=Path(tempfile.mkdtemp(prefix="sr-xslt-"))
    try:
        (out/"SimpleRounded").mkdir()
        (out/"album").mkdir()
        for name in ("niftyCorners.css","niftycube.js"):
            shutil.copy2(ROOT/"SimpleRounded"/name,out/"SimpleRounded"/name)
        cmd=[shutil.which("xsltproc") or "xsltproc","--nonet"]
        for key,value in baseline.PARAMS.items():
            cmd+=["--stringparam",key,value]
        cmd+=["-o",str(out/"index.html"),str(stylesheet),str(xml)]
        metrics=time_command(cmd,cwd=out)
        files,bytes_,html_css=file_stats(out)
        metrics.update({"files":files,"bytes":bytes_,"html_css_bytes":html_css,"functional_success":metrics["returncode"]==0 and validate_transform(out,count)})
        return metrics
    finally:
        shutil.rmtree(out,ignore_errors=True)

def pipeline_run(xml,media,count,tag):
    name="bench-"+tag
    final=PERSISTENT/name
    if final.exists(): shutil.rmtree(final)
    cmd=["/usr/bin/python3",str(ROOT/"tests/benchmark_pipeline_once.py"),str(xml),str(QUOTA),str(PERSISTENT),str(media),"source-"+tag,name]
    metrics=time_command(cmd)
    if metrics["returncode"]!=0:
        metrics.update({"files":0,"bytes":0,"functional_success":False})
        return metrics
    files,bytes_,html_css=file_stats(final)
    ok=(final/"gallery-manifest.json").is_file() and (final/"index.html").is_file()
    metrics.update({"files":files,"bytes":bytes_,"html_css_bytes":html_css,"functional_success":ok})
    shutil.rmtree(final,ignore_errors=True)
    return metrics

def summarize(samples):
    def stat(key):
        values=[x[key] for x in samples if x.get(key) is not None]
        return {
            "median":statistics.median(values),
            "min":min(values),"max":max(values),
            "stdev":statistics.stdev(values) if len(values)>1 else 0.0
        }
    return {
        "samples":samples,
        "wall_seconds":stat("wall_seconds"),
        "peak_rss_kib":stat("peak_rss_kib"),
        "files":stat("files"),
        "bytes":stat("bytes"),
        "html_css_bytes":stat("html_css_bytes"),
        "functional_success_rate":sum(bool(x["functional_success"]) for x in samples)/len(samples),
        "execution_success_rate":sum(x["returncode"]==0 for x in samples)/len(samples)
    }

report={
    "method":{
        "runner":"GitHub Actions ubuntu-24.04",
        "same_environment":True,
        "mode_A":"original template.xsl via xsltproc --nonet",
        "mode_B":"template-hardened.xsl via same xsltproc --nonet",
        "mode_C":"complete secured worker + tmpfs bounded generation + media copy + manifest validation + durable fsynced publication",
        "timing":"GNU /usr/bin/time around each invocation; setup media/XML excluded; output validation after timed command",
        "virtual_address_space_peak":"not directly measured; hardened worker RLIMIT_AS remains 512 MiB",
        "security_overhead":"mode C wall time compared with mode B transform wall time"
    },
    "toolchain":{
        "xsltproc":subprocess.run(["xsltproc","--version"],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT).stdout.strip(),
        "python":sys.version
    },
    "workloads":{}
}
with tempfile.TemporaryDirectory(prefix="sr-bench-input-") as td:
    base=Path(td)
    for workload in WORKLOADS:
        count=workload["images"]
        xml=base/f"{count}.xml"
        media=base/f"media-{count}"
        make_xml(count,xml)
        prepare_media(count,media)
        modes={"A_original":[],"B_hardened":[],"C_secured_durable":[]}
        for rep in range(workload["repetitions"]):
            modes["A_original"].append(xslt_run(xml,ROOT/"SimpleRounded/template.xsl",count))
            modes["B_hardened"].append(xslt_run(xml,ROOT/"SimpleRounded/template-hardened.xsl",count))
            modes["C_secured_durable"].append(pipeline_run(xml,media,count,f"{count}-{rep}"))
        report["workloads"][workload["name"]]={
            "images":count,
            "repetitions":workload["repetitions"],
            **{name:summarize(samples) for name,samples in modes.items()}
        }

# Aggregate transformation-only ratios. Lower resource consumption is better.
ratios=[]
for w in report["workloads"].values():
    a=w["A_original"]; b=w["B_hardened"]
    ratios.append({
        "time_ratio_original_over_hardened":a["wall_seconds"]["median"]/b["wall_seconds"]["median"],
        "rss_ratio_original_over_hardened":a["peak_rss_kib"]["median"]/b["peak_rss_kib"]["median"],
        "html_css_bytes_ratio_original_over_hardened":a["html_css_bytes"]["median"]/b["html_css_bytes"]["median"],
        "reliability_ratio":b["functional_success_rate"]/a["functional_success_rate"] if a["functional_success_rate"] else 0,
        "secured_overhead_vs_hardened":w["C_secured_durable"]["wall_seconds"]["median"]/max(b["wall_seconds"]["median"],1e-9)
    })
report["aggregate_ratios"]={
    key:statistics.median([r[key] for r in ratios]) for key in ratios[0]
}
ART.parent.mkdir(parents=True,exist_ok=True)
ART.write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
print("PAIRED_PERFORMANCE_REPORT:",ART)
if any(v[m]["functional_success_rate"]<1 or v[m]["execution_success_rate"]<1 for v in report["workloads"].values() for m in ("A_original","B_hardened","C_secured_durable")):
    raise SystemExit("benchmark functional/execution failure")
