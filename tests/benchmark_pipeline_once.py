#!/usr/bin/env python3
import shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
sys.path.insert(0,str(ROOT/"tests"))
from gallery_pipeline import produce_gallery
from durable_publication import publish_durable
import run_baseline as baseline
if len(sys.argv)!=7:
    raise SystemExit("usage: benchmark_pipeline_once.py XML QUOTA PERSISTENT MEDIA SOURCE_NAME FINAL_NAME")
xml,quota,persistent,media,source_name,final_name=map(Path,sys.argv[1:5])+() if False else (Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),sys.argv[5],sys.argv[6])
source=produce_gallery(xml.read_bytes(),quota,source_name,media,baseline.PARAMS)
try:
    final=publish_durable(source,persistent,final_name)
    print(final)
finally:
    shutil.rmtree(source,ignore_errors=True)
