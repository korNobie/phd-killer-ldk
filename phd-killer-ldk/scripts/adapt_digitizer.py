"""Adapt original LDK Plot Digitizer v1 session into pointwise audit input.
Requires externally frozen manifest; never infer IDs from chosen points.
"""
import argparse, hashlib, json, runpy, io

def session_digest(s):
    return hashlib.sha256(json.dumps(s,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
from pathlib import Path
from fractions import Fraction as F
A=runpy.run_path(str(Path(__file__).with_name("audit_plot.py")))
def make_case(session, manifest, image_bytes):
    if session.get("version")!=1: raise ValueError("Unsupported digitizer session schema")
    for k in ("source","page_panel","crop_dpi","series","image_sha256","expected_ids","bindings","role","model","point_grid_freeze","session_sha256_canonical","session_source","image_name"):
        if not manifest.get(k): raise ValueError("Missing manifest "+k)
    if hashlib.sha256(image_bytes).hexdigest().lower()!=manifest["image_sha256"].lower():
        raise ValueError("Image SHA-256 mismatch")
    if session_digest(session)!=manifest["session_sha256_canonical"].lower():
        raise ValueError("Canonical session digest mismatch")
    if session.get("source")!=manifest["session_source"] or session.get("imageName")!=manifest["image_name"]:
        raise ValueError("Digitizer source/image identity mismatch")
    try:
        from PIL import Image
        with Image.open(io.BytesIO(image_bytes)) as im:
            if im.format not in ("PNG","JPEG","WEBP") or im.size!=(session["width"],session["height"]) or im.width*im.height>40_000_000:
                raise ValueError("Image type or dimensions mismatch")
            im.verify()
        with Image.open(io.BytesIO(image_bytes)) as im:
            if im.getexif().get(274,1)!=1: raise ValueError("Normalize EXIF orientation before acquisition")
            im.load()
    except ImportError: raise ValueError("Pillow unavailable: cannot independently decode image")
    except (OSError,RuntimeError,Image.DecompressionBombError) as e: raise ValueError("Image decode failed") from e
    def num(v): return F(str(v))
    err=num(session["pixelError"])
    if err<0: raise ValueError("Negative pixel allowance")
    def box(v): return [str(num(v)-err),str(num(v)+err)]
    def axis(k):
        ts=[]
        for n in (k+"0",k+"1",k+"c"):
            t=session["anchors"].get(n)
            if not t: raise ValueError("Independent third tick absent")
            ts.append({"pixel":box(t["p"]),"value":str(num(t["v"]))})
        cfg={"scale":session[k+"Scale"],"unit":session[k+"Unit"],"ticks":ts}
        _,ok=A["axis"](cfg)
        if not ok: raise ValueError("Third tick not PASS under one nominal calibration")
        return cfg
    axes=(axis("x"),axis("y"))
    ids=manifest["expected_ids"]
    bind=manifest["bindings"]
    if not isinstance(ids,list) or not all(isinstance(i,str) and i.strip() for i in ids) or not isinstance(bind,dict) or set(bind)!=set(ids) or len(set(ids))!=len(ids): raise ValueError("Frozen ID/binding mismatch")
    observed=session["points"]
    selected={i for i,p in enumerate(observed) if p["series"]==manifest["series"]}
    indices=[i for i in bind.values() if i is not None]
    if any(type(i) is not int for i in indices) or len(indices)!=len(set(indices)) or set(indices)!=selected: raise ValueError("Selected series point index coverage mismatch")
    pts=[]
    for rid in ids:
        i=bind[rid]
        if i is None: pts.append({"id":rid,"state":"unreadable"}); continue
        p=observed[i]
        if not (0<=num(p["x"])<session["width"] and 0<=num(p["y"])<session["height"]): raise ValueError("Point outside original crop")
        pts.append({"id":rid,"x":box(p["x"]),"y":box(p["y"])})
    return {"source":manifest["source"]+" | "+manifest["page_panel"]+" | SHA256 "+manifest["image_sha256"],
            "mapping":"pixel","source_role":"DIGITIZED","x_unit":axes[0]["unit"],"y_unit":axes[1]["unit"],
            "role":manifest["role"],"x_axis":axes[0],"y_axis":axes[1],"expected_ids":ids,
            "points":pts,"model":manifest["model"],"train_ids":manifest.get("train_ids",[]),
            "training_receipt":manifest.get("training_receipt"),"acquisition_manifest":manifest}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("session","manifest","image"): p.add_argument(n)
    a=p.parse_args()
    try:
        result=make_case(json.loads(Path(a.session).read_text(encoding="utf-8-sig")),json.loads(Path(a.manifest).read_text(encoding="utf-8-sig")),Path(a.image).read_bytes())
    except (ValueError,KeyError,TypeError,ArithmeticError) as e:
        raise SystemExit("HOLD: "+str(e))
    print(json.dumps(result,indent=2))

