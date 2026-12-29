"""Optional independent numeric comparison; SciPy is not required by the skill."""
import json, runpy, math
from pathlib import Path
from scipy import stats
import scipy
root=Path(__file__).resolve().parents[1]
m=runpy.run_path(str(root/"scripts"/"audit_claims.py"))
check=m["p_interval"]
rounded=m["rounded"]
stats_text=["0.0000000100","0.0000010","0.0010","0.1","1.0","2.0","5.0","20.0","100.0","10000.0"]
dfs=[1,2,3,5,28,100,1000,10000]
maxerr=0.0; count=0; bad=[]; oracle_disagreements=[]
for df in dfs:
    for s in stats_text:
        lo,hi=map(float,rounded(s))
        d=dict(kind="t_pvalue",statistic=s,reported="0.05",df=df,tails=2,eligible=True)
        a=check(d)["computed_probability_interval"]
        high_t=max(abs(lo),abs(hi));low_t=0 if lo<=0<=hi else min(abs(lo),abs(hi))
        b=(2*stats.t.sf(high_t,df),2*stats.t.sf(low_t,df))
        if df==1:
            # Exact Cauchy survival identity, independently resolves the original SciPy discrepancy.
            c=(1-2*math.atan(high_t)/math.pi,1-2*math.atan(low_t)/math.pi)
            if max(abs(x-y) for x,y in zip(b,c))>2e-10:
                oracle_disagreements.append(dict(case=d,scipy=b,analytic_cauchy=c))
            b=c
        err=max(abs(x-y) for x,y in zip(a,b));maxerr=max(maxerr,err);count+=1
        if err>2e-10:bad.append((d,a,b,err))
for d1 in dfs:
    for d2 in dfs:
        for s in stats_text+["0.000000000000000100"]:
            lo,hi=map(float,rounded(s))
            d=dict(kind="f_pvalue",statistic=s,reported="0.05",df1=d1,df2=d2,tails=1,eligible=True)
            a=check(d)["computed_probability_interval"]
            def tail(x):
                return 1-stats.f.cdf(x,d1,d2) if x<=d2/d1 else stats.f.sf(x,d1,d2)
            b=(tail(hi),tail(max(0,lo)))
            err=max(abs(x-y) for x,y in zip(a,b));maxerr=max(maxerr,err);count+=1
            if err>2e-10:bad.append((d,a,b,err))
print(json.dumps(dict(scipy=scipy.__version__,fixed_grid=count,max_abs_error=maxerr,bad=bad,oracle_disagreements=oracle_disagreements,scope="finite numerical grid; no universal error guarantee"),indent=2))
if bad:raise SystemExit(1)

