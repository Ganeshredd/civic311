"""Embed explicitly selected aggregate reports in an offline dashboard."""
import argparse
import json
from pathlib import Path

def build(reports, template, output):
    data=[json.loads(p.read_text(encoding="utf-8")) for p in reports]
    if not data or any(r.get("schema_version")!=1 for r in data):
        raise ValueError("Expected one or more Civic311 aggregate schema v1 reports")
    if len({r["release_id"] for r in data})!=len(data):
        raise ValueError("Duplicate release identifiers")
    # Script-safe JSON; the rendering code uses textContent, not user-supplied HTML.
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    s=template.read_text(encoding="utf-8")
    if s.count("__DATA__")!=1: raise ValueError("Missing/duplicate template placeholder")
    output.write_text(s.replace("__DATA__",payload),encoding="utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--template",type=Path,default=Path(__file__).with_name("dashboard.template.html"))
    p.add_argument("reports",type=Path,nargs="+")
    a=p.parse_args();build(a.reports,a.template,a.output)
