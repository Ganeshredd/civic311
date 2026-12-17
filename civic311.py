"""Civic311: private intake, validated request-level analysis, aggregate-only output."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

REQUIRED = {"request_id", "request_status", "order_id", "order_status", "opened", "closed"}
REQUEST = {"completed", "open", "canceled"}
ORDER = {"active", "closed", "canceled"}
TRUTH = {"true": True, "false": False}
VERSION = "0.3.0"

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def clean(series):
    return series.astype("string").str.strip().replace("", pd.NA)

def mapped(series, mapping, label, allowed):
    x = clean(series)
    if not set(mapping.values()) <= allowed:
        raise ValueError(f"Invalid normalized values in {label} mapping")
    y = x.map(mapping)
    if (x.notna() & y.isna()).any():
        raise ValueError(f"Unmapped {label} labels. Review the source dictionary.")
    return y

def load_inputs(paths, config):
    """Only configured fields are retained; input workbooks never become output."""
    columns = config["columns"]
    if not REQUIRED <= set(columns) or not set(columns) <= REQUIRED | {"duplicate", "parent_id"}:
        raise ValueError("Invalid normalized column configuration")
    if len(set(columns.values())) != len(columns):
        raise ValueError("Source columns must map unambiguously")
    hashes = config.get("expected_sha256")
    seen = set()
    frames, manifest = [], []
    for path in map(Path, paths):
        h = digest(path)
        if h in seen:
            raise ValueError("Duplicate input bytes")
        if hashes is not None and h not in hashes:
            raise ValueError("Unexpected source digest")
        seen.add(h)
        opts = {"header": config.get("header_row", 0), "dtype": str}
        if path.suffix.lower() == ".xlsx":
            raw = pd.read_excel(path, **opts)
        elif path.suffix.lower() == ".csv":
            raw = pd.read_csv(path, **opts)
        else:
            raise ValueError("Only CSV and XLSX inputs are supported")
        for key, expected in config.get("source_constraints", {}).items():
            if key not in raw or not clean(raw[key]).eq(expected).fillna(False).all():
                raise ValueError("Input violates configured scope constraints")
        if not set(columns.values()) <= set(raw.columns):
            raise ValueError("Configured columns missing from source")
        d = raw[list(columns.values())].rename(columns={v:k for k,v in columns.items()})
        for key in d:
            d[key] = clean(d[key])
        d["request_status"] = mapped(d.request_status, config["request_status_map"], "request status", REQUEST)
        d["order_status"] = mapped(d.order_status, config["order_status_map"], "work-order status", ORDER)
        for key in ("opened", "closed"):
            d[key] = pd.to_datetime(d[key], format=config["datetime_format"], errors="raise")
        if d.opened.isna().any():
            raise ValueError("Missing request opening timestamp")
        d["month"] = d.opened.dt.strftime("%Y-%m")
        if hashes is not None and not d.month.eq(hashes[h]).all():
            raise ValueError("Source month disagrees with manifest")
        if "duplicate" in d:
            d["duplicate"] = mapped(d.duplicate.str.lower(),config["duplicate_map"],
                                      "duplicate flag",{True,False})
            if d.duplicate.isna().any():
                raise ValueError("Missing duplicate flag in configured source")
        else:
            d["duplicate"] = pd.NA
        if "parent_id" not in d:
            d["parent_id"] = pd.NA
        manifest.append({"sha256": h, "source_rows":len(d),
                         "creation_months":sorted(d.month.unique().tolist())})
        frames.append(d)
    if not frames or (hashes is not None and seen != set(hashes)):
        raise ValueError("Input set incomplete")
    return pd.concat(frames,ignore_index=True), sorted(manifest,key=lambda m:(m["creation_months"],m["sha256"]))

def group_requests(d):
    if d.empty or d[["request_id","request_status","opened","month"]].isna().any().any():
        raise ValueError("Missing required request fields or empty release")
    if not d.order_id.isna().eq(d.order_status.isna()).all():
        raise ValueError("Order identifier and status completeness differ")
    g = d.groupby("request_id",sort=True)
    fields = ["request_status","opened","closed","duplicate","parent_id","month"]
    if g[fields].nunique(dropna=False).gt(1).any().any():
        raise ValueError("Conflicting request-level metadata; do not collapse arbitrarily")
    if d.dropna(subset=["order_id"]).groupby("order_id")[["request_id","order_status"]].nunique().gt(1).any().any():
        raise ValueError("Order maps to multiple requests or statuses; needs custom adapter")
    a = g.agg(status=("request_status","first"),opened=("opened","first"),closed=("closed","first"),
              duplicate=("duplicate","first"),parent_id=("parent_id","first"),month=("month","first"),
              orders=("order_id","nunique"),rows=("request_id","size"),
              active=("order_status",lambda s:s.eq("active").any()),
              has_closed=("order_status",lambda s:s.eq("closed").any()))
    a["duration_minutes"] = (a.closed-a.opened).dt.total_seconds()/60
    if a.duration_minutes.lt(0).any():
        raise ValueError("Negative request interval")
    if a.loc[a.status.eq("completed"),"duration_minutes"].isna().any():
        raise ValueError("Completed request missing usable close timestamp")
    return a

def timing(a):
    x = a.duration_minutes.dropna()
    n = len(x)
    return {"requests":len(a),"min_minutes":float(x.min()) if n else None,
            "median_minutes":float(x.median()) if n else None,
            "max_minutes":float(x.max()) if n else None,
            "within_3_minutes":int(x.le(3).sum())}

def summary(a, duplicate_available, parent_available):
    c = a[a.status.eq("completed")]
    candidates = c[c.active]
    no_order = c[c.orders.eq(0)]
    duplicates = c[c.duplicate.eq(True)] if duplicate_available else None
    gap = duplicates[duplicates.parent_id.isna()] if duplicate_available else None
    review = set(candidates.index)|set(no_order.index)
    if gap is not None:
        review |= set(gap.index)
    t = None
    if duplicate_available:
        two = c[c.orders.eq(2) & c.duplicate.eq(False)]
        t = {"mixed":timing(two[two.active & two.has_closed]),
             "other":timing(two[~two.active]),
             "other_active_two_order_requests":int((two.active & ~two.has_closed).sum())}
    return {"source_rows":int(a.rows.sum()),"requests":len(a),"completed":len(c),
            "open":int(a.status.eq("open").sum()),"canceled":int(a.status.eq("canceled").sum()),
            "active_order_candidates":len(candidates),"active_without_closed_order":int((~candidates.has_closed).sum()),
            "no_order_id":len(no_order),"duplicates":len(duplicates) if duplicates is not None else None,
            "duplicate_parent_gap":len(gap) if gap is not None else None,
            "parent_column_available":parent_available,"review_union":len(review),"timing":t}

def analyze(paths, config):
    d,manifest=load_inputs(paths,config)
    a=group_requests(d)
    dup="duplicate" in config["columns"]
    parent="parent_id" in config["columns"]
    out={"schema_version":1,"engine_version":VERSION,"release_id":config["release_id"],
         "city":config["city"],"scope":config["scope"],"source":config["source"],
         "timezone_note":config["timezone_note"],"manifest":manifest,
         "overall":summary(a,dup,parent),
         "months":[{"month":m,**summary(x,dup,parent)} for m,x in sorted(a.groupby("month"))],
         "unique_work_orders":int(d.order_id.nunique()),
         "quality":{"repeated_request_order_pairs":int(d.dropna(subset=["order_id"]).groupby(["request_id","order_id"]).size().gt(1).sum())},
         "limitations":["Snapshot review candidates are not verified erroneous closures or unrepaired complaints.",
                        "Status labels and event histories have city-specific semantics; do not compare raw city rates without comparable scope and policy.",
                        "Elapsed request time is administrative, not observed repair time.",
                        "Three-minute timing threshold is exploratory; not a validated detector.",
                        "Missing parent evidence does not establish missing underlying linkage." ]}
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path,help="Aggregate-only JSON")
    p.add_argument("inputs",nargs="+",type=Path)
    a=p.parse_args()
    config=json.loads(a.config.read_text())
    # Validate first; a failed intake never creates or replaces an output.
    report=analyze(a.inputs,config)
    a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(f"Validated {report['overall']['requests']:,} requests; wrote aggregate-only report.")
if __name__=="__main__":
    main()
