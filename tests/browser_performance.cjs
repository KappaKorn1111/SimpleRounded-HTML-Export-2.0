#!/usr/bin/env node
"use strict";
const fs=require("node:fs"), path=require("node:path"), url=require("node:url");
const modules=process.env.BROWSER_AUDIT_MODULES;
if(!modules) throw new Error("BROWSER_AUDIT_MODULES required");
const chromium=require(path.join(modules,"playwright")).chromium;
const original=path.resolve(process.argv[2]);
const hardened=path.resolve(process.argv[3]);
const output=path.resolve(process.argv[4]||"artifacts/browser-performance.json");
const targets=["index.html","album/image-001.svg.html","album/image-002.svg.html","album/image-003.svg.html","album/image-004.svg.html"];
function median(v){const s=[...v].sort((a,b)=>a-b),n=s.length;return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2;}
function stdev(v){const m=v.reduce((a,b)=>a+b,0)/v.length;return Math.sqrt(v.reduce((a,b)=>a+(b-m)**2,0)/(v.length-1||1));}
(async()=>{
 const browser=await chromium.launch({headless:true});
 const contexts={original:await browser.newContext(),hardened:await browser.newContext()};
 const pages={original:await contexts.original.newPage(),hardened:await contexts.hardened.newPage()};
 const roots={original:original,hardened:hardened},samples={original:[],hardened:[]};
 for(const mode of Object.keys(roots)) for(const rel of targets) if(!fs.existsSync(path.join(roots[mode],rel))) throw new Error(mode+" missing "+rel);
 for(let rep=0;rep<12;rep++){
   const order=rep%2===0?["original","hardened"]:["hardened","original"];
   for(const mode of order){
     for(const rel of targets){
       await pages[mode].goto("about:blank");
       const start=process.hrtime.bigint();
       await pages[mode].goto(url.pathToFileURL(path.join(roots[mode],rel)).href,{waitUntil:"load"});
       await pages[mode].evaluate(()=>new Promise(requestAnimationFrame));
       samples[mode].push(Number(process.hrtime.bigint()-start)/1e6);
     }
   }
 }
 const result={browser:browser.version(),protocol:"12 alternating repetitions x 5 identical pages; about:blank reset; load + one animation frame",samples:samples,
   original:{median_ms:median(samples.original),stdev_ms:stdev(samples.original),n:samples.original.length},
   hardened:{median_ms:median(samples.hardened),stdev_ms:stdev(samples.hardened),n:samples.hardened.length}};
 result.ratio_original_over_hardened=result.original.median_ms/result.hardened.median_ms;
 fs.mkdirSync(path.dirname(output),{recursive:true});fs.writeFileSync(output,JSON.stringify(result,null,2)+"\n");
 console.log(JSON.stringify(result,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1);});
