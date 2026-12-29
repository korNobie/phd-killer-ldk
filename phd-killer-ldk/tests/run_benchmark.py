"""Freeze all fixture IDs/expected outcomes before scoring. No external tools."""
import json, runpy
from pathlib import Path
from fractions import Fraction
root=Path(__file__).resolve().parents[1]
mod=runpy.run_path(str(root/"scripts"/"audit_claims.py"))
fixture=json.loads((root/"tests"/"fixtures.json").read_text(encoding="utf-8-sig"))
out=mod["audit"]([r["case"] for r in fixture])
expected={r["case"]["id"]:r["expected"] for r in fixture}
rows=[dict(id=r["id"],expected=expected[r["id"]],actual=r["status"],pass_=r["status"]==expected[r["id"]]) for r in out["results"]]
sources={r["case"]["id"]:r["source"] for r in fixture}
public=[r for r in rows if sources[r["id"]]=="public-reference"]
synthetic=[r for r in rows if sources[r["id"]]=="synthetic"]
grim=[r for r in fixture if r["case"]["kind"]=="grim" and r["source"]=="public-reference"]
literal_grim=sum(("COMPATIBLE" if (Fraction(r["case"]["mean"])*r["case"]["n"]).denominator==1 else "INCONSISTENT")==r["expected"] for r in grim)
print(json.dumps({"total":len(rows),"correct":sum(r["pass_"] for r in rows),"public":{"n":len(public),"correct":sum(r["pass_"] for r in public)},"synthetic":{"n":len(synthetic),"correct":sum(r["pass_"] for r in synthetic)},"public_grim_literal_baseline":{"n":len(grim),"correct":literal_grim},"rows":rows},indent=2))
if len(rows)!=len(fixture) or not all(r["pass_"] for r in rows):raise SystemExit(1)


