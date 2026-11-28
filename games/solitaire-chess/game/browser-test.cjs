"use strict";
const assert=require("node:assert/strict"),path=require("node:path"),{pathToFileURL}=require("node:url"),{chromium}=require("playwright");
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage(),errors=[];
  page.on("pageerror",e=>errors.push(String(e)));
  await page.goto(pathToFileURL(path.join(__dirname,"dist/capture-atlas.html")).href);
  const el=id=>page.locator("#"+id), text=id=>el(id).textContent();
  const waitText=(id,pattern)=>page.waitForFunction(({id,pattern})=>new RegExp(pattern).test(document.getElementById(id).textContent),{id,pattern});
  const waitIdle=()=>page.waitForFunction(()=>document.getElementById("cancelWork").hidden);
  const clickSquare=s=>page.getByRole("button",{name:new RegExp("^"+s+",")}).click();
  assert.equal(await text("card"),"CA-0001");assert.equal(await text("left"),"4");
  await clickSquare("b4");assert.match(await page.getByRole("button",{name:/^c3,/}).getAttribute("class"),/target/);
  await clickSquare("c3");assert.equal(await text("left"),"3");
  await clickSquare("c3");await clickSquare("c1");assert.equal(await text("left"),"2");
  await el("undo").click();assert.equal(await text("left"),"3");
  await el("redo").click();assert.equal(await text("left"),"2");
  await clickSquare("b1");await clickSquare("c1");assert.match(await text("status"),/Solved!/);
  assert.equal(await text("clears"),"1 / 28000");
  await page.waitForFunction(()=>!!localStorage.getItem("capture-atlas-v2-king"));
  await el("restart").click();await el("hint").click();await waitIdle();assert.match(await text("status"),/Hint:/);
  await el("step").click();await waitIdle();assert.equal(await text("left"),"3");
  await el("step").click();await waitIdle();await el("step").click();await waitIdle();assert.match(await text("status"),/assistance/);
  await el("next").click();assert.equal(await text("card"),"CA-0002");
  await el("jump").fill("28000");await el("go").click();assert.equal(await text("card"),"CA-28000");
  await el("tier").selectOption("4");assert.equal(await text("tierLabel"),"4 pieces");
  await el("keep").uncheck();assert.equal(await text("clears"),"0 / 28000");
  await el("keep").check();assert.equal(await text("clears"),"1 / 28000");
  await page.reload();assert.equal(await text("clears"),"1 / 28000");
  await el("library").selectOption("census");assert.equal(await text("card"),"4-000001");
  await el("jump").fill("380390");await el("go").click();assert.equal(await text("card"),"4-380390");
  await el("analyze").click();await waitIdle();assert.match(await text("analysis"),/Winning sequences: [1-9]/);
  await el("step").click();await waitIdle();assert.equal(await text("left"),"3");
  await el("blank").click();assert.equal(await text("left"),"0");
  await el("piece").selectOption("R");await clickSquare("a1");await clickSquare("a2");
  await el("finishEdit").click();assert.equal(await text("card"),"Custom");
  await clickSquare("a1");await clickSquare("a2");assert.match(await text("status"),/Solved!/);
  await el("blank").click();await el("fen").fill("KK../..../..../....");await el("import").click();assert.match(await text("status"),/Inventory exceeded/);assert.equal(await el("fen").inputValue(),"KK../..../..../....");
  await el("fen").fill("..../..../.R../P...");await el("import").click();assert.equal(await text("left"),"2");
  await el("generateN").selectOption("10");await el("generate").click();await waitIdle();assert.equal(await text("left"),"10");
  await el("step").click();await waitIdle();assert.equal(await text("left"),"9");
  await el("library").selectOption("atlas");assert.equal(await text("card"),"CA-0001");assert.equal(await text("clears"),"1 / 28000");
  // A deliberately stalled worker lets us test cancellation without timing races.
  await page.evaluate(()=>{window.RealWorker=window.Worker;window.fakeWorkers=[];window.Worker=class {
    constructor(){window.fakeWorkers.push(this);}
    postMessage(){} terminate(){window.terminated=(window.terminated||0)+1;}
  };});
  await el("hint").click();assert.equal(await el("cancelWork").isVisible(),true);
  await el("next").click();assert.equal(await text("card"),"CA-0002");
  assert.equal(await page.evaluate(()=>window.terminated),1);
  await page.evaluate(()=>window.fakeWorkers[0].onmessage({data:{ok:true,result:[[13,10],[10,2],[1,2]]}}));
  assert.equal(await text("card"),"CA-0002");assert.equal(await text("left"),"4");
  assert.equal(await el("cancelWork").isVisible(),false);
  await el("analyze").click();await el("cancelWork").click();assert.match(await text("status"),/cancelled/);
  await el("hint").click();await page.evaluate(()=>window.fakeWorkers.at(-1).onerror({}));assert.match(await text("status"),/failed/);
  await page.evaluate(()=>{window.Worker=window.RealWorker;});
  // Legacy migration, corrupted record handling, and rule-specific persistence.
  await page.evaluate(()=>{localStorage.setItem("capture-atlas-v1-clears",JSON.stringify({classic:["CA-0002","4-380390","invalid"],king:["CA-0001"]}));});
  await page.reload();await el("keep").uncheck();assert.equal(await text("clears"),"1 / 28000");
  await el("library").selectOption("census");assert.equal(await text("clears"),"1 / 380390");
  await el("library").selectOption("atlas");
  await page.evaluate(()=>{localStorage.setItem("capture-atlas-v1-clears","{broken");});
  await page.reload();assert.equal(await text("card"),"CA-0001");
  await el("keep").uncheck();assert.equal(await text("clears"),"1 / 28000");
  await el("keep").check();await el("next").click();
  await page.evaluate(()=>{Storage.prototype.setItem=function(){throw new DOMException("quota","QuotaExceededError")};});
  await clickSquare("b1");await clickSquare("d2");await clickSquare("c3");await clickSquare("d2");await clickSquare("d2");await clickSquare("b4");
  assert.match(await text("status"),/Solved!/);assert.equal(await text("clears"),"2 / 28000");await waitText("storage","retained in this session");
  // A progress update must not overwrite an in-progress card-number edit.
  await el("jump").fill("28000");
  await page.evaluate(()=>{
    const other=CaptureProgress.create();other.add("CA-0003");
    window.dispatchEvent(new StorageEvent("storage",{key:"capture-atlas-v2-king",newValue:other.encode()}));
  });
  assert.equal(await el("jump").inputValue(),"28000");
  await el("go").click();assert.equal(await text("card"),"CA-28000");
  await el("jump").fill("28001");await el("go").click();assert.match(await text("status"),/Enter a card number/);
  assert.equal(await el("jump").inputValue(),"28001");
  // Unknown worker messages must not crash or apply a move.
  await page.evaluate(()=>{window.Worker=class{constructor(){window.badWorker=this;}postMessage(){}terminate(){}};});
  await el("hint").click();await page.evaluate(()=>window.badWorker.onmessage({data:null}));
  assert.match(await text("status"),/Malformed calculation result/);
  // A well-formed prefix is not a winning witness.
  await el("jump").fill("1");await el("go").click();
  await el("step").click();await page.evaluate(()=>window.badWorker.onmessage({data:{ok:true,result:[[13,10]]}}));
  assert.equal(await text("left"),"4");assert.match(await text("status"),/Invalid calculation result/);
  await el("generateN").selectOption("4");await el("generate").click();await page.evaluate(()=>window.badWorker.onmessage({data:{ok:true,result:{board:"P..P........B..B",line:[]}}}));
  assert.equal(await text("card"),"CA-0001");assert.match(await text("status"),/Invalid calculation result/);
  await el("analyze").click();await page.evaluate(()=>window.badWorker.onmessage({data:{ok:true,result:{complete:true,visited:1,legalFirst:2,solutions:"999",terminalPaths:"1",winningFirst:2,randomWinProbability:1,difficulty:"Forgiving"}}}));
  assert.equal(await text("analysis"),"");assert.match(await text("status"),/Invalid calculation result/);
  assert.deepEqual(errors,[]);
  console.log("PASS: browser movement, repeated same-piece moves, undo/redo, hints, assisted completion, catalog navigation and persistent rule-separated progress");
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
