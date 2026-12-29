"""Frozen synthetic plot audit and integration controls; preserve adverse outcomes."""
import json,runpy,copy,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
A=runpy.run_path(str(root/"scripts/audit_plot.py"))
D=runpy.run_path(str(root/"scripts/adapt_digitizer.py"))
case=lambda ys,model=None: {"source":"Synthetic control, no experiment","role":"measured_markers","mapping":"coordinates","x_unit":"arb","y_unit":"arb","expected_ids":[str(i) for i in range(len(ys))],"points":[{"id":str(i),"x":[str(i-.01),str(i+.01)],"y":[str(y-.05),str(y+.05)]} for i,y in enumerate(ys)],"model":model or {"kind":"shared_affine","parameter_origin":"declared","a":["1.8","2.2"],"b":[".8","1.2"]}}
fixtures=[]
def add(id,c,e): fixtures.append((id,c,e))
add("affine-clean",case([1,3,5,7]),"PASS")
add("isolated-outlier",case([1,3,5.35,7]),"FLAG")
add("piecewise-drift",case([1,3,5.3,7.3]),"FLAG")
add("minority-deviation",case([1,3,5,7,9,11,13.25]),"FLAG")
c=case([1,3,5,7]);c["points"].pop();add("missing-frozen-id",c,"HOLD")
c=case([1,3]);c["points"][1]["id"]="0";add("duplicate-id",c,"HOLD")
c=case([1,3]);c["model"]["parameter_origin"]="fitted_all";add("posthoc-fit",c,"HOLD")
c=case([1,3]);c["model"]["parameter_origin"]="frozen_train";c["train_ids"]=["0"];c["training_receipt"]="synthetic";add("training-leak",c,"HOLD")
c=case([1,3]);c["model"].update(parameter_origin="frozen_train",a="2",b="1");c["train_ids"]=["train"];c["training_receipt"]="synthetic";add("frozen-holdout",c,"PASS")
def fx(ys,expr,params={}):
    c=case(ys,{"kind":"fixed_formula","parameter_origin":"declared","expression":expr,"parameters":params});return c
add("fixed-quadratic",fx([1,2,5,10],"x**2+b",{"b":"1"}),"PASS")
add("fixed-nonlinear-flag",fx([1,2,5.5,10],"x**2+b",{"b":"1"}),"FLAG")
add("fixed-pole-hold",fx([1,1],"1/x"),"HOLD")
add("expression-injection-hold",fx([1,2],"__import__('os').getcwd()"),"HOLD")
add("fixed-nondependency-hold",fx([1,2],"a*x",{"a":["1","2"]}),"HOLD")
def shared(targets,observed):
    return {"source":"Synthetic common calibration","role":"reported_table","mapping":"coordinates","x_unit":"arb","y_unit":"arb","expected_ids":["t1","t2"],"points":[{"id":"t1","x":0,"y":[str(observed[0]-.1),str(observed[0]+.1)]},{"id":"t2","x":1,"y":[str(observed[1]-.1),str(observed[1]+.1)]}],"model":{"kind":"shared_affine","parameter_origin":"declared","a":str(targets[1]-targets[0]),"b":str(targets[0]),"shared_y_offset":["-1","1"]}}
add("common-offset-false-pass",shared([9,21],[10,20]),"FLAG")
add("common-offset-witness",shared([9.5,19.5],[10,20]),"PASS")
c=case([1,3]); c["role"]="fitted_curve";add("deterministic-curve-not-raw",c,"PASS")
# Negative slope and exact zero edge.
add("negative-slope",case([7,5,3,1],{"kind":"shared_affine","parameter_origin":"declared","a":["-2.1","-1.9"],"b":["6.9","7.1"]}),"PASS")
add("zero-slope",case([3,3,3],{"kind":"shared_affine","parameter_origin":"declared","a":["0","0"],"b":"3"}),"PASS")
# Original user's exact digitizer assets and new adapter.
folder=root/"assets/ldk-plot-digitizer/assets"
sess=json.loads((folder/"demo_session.json").read_text())
data=(folder/"demo.png").read_bytes()
man={"source":"Original bundled synthetic demo","page_panel":"demo/panel A","crop_dpi":"native 470x310","series":"demo","image_sha256":hashlib.sha256(data).hexdigest(),"expected_ids":["d1","d2"],"bindings":{"d1":0,"d2":1},"role":"simulated_curve","point_grid_freeze":"synthetic predeclared d1,d2","session_sha256_canonical":D["session_digest"](sess),"session_source":sess["source"],"image_name":sess["imageName"],"model":{"kind":"shared_affine","parameter_origin":"declared","a":"10","b":"0"}}
dcase=D["make_case"](sess,man,data);add("original-demo-replay",dcase,"PASS")
mot=copy.deepcopy(dcase);mot["points"][1]["y"]=["120","122"];add("original-demo-altered-pixel",mot,"FLAG")
mot=copy.deepcopy(dcase);mot["x_axis"]["ticks"][2]["value"]="50";add("bad-third-tick",mot,"HOLD")
mot=copy.deepcopy(dcase);mot["points"][1]["y"]=["-10","-9"];add("outside-calibration",mot,"HOLD")
# Log midpoint 1..100 => 10, not 50.5 (reversed Y tested by original demo).
log={"source":"Synthetic log plot","role":"simulated_curve","mapping":"pixel","x_unit":"arb","y_unit":"arb","expected_ids":["m"],"points":[{"id":"m","x":[49,51],"y":[49,51]}],"x_axis":{"scale":"log10","unit":"arb","ticks":[{"pixel":0,"value":1},{"pixel":50,"value":10},{"pixel":100,"value":100}]},"y_axis":{"scale":"linear","unit":"arb","ticks":[{"pixel":0,"value":0},{"pixel":50,"value":10},{"pixel":100,"value":20}]},"model":{"kind":"shared_affine","parameter_origin":"declared","a":1,"b":0}}
add("log-axis-correct",log,"PASS")
bad=copy.deepcopy(log);bad["model"]["b"]="-40.5";add("log-axis-linearized-adverse",bad,"FLAG")
c=copy.deepcopy(log);c["x_axis"]["ticks"]=[{"pixel":[-1,1],"value":2},{"pixel":[49,51],"value":20},{"pixel":[99,101],"value":200}];c["model"]["a"]="0.5";add("log-axis-nondecade",c,"PASS")
# Independent adversarial reviewer regressions.
c=case([1,3,5]);c["expected_ids"]="abc"
for i,p in enumerate(c["points"]):p["id"]="abc"[i]
add("malformed-id-sequence",c,"HOLD")
c=copy.deepcopy(log);c["x_axis"]["ticks"][1].update(value=8,coordinate=1);add("tick-dual-conflict",c,"HOLD")
c=case([1,3,5]);c["points"][1]["y"]=["9","10"];add("mutually-incompatible-shared-slopes",c,"FLAG")
c=fx([0,1],"x/(x-1)");add("pole-inside-interval",c,"HOLD")
c=fx([0],"((x-0.003)**2)");c["points"][0]["y"]=["0","0"];add("unsampled-extremum",c,"HOLD")
add("unsafe-attribute",fx([1],"x.__class__"),"HOLD")
add("nonlinear-continuity-valid",fx([0,1,4],"x**2"),"PASS")
c=copy.deepcopy(log);c["x_axis"]["ticks"][1]["value"]=8;add("bad-visible-tick",c,"HOLD")
rows=[]
for n,c,e in fixtures:
    result=A["safe_audit"](c)
    rows.append({"id":n,"expected":e,"actual":result["status"],"pass":result["status"]==e,"reason":result.get("reason"),"raw_authenticity":result.get("raw_authenticity")})
    assert result.get("raw_authenticity")=="NOT_ESTABLISHED"
# Adapters reject missing check, altered image, and duplicated/omitted binding.
for n,ss,mm,bb in [("image-hash",sess,man,data+b"x"),("third-tick-missing",dict(sess,anchors={k:v for k,v in sess["anchors"].items() if k!="xc"}),dict(man,session_sha256_canonical=D["session_digest"](dict(sess,anchors={k:v for k,v in sess["anchors"].items() if k!="xc"}))),data),("binding-missing",sess,dict(man,bindings={"d1":0,"d2":None}),data),
("valid-hash-nonimage",sess,dict(man,image_sha256=hashlib.sha256(b"not image").hexdigest()),b"not image"),
("session-source-mismatch",dict(sess,source="other article",imageName="other.png"),man,data),
("session-source-mismatch-rehashed",dict(sess,source="other article",imageName="other.png"),dict(man,session_sha256_canonical=D["session_digest"](dict(sess,source="other article",imageName="other.png"))),data)]:
    try: D["make_case"](ss,mm,bb);actual="PASS"
    except ValueError: actual="HOLD"
    rows.append({"id":n,"expected":"HOLD","actual":actual,"pass":actual=="HOLD"})
print(json.dumps({"scope":"Frozen synthetic fixtures, not real-paper accuracy or authenticity","correct":sum(r["pass"] for r in rows),"total":len(rows),"rows":rows},indent=2))
if not all(r["pass"] for r in rows): raise SystemExit(1)

