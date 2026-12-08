#!/usr/bin/env node
"use strict";
const fs=require("node:fs");
const path=require("node:path");
const {pathToFileURL,fileURLToPath}=require("node:url");

function walk(dir){
  const out=[];
  for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
    const full=path.join(dir,entry.name);
    if(entry.isDirectory()) out.push(...walk(full));
    else if(entry.isFile()) out.push(full);
  }
  return out;
}
async function main(){
  const gallery=path.resolve(process.argv[2]||"");
  const reportFile=path.resolve(process.argv[3]||"artifacts/production-browser-integrity.json");
  const modules=process.env.BROWSER_AUDIT_MODULES;
  if(!modules||!fs.existsSync(path.join(gallery,"index.html"))) throw new Error("production gallery required");
  const {chromium}=require(path.join(modules,"playwright"));
  const browser=await chromium.launch({headless:true});
  const page=await browser.newPage();
  const pageErrors=[],consoleErrors=[],requestFailures=[];
  page.on("pageerror",e=>pageErrors.push(String(e)));
  page.on("console",m=>{if(m.type()==="error") consoleErrors.push(m.text());});
  page.on("requestfailed",req=>requestFailures.push({url:req.url(),failure:req.failure()}));
  const htmlFiles=walk(gallery).filter(p=>p.endsWith(".html"));
  const checked=[],missing=[],unsafe=[],imageFailures=[];
  for(const file of htmlFiles){
    await page.goto(pathToFileURL(file).href,{waitUntil:"load"});
    const refs=await page.evaluate(()=>({
      refs:[...document.querySelectorAll("a[href],img[src],script[src],link[href]")].map(e=>({
        tag:e.tagName.toLowerCase(),
        value:e.getAttribute("href")||e.getAttribute("src")||""
      })),
      images:[...document.images].map(i=>({src:i.getAttribute("src"),complete:i.complete,naturalWidth:i.naturalWidth})),
      stylesheetCount:document.styleSheets.length
    }));
    for(const ref of refs.refs){
      const value=ref.value.trim();
      if(!value||value.startsWith("#")) continue;
      const lower=value.toLowerCase();
      if(lower.startsWith("javascript:")||lower.startsWith("data:")||lower.startsWith("file:")){
        unsafe.push({file:path.relative(gallery,file),...ref});
        continue;
      }
      if(/^https?:\/\//i.test(value)) continue;
      const target=new URL(value,pathToFileURL(file).href);
      if(target.protocol!=="file:"){
        unsafe.push({file:path.relative(gallery,file),...ref});
        continue;
      }
      const local=fileURLToPath(target);
      if(!fs.existsSync(local)) missing.push({file:path.relative(gallery,file),ref:value});
    }
    for(const image of refs.images){
      if(!image.complete||image.naturalWidth<=0) imageFailures.push({file:path.relative(gallery,file),...image});
    }
    checked.push({file:path.relative(gallery,file),stylesheetCount:refs.stylesheetCount,refs:refs.refs.length,images:refs.images.length});
  }
  const relative=walk(gallery).map(p=>path.relative(gallery,p).split(path.sep).join("/"));
  const result={
    browser:browser.version(),
    gallery,
    htmlPages:htmlFiles.length,
    checked,
    missing,
    unsafe,
    imageFailures,
    pageErrors,
    consoleErrors,
    requestFailures,
    requiredCoverage:{
      nestedPage:relative.includes("album/nested/image-003.svg.html"),
      unicodePage:relative.includes("album/unicodé image-004.svg.html"),
      originalImage:relative.includes("album/original-001.svg"),
      css:relative.includes("SimpleRounded/layout.css"),
      javascript:relative.includes("SimpleRounded/niftycube.js")
    }
  };
  fs.mkdirSync(path.dirname(reportFile),{recursive:true});
  fs.writeFileSync(reportFile,JSON.stringify(result,null,2)+"\n");
  await browser.close();
  const coverage=Object.values(result.requiredCoverage).every(Boolean);
  if(missing.length||unsafe.length||imageFailures.length||pageErrors.length||consoleErrors.length||requestFailures.length||!coverage){
    console.error(JSON.stringify(result,null,2));
    process.exit(1);
  }
  console.log(JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exit(1);});
