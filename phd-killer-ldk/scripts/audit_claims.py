"""Bounded, offline scalar checks for explicitly sourced claims. No paper or author verdicts."""
import json
import math
import sys
from decimal import Decimal, InvalidOperation
from fractions import Fraction as Q
from pathlib import Path

def num(v):
    if not isinstance(v, (str, int)) or isinstance(v, bool):
        raise ValueError("Use decimal strings or exact integer inputs")
    d = Decimal(v)
    if not d.is_finite() or abs(d.adjusted()) > 100 or abs(d.as_tuple().exponent)>100 or len(d.as_tuple().digits)>120:
        raise ValueError("Non-finite or excessive number")
    return Q(d)

def rounded(v):
    if not isinstance(v, str):
        raise ValueError("Printed precision must be a string")
    d = Decimal(v)
    center = num(v)
    half = Q(10) ** d.as_tuple().exponent / 2
    return center-half, center+half

def npos(v):
    if not isinstance(v, int) or isinstance(v, bool) or not 0 < v <= 100000:
        raise ValueError("Expected bounded positive integer")
    return v

def result(status, **details):
    return dict(status=status, **details)

def compare(exact, printed):
    lo, hi = rounded(printed)
    return result("COMPATIBLE" if lo <= exact <= hi else "INCONSISTENT",
                  exact=str(exact), reported_interval=[str(lo),str(hi)])

def interval_compare(lo,hi,record,tol=2e-10):
    p = float(num(record["reported"]))
    if not 0 <= p <= 1: raise ValueError("Reported probability outside [0,1]")
    rel=record.get("relation","rounded")
    if rel=="lt":
        if lo >= p+tol: s="INCONSISTENT"
        elif lo < p-tol: s="COMPATIBLE"
        else: s="HOLD_NUMERIC"
    elif rel=="gt":
        if hi <= p-tol: s="INCONSISTENT"
        elif hi > p+tol: s="COMPATIBLE"
        else: s="HOLD_NUMERIC"
    elif rel=="rounded":
        a,b=map(float,rounded(record["reported"]))
        a,b=max(0,a),min(1,b)
        if hi<a-tol or lo>b+tol: s="INCONSISTENT"
        elif hi>=a+tol and lo<=b-tol: s="COMPATIBLE"
        else: s="HOLD_NUMERIC"
    else: raise ValueError("Unsupported p relation")
    return result(s,computed_probability_interval=[lo,hi],relation=rel,
                  numerical_guard=tol,scope="numerical; not rigorous interval enclosure")

def beta_cf(a,b,x):
    # Modified Lentz evaluation of the regularized incomplete-beta continued fraction.
    eps=2e-15; floor=1e-300
    def nz(v): return v if abs(v)>floor else floor
    c=1.0; d=1/nz(1-(a+b)*x/(a+1)); h=d
    for m in range(1,10001):
        z=2*m
        for k in (m*(b-m)*x/((a+z-1)*(a+z)),
                  -(a+m)*(a+b+m)*x/((a+z)*(a+z+1))):
            d=1/nz(1+k*d); c=nz(1+k/c); factor=d*c; h*=factor
        if abs(factor-1)<eps:
            if not math.isfinite(h): break
            return h
    raise ArithmeticError("Beta fraction convergence not established")

def ibeta(a,b,x):
    if x<=0:return 0.0
    if x>=1:return 1.0
    front=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log1p(-x))
    if x < (a+1)/(a+b+2): value=front*beta_cf(a,b,x)/a
    else: value=1-front*beta_cf(b,a,1-x)/b
    if not math.isfinite(value) or value < -1e-10 or value >1+1e-10: raise ArithmeticError("Invalid numerical probability")
    return min(1.0,max(0.0,value))

def p_interval(record):
    k=record["kind"]
    if record.get("eligible") is not True:
        return result("NOT_APPLICABLE",reason="Test family, df, sidedness, and unadjusted status not established")
    xlo,xhi=map(float,rounded(record["statistic"]))
    tails=record.get("tails")
    def two_sided_interval(fn):
        mn=0 if xlo<=0<=xhi else min(abs(xlo),abs(xhi))
        mx=max(abs(xlo),abs(xhi))
        return fn(mx),fn(mn)
    if k=="z_pvalue":
        if tails==2: lo,hi=two_sided_interval(lambda x:math.erfc(x/math.sqrt(2)))
        elif tails==1: lo,hi=math.erfc(xhi/math.sqrt(2))/2,math.erfc(xlo/math.sqrt(2))/2
        else: raise ValueError("tails must be 1 or 2")
    elif k=="t_pvalue":
        df=npos(record["df"])
        if df>10000: raise ValueError("Numeric regime not validated")
        def p2(t):
            # Avoid rounding df+t^2 to df near t=0.
            z=t*t
            if z <= df: return 1-ibeta(0.5,df/2,z/(df+z))
            return ibeta(df/2,0.5,df/(df+z))
        if tails==2: lo,hi=two_sided_interval(p2)
        elif tails==1:
            def right(t): return p2(abs(t))/2 if t>=0 else 1-p2(abs(t))/2
            lo,hi=right(xhi),right(xlo)
        else: raise ValueError("tails must be 1 or 2")
    elif k=="f_pvalue":
        d1,d2=npos(record["df1"]),npos(record["df2"])
        if d1>10000 or d2>10000 or tails!=1 or xhi<0: raise ValueError("Unsupported F regime/tail")
        def right(x):
            z=d1*x
            if z <= d2: return 1-ibeta(d1/2,d2/2,z/(d2+z))
            return ibeta(d2/2,d1/2,d2/(d2+z))
        lo,hi=right(xhi),right(max(0,xlo))
    else: raise ValueError("Unknown family")
    if lo>hi+1e-12: raise ArithmeticError("Computed interval reversed")
    return interval_compare(lo,hi,record)

def has_cycle(edges):
    if not isinstance(edges,list) or len(edges)>50000: raise ValueError("Invalid edge list")
    incoming={}; graph={}
    for e in edges:
        if not isinstance(e,list) or len(e)!=2 or not all(isinstance(s,str) and s for s in e):raise ValueError("Invalid edge")
        a,b=e; incoming.setdefault(a,0); incoming[b]=incoming.get(b,0)+1;graph.setdefault(a,[]).append(b)
    q=[a for a,v in incoming.items() if v==0];seen=0
    while q:
        a=q.pop();seen+=1
        for b in graph.get(a,[]):
            incoming[b]-=1
            if incoming[b]==0:q.append(b)
    return seen!=len(incoming)

def classify(r):
    k=r["kind"]
    if k=="ratio_percent":
        d=num(r["denominator"]); a=num(r["numerator"])
        if d<=0 or a<0 or a>d: raise ValueError("Not a part/whole count")
        return compare(100*a/d,r["reported"])
    if k=="relative_change_percent":
        a,b=num(r["before"]),num(r["after"])
        if a<=0:raise ValueError("Positive baseline required")
        return compare(100*(b-a)/a,r["reported"])
    if k=="exact_ratio":return compare(num(r["numerator"])/num(r["denominator"]),r["reported"])
    if k=="exact_difference":return compare(num(r["a"])-num(r["b"]),r["reported"])
    if k=="grim":
        if r.get("eligible") is not True:return result("NOT_APPLICABLE",reason="Known integer observation lattice not established")
        n=npos(r["n"]);l,h=rounded(r["mean"]);lo,hi=math.ceil(n*l),math.floor(n*h)
        return result("COMPATIBLE" if lo<=hi else "INCONSISTENT",admissible_integer_sum=[lo,hi],scope="necessary lattice check")
    if k=="mean_median_sd":
        if r.get("same_population") is not True:return result("NOT_APPLICABLE")
        ml,mh=rounded(r["mean"]);dl,dh=rounded(r["median"]);sl,sh=rounded(r["sd"])
        if sh<0:raise ValueError("Negative SD")
        min_gap=max(Q(0),ml-dh,dl-mh)
        return result("INCONSISTENT" if min_gap>sh else "COMPATIBLE",
                      minimum_gap=str(min_gap),max_sd=str(sh),scope="necessary inequality only")
    if k=="mann_whitney_extreme":
        if r.get("independent_untied_exact_two_sided") is not True:return result("NOT_APPLICABLE")
        n,m=npos(r["n1"]),npos(r["n2"])
        if n+m>1000:raise ValueError("Bounded exact enumeration regime")
        # The two extreme allocations are unique under the declared model.
        return compare(Q(2,math.comb(n+m,n)),r["reported"])
    if k=="threshold_counterfactual":
        old=num(r["reported_a"])-num(r["reported_b"])
        new=num(r["corrected_a"])-num(r["corrected_b"]);t=num(r["threshold"])
        direction=r["direction"]
        if direction not in ("ge","le"):raise ValueError("Specify ge or le")
        pred=(lambda a:a>=t) if direction=="ge" else (lambda a:a<=t)
        return result("THRESHOLD_CHANGED" if pred(old)!=pred(new) else "THRESHOLD_UNCHANGED",
                      old=str(old),corrected=str(new),threshold=str(t),
                      old_satisfies=pred(old),corrected_satisfies=pred(new))
    if k=="prior_graph":
        if r.get("strict_prior") is not True:return result("NOT_APPLICABLE")
        return result("INCONSISTENT" if has_cycle(r["edges"]) else "COMPATIBLE",
                      scope="declared chronology; not provenance authenticity")
    if k in ("z_pvalue","t_pvalue","f_pvalue"):return p_interval(r)
    return result("HOLD_INPUT",reason="Unsupported check")

def audit(records):
    if not isinstance(records,list) or len(records)>10000: raise ValueError("Expected list <=10000")
    ids=[r.get("id") if isinstance(r,dict) else None for r in records]
    if not all(isinstance(i,str) and i for i in ids) or len(set(ids))!=len(ids):
        raise ValueError("Unique, nonempty string IDs required")
    rows=[]
    for r in records:
        try:d=classify(r)
        except (KeyError,ValueError,TypeError,ArithmeticError,InvalidOperation,OverflowError) as e:
            d=result("HOLD_INPUT",reason=str(e))
        rows.append(dict(id=r["id"],kind=r.get("kind"),**d))
    counts={}
    for row in rows:counts[row["status"]]=counts.get(row["status"],0)+1
    return dict(total=len(records),counts=counts,results=rows,
                warning="Check-level findings only. No misconduct or paper-level verdict is computed.")

def main():
    if len(sys.argv)!=2:raise SystemExit("Usage: audit_claims.py <input.json>")
    p=Path(sys.argv[1])
    if p.stat().st_size>5_000_000:raise SystemExit("Input exceeds 5 MB")
    print(json.dumps(audit(json.loads(p.read_text(encoding="utf-8-sig"))),indent=2,ensure_ascii=True))
if __name__=="__main__":main()




