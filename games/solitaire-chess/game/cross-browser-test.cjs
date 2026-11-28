"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),http=require("node:http"),{pathToFileURL}=require("node:url"),pw=require("playwright");
const file=path.join(__dirname,"dist/capture-atlas.html"),html=fs.readFileSync(file);
(async()=>{
 const server=http.createServer((req,res)=>{if(req.url!=="/"){res.writeHead(404);res.end();return;}res.writeHead(200,{"Content-Type":"text/html; charset=utf-8"});res.end(html);});
 await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
 const url="http://127.0.0.1:"+server.address().port+"/";
 try{
  for(const name of ["chromium","firefox","webkit"]){
   const browser=await pw[name].launch({headless:true});
   try{
    const context=await browser.newContext({viewport:{width:390,height:844},isMobile:name!=="firefox",hasTouch:true});
    const p=await context.newPage(),errors=[];p.on("pageerror",e=>errors.push(String(e)));
    const click=(page,s)=>page.getByRole("button",{name:new RegExp("^"+s+",")}).click();
    const play=async(page,seq)=>{for(const s of seq)await click(page,s);};
    const card=page=>page.locator("#card").textContent();
    const count=page=>page.locator("#clears").textContent();
    const waitIdle=page=>page.waitForFunction(()=>document.getElementById("cancelWork").hidden);
    // Standalone file launch must allow manual play on all engines.
    await p.goto(pathToFileURL(file).href);
    assert.equal(await p.evaluate(()=>globalThis.CaptureEngine.searchBackend||"reference"),process.env.CAPTURE_BACKEND||"bitboard");
    assert.equal(await card(p),"CA-0001");await play(p,["b4","c3","c3","c1","b1","c1"]);
    assert.match(await p.locator("#status").textContent(),/Solved!/);
    await p.locator("#restart").click();await p.locator("#hint").click();await waitIdle(p);
    const offlineStatus=await p.locator("#status").textContent();assert.match(offlineStatus,/Hint:/);
    // Cross-browser HTTP origin tests exercise actual Worker and storage.
    await p.goto(url);
    // Confirm the embedded source actually selects the same backend inside a worker.
    const workerBackend=await p.evaluate(()=>new Promise((resolve,reject)=>{
     const src=document.getElementById("engine-source").textContent+"\nself.postMessage(globalThis.CaptureEngine.searchBackend||\"reference\");";
     const url=URL.createObjectURL(new Blob([src],{type:"text/javascript"})),w=new Worker(url);
     const timer=setTimeout(()=>{w.terminate();URL.revokeObjectURL(url);reject(Error("backend probe timeout"));},5000);
     w.onmessage=e=>{clearTimeout(timer);w.terminate();URL.revokeObjectURL(url);resolve(e.data);};
     w.onerror=e=>{clearTimeout(timer);w.terminate();URL.revokeObjectURL(url);reject(Error(e.message));};
    }));
    assert.equal(workerBackend,process.env.CAPTURE_BACKEND||"bitboard");
    // Native keyboard activation must behave like pointer interaction.
    const source=p.getByRole("button",{name:/^b4,/});await source.focus();await source.press("Enter");
    const target=p.getByRole("button",{name:/^c3,/});assert.match(await target.getAttribute("class"),/target/);
    await target.focus();await target.press("Space");assert.equal(await p.locator("#left").textContent(),"3");
    await p.locator("#restart").click();await p.locator("#hint").click();await waitIdle(p);assert.match(await p.locator("#status").textContent(),/Hint:/);
    await p.locator("#restart").click();
    const q=await context.newPage();q.on("pageerror",e=>errors.push(String(e)));await q.goto(url);await q.locator("#next").click();
    await Promise.all([play(p,["b4","c3","c3","c1","b1","c1"]),play(q,["b1","d2","c3","d2","d2","b4"])]);
    await Promise.all([p,q].map(page=>page.waitForFunction(()=>document.getElementById("clears").textContent==="2 / 28000")));
    await p.reload();assert.equal(await count(p),"2 / 28000");
    await p.locator("#library").selectOption("census");assert.equal(await card(p),"4-000001");
    await p.locator("#jump").fill("380390");await p.locator("#go").click();assert.equal(await card(p),"4-380390");
    await p.locator("#analyze").click();await waitIdle(p);assert.match(await p.locator("#analysis").textContent(),/Winning sequences: [1-9]/);
    // A real downloaded backup must transfer to a fresh browser context.
    const downloadPromise=p.waitForEvent("download");await p.locator("#exportProgress").click();const download=await downloadPromise;
    const backupBytes=fs.readFileSync(await download.path());assert.equal(download.suggestedFilename(),"capture-atlas-progress.json");
    const fresh=await browser.newContext();
    try{
     const z=await fresh.newPage();await z.goto(url);
     await play(z,["b4","c3","c3","c1","b1","c1"]);
     await z.locator("#importProgress").setInputFiles({name:"progress.json",mimeType:"application/json",buffer:backupBytes});
     await z.waitForFunction(()=>document.getElementById("backupStatus").textContent.includes("Imported 1 new clears"));
     assert.equal(await count(z),"2 / 28000");
     await z.locator("#importProgress").setInputFiles({name:"progress.json",mimeType:"application/json",buffer:backupBytes});
     await z.waitForFunction(()=>document.getElementById("backupStatus").textContent.includes("Imported 0 new clears"));
     const bad=JSON.parse(backupBytes.toString("utf8"));bad.king="invalid";
     await z.locator("#importProgress").setInputFiles({name:"bad.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(bad))});
     await z.waitForFunction(()=>document.getElementById("backupStatus").textContent.includes("nothing imported"));
     assert.equal(await count(z),"2 / 28000");
     await z.waitForFunction(()=>document.getElementById("storage").textContent==="Progress saved.");
     await z.reload();assert.equal(await count(z),"2 / 28000");
    }finally{await fresh.close();}
    const layout=await p.evaluate(()=>({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth}));
    assert(layout.scroll<=layout.width+1,"mobile horizontal overflow");
    assert.deepEqual(errors,[]);
    console.log("PASS "+name+": offline manual play, offline hint status="+offlineStatus+", HTTP workers, concurrent tab progress, census boundary, narrow viewport");
   }finally{await browser.close();}
  }
 }finally{await new Promise(resolve=>server.close(resolve));}
})().catch(e=>{console.error(e);process.exitCode=1;});
