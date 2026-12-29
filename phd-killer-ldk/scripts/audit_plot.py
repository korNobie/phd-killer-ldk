"""Exact-rational pointwise formula compatibility. No network, no eval."""
import argparse, ast, json, math
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from pathlib import Path

class Unresolved(ValueError): pass
def q(v):
    if isinstance(v,bool) or not isinstance(v,(str,int,F)):
        raise Unresolved("Use finite decimal/rational strings or integers")
    if len(str(v))>200: raise Unresolved("Number too long")
    return F(v)
def iv(v):
    if isinstance(v,list) and len(v)==2: a,b=map(q,v)
    else: a=b=q(v)
    if a>b: raise Unresolved("Reversed interval")
    return a,b
def mid(v): return sum(v)/2
def add(a,b): return a[0]+b[0],a[1]+b[1]
def neg(a): return -a[1],-a[0]
def sub(a,b): return add(a,neg(b))
def mul(a,b):
    z=[x*y for x in a for y in b]; return min(z),max(z)
def div(a,b):
    if b[0]<=0<=b[1]: raise Unresolved("Denominator interval contains zero")
    return mul(a,(1/b[1],1/b[0]))
def power(a,n):
    if not isinstance(n,int) or abs(n)>12: raise Unresolved("Only bounded literal integer powers")
    if n<0: return div((F(1),F(1)),power(a,-n))
    if n==0: return F(1),F(1)
    v=[a[0]**n,a[1]**n]
    if n%2==0 and a[0]<=0<=a[1]: v.append(F(0))
    return min(v),max(v)
def hit(a,b): return max(a[0],b[0])<=min(a[1],b[1])
def contains(a,b): return a[0]<=b<=a[1]
def s(v): return str(v)
def sj(v): return [s(x) for x in v]

def dec_bound(x,rounding):
    with localcontext() as c:
        c.prec=65; c.rounding=rounding
        return Decimal(x.numerator)/Decimal(x.denominator)
def exp10_bound(x):
    # Decimal ln/exp are correctly rounded; expand one adjacent number.
    if abs(x)>100: raise Unresolved("Log exponent outside bounded domain")
    if x.denominator==1:
        y=F(10)**int(x); return y,y
    with localcontext() as c:
        c.prec=65
        l=Decimal(10).ln(); lo,hi=F(l.next_minus()),F(l.next_plus())
        a,b=mul((x,x),(lo,hi))
        v=dec_bound(a,ROUND_FLOOR).exp()
        w=dec_bound(b,ROUND_CEILING).exp()
        return F(v.next_minus()),F(w.next_plus())

def log10_interval(x):
    if x<=0: raise Unresolved("Nonpositive log tick")
    for k in range(-100,101):
        if x==F(10)**k: return F(k),F(k)
    with localcontext() as c:
        c.prec=65
        v=dec_bound(x,ROUND_FLOOR).log10()
        w=dec_bound(x,ROUND_CEILING).log10()
        return F(v.next_minus()),F(w.next_plus())

def transform(z,scale,inside=False):
    if scale=="linear": return z
    if scale!="log10": raise Unresolved("Unsupported axis scale")
    l=exp10_bound(z[0]); h=exp10_bound(z[1])
    out=(l[1],h[0]) if inside else (l[0],h[1])
    if out[0]>out[1]: raise Unresolved("No certified inner log interval")
    return out

def axis(cfg):
    if not cfg.get("unit") or cfg.get("scale") not in ("linear","log10"):
        raise Unresolved("Axis unit/scale absent or unsupported")
    ticks=cfg.get("ticks",[])
    if not 3<=len(ticks)<=50: raise Unresolved("Need 3–50 independent readable axis ticks")
    if any(("value" in t)==("coordinate" in t) for t in ticks): raise Unresolved("Each tick must declare exactly one representation")
    tt=sorted([(iv(t["pixel"]), iv(t["coordinate"]) if "coordinate" in t
                 else (log10_interval(q(t["value"])) if cfg["scale"]=="log10" else iv(t["value"])))
                for t in ticks],key=lambda t:mid(t[0]))
    p0,z0=tt[0]; p1,z1=tt[-1]
    if p0[1]>=p1[0] or hit(z0,z1): raise Unresolved("Degenerate or overlapping anchors")
    a0,a1=mid(p0),mid(p1)
    if not (all(tt[i][1][1]<tt[i+1][1][0] for i in range(len(tt)-1)) or all(tt[i][1][0]>tt[i+1][1][1] for i in range(len(tt)-1))):
        raise Unresolved("Ticks not strictly monotone")
    def map_z(p,outer):
        u,v=(p0,p1) if outer else ((a0,a0),(a1,a1))
        za,zb=(z0,z1) if outer else ((mid(z0),mid(z0)),(mid(z1),mid(z1)))
        return add(za,mul(sub(zb,za),div(sub(p,u),sub(v,u))))
    for p,z in tt:
        if not hit(map_z(p,True),z): raise Unresolved("Tick calibration inconsistent")
    nominal=all(all(contains(map_z(p,False),k) for k in z) for p,z in tt)
    def mapped(p,outer):
        p=iv(p)
        if p[0]<p0[0] or p[1]>p1[1]: raise Unresolved("Point outside calibrated pixel range")
        return transform(map_z(p,outer),cfg["scale"],inside=not outer)
    return mapped,nominal

def clip(bounds,c,d):
    # c*a <= d; exact projection.
    l,h=bounds
    if c==0: return (l,h) if d>=0 else None
    if c>0: h=min(h,d/c)
    else: l=max(l,d/c)
    return (l,h) if l<=h else None

def affine(rows,model):
    ar=iv(model["a"]); original_b=iv(model["b"])
    shift=iv(model.get("shared_y_offset",0))
    br=sub(original_b,shift)  # y_true=y_observed+shift; b_eff=b-shift
    for positive in (True,False):
        slopes=(max(ar[0],F(0)),ar[1]) if positive else (ar[0],min(ar[1],F(0)))
        if slopes[0]>slopes[1]: continue
        # b >= yl - a*xmax, b <= yh - a*xmin.
        lower=[(F(0),br[0],"declared_b_min")]
        upper=[(F(0),br[1],"declared_b_max")]
        for rid,x,y in rows:
            xmin,xmax=x if positive else x[::-1]
            lower.append((-xmax,y[0],rid))
            upper.append((-xmin,y[1],rid))
        region=slopes
        for ci,di,_ in lower:
            for cj,dj,_ in upper:
                region=clip(region,ci-cj,dj-di)
                if region is None: break
            if region is None: break
        if region is not None:
            a=mid(region)
            b=mid((max(c*a+d for c,d,_ in lower),min(c*a+d for c,d,_ in upper)))
            if not all(hit(add(mul((a,a),x),(b,b)),y) for _,x,y in rows):
                raise AssertionError("Internal shared witness failed")
            delta=mid((max(shift[0],original_b[0]-b),min(shift[1],original_b[1]-b)))
            return {"a":s(a),"b":s(b+delta),"shared_y_offset":s(delta),"effective_b":s(b),"slope_interval":sj(region)}
    return None

def minimal_conflict(rows,model):
    if len(rows)>50: return [r[0] for r in rows]  # bounded diagnostics
    keep=list(rows)
    for item in list(keep):
        new=[r for r in keep if r[0]!=item[0]]
        if new and affine(new,model) is None: keep=new
    return [r[0] for r in keep]

def expression(text,parameters):
    if len(text)>500: raise Unresolved("Expression too long")
    t=ast.parse(text,mode="eval").body
    if sum(1 for _ in ast.walk(t))>150: raise Unresolved("Expression too complex")
    env={k:iv(v) for k,v in parameters.items()}
    if "x" in env or any(v[0]!=v[1] for v in env.values()):
        raise Unresolved("Fixed formula requires exact parameters; use shared_affine for bounded parameters")
    def run(n,x):
        if isinstance(n,ast.Name):
            if n.id=="x": return x
            if n.id not in env: raise Unresolved("Unregistered parameter")
            return env[n.id]
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            return iv(ast.get_source_segment(text,n))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
            return neg(run(n.operand,x)) if isinstance(n.op,ast.USub) else run(n.operand,x)
        if isinstance(n,ast.BinOp):
            a=run(n.left,x)
            if isinstance(n.op,ast.Pow):
                p=run(n.right,x)
                if p[0]!=p[1] or p[0].denominator!=1: raise Unresolved("Noninteger exponent")
                return power(a,int(p[0]))
            b=run(n.right,x)
            f={ast.Add:add,ast.Sub:sub,ast.Mult:mul,ast.Div:div}.get(type(n.op))
            if f: return f(a,b)
        raise Unresolved("Unsupported expression; no arbitrary code execution")
    return lambda x:run(t,x)

def audit(case):
    if not isinstance(case,dict): raise Unresolved("Case must be object")
    ids=case.get("expected_ids",[])
    points=case.get("points",[])
    if not isinstance(ids,list) or not ids or len(ids)>500 or not all(isinstance(i,str) and i.strip() for i in ids) or len(set(ids))!=len(ids): raise Unresolved("Freeze unique expected IDs (1–500)")
    if not isinstance(case.get("source"),str) or not case["source"].strip() or not case.get("x_unit") or not case.get("y_unit"):
        raise Unresolved("Source locator and units required")
    if not isinstance(points,list) or not all(isinstance(p,dict) for p in points) or len(points)>len(ids)+1 or len({p["id"] for p in points})!=len(points) or any(p["id"] not in ids for p in points):
        raise Unresolved("Duplicate or unexpected point ID; reconcile source")
    if case.get("role") not in ("measured_markers","reported_table","fitted_curve","simulated_curve"):
        raise Unresolved("Declare source role; fitted curves are not independent raw data")
    if case.get("mapping")=="pixel":
        ax,axok=axis(case["x_axis"]); ay,ayok=axis(case["y_axis"])
        if case["x_axis"]["unit"]!=case["x_unit"] or case["y_axis"]["unit"]!=case["y_unit"]:
            raise Unresolved("Axis and model units mismatch")
        nominal_ok=axok and ayok
    elif case.get("mapping")=="coordinates":
        ax=ay=lambda x,outer:iv(x); nominal_ok=True
    else: raise Unresolved("Declare coordinates or pixel mapping")
    outer=[]; inner=[]; missing=[]; rows=[]
    index={p["id"]:p for p in points}
    for rid in ids:
        p=index.get(rid)
        if p is None or p.get("state","observed")!="observed":
            missing.append(rid); rows.append({"id":rid,"status":"UNRUN","reason":"missing or ambiguous"}); continue
        try:
            xo,yo=ax(p["x"],True),ay(p["y"],True)
            outer.append((rid,xo,yo))
            rr={"id":rid,"x_outer":sj(xo),"y_outer":sj(yo),"status":"EVALUATED"}
            try:
                xi,yi=ax(p["x"],False),ay(p["y"],False)
                inner.append((rid,xi,yi))
                rr.update(x_inner=sj(xi),y_inner=sj(yi))
            except Unresolved: rr["nominal_inner"]="UNAVAILABLE"
            rows.append(rr)
        except (Unresolved,ValueError,KeyError,ZeroDivisionError) as ex:
            missing.append(rid); rows.append({"id":rid,"status":"UNRUN","reason":str(ex)})
    status="HOLD"; reason="No common witness"; witness=None; conflict=[]
    model=case["model"]
    if model.get("parameter_origin") not in ("declared","frozen_train"):
        raise Unresolved("Model parameters must be declared or frozen on disjoint training")
    if model["parameter_origin"]=="frozen_train":
        train=case.get("train_ids",[])
        if not train or set(train)&set(ids) or not case.get("training_receipt"):
            raise Unresolved("Training/holdout not separated or receipt absent")
        # A train-frozen parameter must be point-valued.
        if model["kind"]=="shared_affine" and any(iv(model[k])[0]!=iv(model[k])[1] for k in ("a","b")):
            raise Unresolved("Training fit must freeze exact coefficients before held-out checks")
    if model.get("shared_y_offset") is not None and (model["kind"]!="shared_affine" or case["mapping"]!="coordinates"):
        raise Unresolved("Explicit common additive y calibration supported only for shared_affine coordinate rows")
    if model["kind"]=="shared_affine" and outer:
        ow=affine(outer,model)
        for r in rows:
            match=next((row for row in outer if row[0]==r["id"]),None)
            if match: r["pointwise_outer_compatible"]=affine([match],model) is not None
        if ow is None:
            status="FLAG"; reason="No shared affine parameter satisfies even relaxed outer rectangles"; conflict=minimal_conflict(outer,model)
        elif nominal_ok and len(inner)==len(ids) and not missing:
            witness=affine(inner,model)
            if witness is not None: status="PASS"; reason="One common parameter witness fits every frozen point under one valid nominal calibration"
    elif model["kind"]=="fixed_formula" and outer:
        f=expression(model["expression"],model.get("parameters",{}))
        all_witness=True
        for r in rows:
            if r["status"]!="EVALUATED": all_witness=False; continue
            rid=r["id"]; _,x,y=next(row for row in outer if row[0]==rid)
            try:
                pred=f(x); r["prediction_outer"]=sj(pred)
                if not hit(pred,y): r["status"]="FLAG"; conflict.append(rid); all_witness=False;continue
                ii=next((row for row in inner if row[0]==rid),None)
                if ii is None: all_witness=False; r["status"]="HOLD"; continue
                _,xi,yi=ii
                f(xi) # prove expression continuous here by checking denominator domains.
                ends=[f((z,z))[0] for z in (xi[0],mid(xi),xi[1])]
                if hit((min(ends),max(ends)),yi): r["status"]="COMPATIBLE"
                else: r["status"]="HOLD"; all_witness=False
            except (Unresolved,ZeroDivisionError): r["status"]="HOLD"; all_witness=False
        if conflict: status="FLAG"; reason="At least one outer point rectangle contradicts fixed formula"
        elif nominal_ok and all_witness and len(outer)==len(ids) and not missing:
            status="PASS"; reason="Each frozen point has a continuity witness for the same fixed formula and calibration"
    elif model["kind"] not in ("shared_affine","fixed_formula"):
        raise Unresolved("Unsupported model")
    return {"status":status,"reason":reason,"expected":len(ids),"evaluated":len(outer),"unrun_ids":missing,"conflict_ids":conflict,
            "rows":rows,"common_witness":witness,"nominal_calibration_valid":nominal_ok,
            "source_role":case["role"],"source":case["source"],"raw_authenticity":"NOT_ESTABLISHED",
            "conclusion_impact":"REQUIRES_SEPARATE_CLAIM_PROPAGATION"}

def safe_audit(c):
    try: return audit(c)
    except (Unresolved,ValueError,TypeError,KeyError,AttributeError,ZeroDivisionError,SyntaxError,OverflowError) as e:
        return {"status":"HOLD","reason":str(e),"raw_authenticity":"NOT_ESTABLISHED","expected":len(c.get("expected_ids",[])) if isinstance(c,dict) and isinstance(c.get("expected_ids",[]),list) else None}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("input");a=p.parse_args()
    data=Path(a.input).read_bytes()
    if len(data)>2_000_000: raise SystemExit("Input too large")
    print(json.dumps(safe_audit(json.loads(data)),indent=2))

