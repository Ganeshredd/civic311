import copy,json,tempfile,unittest
from pathlib import Path
import pandas as pd
from civic311 import analyze
from build_dashboard import build

ROOT=Path(__file__).resolve().parents[1]
CONFIG={"release_id":"synthetic","city":"Test","source":"Synthetic fixture","scope":"Synthetic fixture",
        "timezone_note":"Test only","datetime_format":"%Y-%m-%d %H:%M",
        "columns":{"request_id":"rid","request_status":"rs","order_id":"oid","order_status":"os",
                   "opened":"start","closed":"end","duplicate":"dup"},
        "request_status_map":{"done":"completed","open":"open"},
        "order_status_map":{"working":"active","closed":"closed"},
        "duplicate_map":{"yes":True,"no":False}}
def fixture():
    return pd.DataFrame([
        ["A","done","W1","closed","2026-01-01 10:00","2026-01-01 10:01","no"],
        ["A","done","W2","working","2026-01-01 10:00","2026-01-01 10:01","no"],
        ["B","done","W3","closed","2026-01-01 10:00","2026-01-02 10:00","no"],
        ["B","done","W4","closed","2026-01-01 10:00","2026-01-02 10:00","no"],
        ["C","done",None,None,"2026-02-01 10:00","2026-02-01 10:10","yes"],
        ["D","open","W5","working","2026-02-01 10:00",None,"no"],
    ],columns=["rid","rs","oid","os","start","end","dup"])

class TestIntake(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"synthetic.csv"
    def tearDown(self): self.tmp.cleanup()
    def run_data(self,d=None,c=None):
        if d is None:d=fixture()
        d.to_csv(self.path,index=False)
        return analyze([self.path],copy.deepcopy(CONFIG if c is None else c))
    def test_counts_and_timing(self):
        s=self.run_data()["overall"]
        self.assertEqual((s["source_rows"],s["requests"],s["completed"],s["active_order_candidates"]),(6,4,3,1))
        self.assertEqual(s["review_union"],2)
        self.assertEqual(s["timing"]["mixed"]["median_minutes"],1)
        self.assertEqual(s["timing"]["other"]["median_minutes"],1440)
    def test_repeated_order_rows_do_not_inflate(self):
        d=fixture();s=self.run_data(pd.concat([d,d.iloc[[1]]]))
        self.assertEqual(s["overall"]["requests"],4)
        self.assertEqual(s["overall"]["active_order_candidates"],1)
        self.assertEqual(s["quality"]["repeated_request_order_pairs"],1)
    def test_unknown_label_rejected(self):
        d=fixture();d.loc[1,"os"]="not mapped"
        with self.assertRaisesRegex(ValueError,"Unmapped"):self.run_data(d)
    def test_conflicting_request_rejected(self):
        d=fixture();d.loc[1,"end"]="2026-01-01 10:03"
        with self.assertRaisesRegex(ValueError,"Conflicting request"):self.run_data(d)
    def test_shared_order_rejected(self):
        d=fixture();d.loc[2,"oid"]="W1"
        with self.assertRaisesRegex(ValueError,"Order maps"):self.run_data(d)
    def test_missing_order_status_rejected(self):
        d=fixture();d.loc[0,"os"]=None
        with self.assertRaisesRegex(ValueError,"completeness"):self.run_data(d)
    def test_negative_time_rejected(self):
        d=fixture();d.loc[:1,"end"]="2025-12-31 00:00"
        with self.assertRaisesRegex(ValueError,"Negative"):self.run_data(d)
    def test_unavailable_duplicate_flag_not_zero(self):
        c=copy.deepcopy(CONFIG);del c["columns"]["duplicate"];s=self.run_data(c=c)["overall"]
        self.assertIsNone(s["duplicate_parent_gap"])
        self.assertIsNone(s["timing"])
    def test_parent_field_resolves_gap(self):
        c=copy.deepcopy(CONFIG);c["columns"]["parent_id"]="parent"
        d=fixture();d["parent"]=None;d.loc[d.rid.eq("C"),"parent"]="B"
        self.assertEqual(self.run_data(d,c)["overall"]["duplicate_parent_gap"],0)
    def test_missing_source_digest(self):
        c=copy.deepcopy(CONFIG);c["expected_sha256"]={"not a hash":"2026-01"}
        with self.assertRaisesRegex(ValueError,"Unexpected source digest"):self.run_data(c=c)
    def test_missing_column_rejected(self):
        with self.assertRaisesRegex(ValueError,"columns missing"):self.run_data(fixture().drop(columns=["oid"]))
    def test_empty_completion_time_rejected(self):
        d=fixture();d.loc[:1,"end"]=None
        with self.assertRaisesRegex(ValueError,"missing usable"):self.run_data(d)
    def test_privacy(self):
        d=fixture();d["address"]="SECRET_STREET"
        report=self.run_data(d)
        raw=json.dumps(report)
        for string in ("SECRET_STREET",'"A"','"W1"',str(self.path)):self.assertNotIn(string,raw)
    def test_manifest_scope(self):
        c=copy.deepcopy(CONFIG);c["source_constraints"]={"scope":"expected"}
        d=fixture();d["scope"]="wrong"
        with self.assertRaisesRegex(ValueError,"scope constraints"):self.run_data(d,c)
    def test_duplicate_input_bytes_rejected(self):
        fixture().to_csv(self.path,index=False)
        with self.assertRaisesRegex(ValueError,"Duplicate input"):analyze([self.path,self.path],CONFIG)

class TestFrozenReport(unittest.TestCase):
    def test_chicago_baseline(self):
        r=json.loads((ROOT/"data/chicago-potholes-2026-q1.json").read_text())
        s=r["overall"]
        self.assertEqual((s["source_rows"],s["requests"],s["completed"],s["active_order_candidates"],s["duplicate_parent_gap"],s["review_union"]),(20662,20291,20170,36,5342,5378))
        self.assertEqual(s["timing"]["mixed"]["requests"],35)
        self.assertEqual(s["timing"]["mixed"]["within_3_minutes"],35)
        self.assertEqual(s["timing"]["other"]["median_minutes"],11278)
        self.assertEqual(sum(m["active_order_candidates"] for m in r["months"]),36)
    def test_dashboard_regeneration(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"page.html"
            build([ROOT/"data/chicago-potholes-2026-q1.json"],ROOT/"dashboard.template.html",out)
            self.assertEqual(out.read_bytes(),(ROOT/"docs/index.html").read_bytes())

if __name__=="__main__": unittest.main()
