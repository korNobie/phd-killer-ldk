"use strict";
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(path.join(__dirname,"..","digitizer.html"),"utf8");
const code=html.split('<script id="plot-core">')[1].split("</script>")[0];
const P=vm.runInNewContext(code+"\nPlot");
if(process.argv[2]==="--self-test"){
 const lin=P.axis({p:20,v:0},{p:120,v:20},"linear",1);
 assert.equal(P.point(70,lin).value,10); assert.ok(P.point(70,lin).min<=9.6 && P.point(70,lin).max>=10.4);
 const y=P.axis({p:270,v:0},{p:30,v:100},"linear",0);
 assert.equal(P.point(210,y).value,25);
 const log=P.axis({p:10,v:1},{p:110,v:100},"log10",0);
 assert.equal(P.point(60,log).value,10);
 assert.throws(()=>P.axis({p:1,v:0},{p:3,v:1},"linear",1),/overlaps/);
 assert.throws(()=>P.axis({p:1,v:0},{p:3,v:1},"log10",0),/positive/);
 assert.throws(()=>P.point(140,lin),/outside/);
 const d={anchors:{x0:{p:65,v:0},x1:{p:425,v:10},y0:{p:270,v:0},y1:{p:30,v:100},xc:{p:245,v:5},yc:{p:150,v:50}},xScale:"linear",yScale:"linear",pixelError:1,points:[{x:155,y:210,series:"=invalid"}]};
 const sheet=P.csv(d);assert.ok(sheet.includes("2.5,")&&sheet.includes("25,")&&sheet.includes("'=invalid")&&sheet.includes("PASS,PASS,DIGITIZED"));
 d.anchors.yc.v=51;assert.throws(()=>P.csv(d),/mismatch/);
 console.log("PASS: 8 calibration/replay controls (linear, reversed Y, log, interval, overlap, range, third ticks, label safety).");
}else if(process.argv.length===3)process.stdout.write(P.csv(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))));
else{ console.error("Usage: node scripts/replay.cjs session.json or --self-test");process.exitCode=2;}
