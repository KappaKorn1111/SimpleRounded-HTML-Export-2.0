#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
perf=json.loads((ROOT/"artifacts/phase3-paired-performance.json").read_text())
browser=json.loads((ROOT/"artifacts/browser-performance.json").read_text())
ratios=perf["aggregate_ratios"]
components={
  "transformation_time": {"weight":0.25,"ratio":ratios["time_ratio_original_over_hardened"]},
  "peak_memory": {"weight":0.20,"ratio":ratios["rss_ratio_original_over_hardened"]},
  "html_css_bytes": {"weight":0.15,"ratio":ratios["html_css_bytes_ratio_original_over_hardened"]},
  "browser_rendering": {"weight":0.20,"ratio":browser["ratio_original_over_hardened"]},
  "reliability": {"weight":0.20,"ratio":1.0}
}
weighted=sum(v["weight"]*v["ratio"] for v in components.values())
report={
 "method":"Weighted sum of original/candidate ratios using the predeclared project weights; reliability is conservatively held at 1.0 because the known empty-gallery baseline defect is preserved rather than counted as a candidate improvement.",
 "components":components,
 "weighted_engineering_score":weighted,
 "target":1.58,
 "target_met":weighted>=1.58,
 "secured_runtime_overhead_ratio":ratios["secured_overhead_vs_hardened"],
 "note":"The 58% objective is informational for Phase 3 performance; reliability regression would independently block release."
}
out=ROOT/"artifacts/phase3-improvement-score.json"
out.write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
