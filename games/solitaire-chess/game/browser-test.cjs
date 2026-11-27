"use strict";
const assert=require("node:assert/strict"),path=require("node:path"),{pathToFileURL}=require("node:url"),{chromium}=require("playwright");
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage(),errors=[];
  page.on("pageerror",e=>errors.push(String(e)));
  await page.goto(pathToFileURL(path.join(__dirname,"dist/capture-atlas.html")).href);
  const el=id=>page.locator("#"+id), text=id=>el(id).textContent();
  const clickSquare=s=>page.getByRole("button",{name:new RegExp("^"+s+",")}).click();
  assert.equal(await text("card"),"CA-0001");assert.equal(await text("left"),"4");
  await clickSquare("b4");assert.match(await page.getByRole("button",{name:/^c3,/}).getAttribute("class"),/target/);
  await clickSquare("c3");assert.equal(await text("left"),"3");
  await clickSquare("c3");await clickSquare("c1");assert.equal(await text("left"),"2");
  await el("undo").click();assert.equal(await text("left"),"3");
  await el("redo").click();assert.equal(await text("left"),"2");
  await clickSquare("b1");await clickSquare("c1");assert.match(await text("status"),/Solved!/);
  assert.equal(await text("clears"),"1 / 28000");
  await el("restart").click();await el("hint").click();assert.match(await text("status"),/Hint:/);
  await el("step").click();assert.equal(await text("left"),"3");
  await el("step").click();await el("step").click();assert.match(await text("status"),/assistance/);
  await el("next").click();assert.equal(await text("card"),"CA-0002");
  await el("jump").fill("28000");await el("go").click();assert.equal(await text("card"),"CA-28000");
  await el("tier").selectOption("4");assert.equal(await text("tierLabel"),"4 pieces");
  await el("keep").uncheck();assert.equal(await text("clears"),"0 / 28000");
  await el("keep").check();assert.equal(await text("clears"),"1 / 28000");
  await page.reload();assert.equal(await text("clears"),"1 / 28000");
  assert.deepEqual(errors,[]);
  console.log("PASS: browser movement, repeated same-piece moves, undo/redo, hints, assisted completion, catalog navigation and persistent rule-separated progress");
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
