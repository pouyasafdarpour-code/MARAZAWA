/* Local deterministic fallback renderer using the installed HyperFrames browser dependency. */
const fs=require('node:fs');const path=require('node:path');const http=require('node:http');const {spawn}=require('node:child_process');const {createRequire}=require('node:module');const {once}=require('node:events');
const root=__dirname;
const hfPath=process.env.HYPERFRAMES_PACKAGE||require.resolve('hyperframes/package.json');
const req=createRequire(hfPath);const puppeteer=req('puppeteer-core');
const chrome=process.env.HYPERFRAMES_BROWSER_PATH||'chrome';
const ffmpeg=process.env.FFMPEG_PATH||'ffmpeg';
(async()=>{
 const server=http.createServer((r,s)=>{
  const u=new URL(r.url,'http://localhost');const name=u.pathname==='/'?(process.env.STAGE_HTML||'index.html'):decodeURIComponent(u.pathname.slice(1));const f=path.resolve(root,name);
  if(!f.startsWith(root+path.sep)||name.startsWith('.')){s.writeHead(403);s.end();return;}
  try{const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript','.woff2':'font/woff2','.jpg':'image/jpeg','.png':'image/png'};s.setHeader('Content-Type',mime[path.extname(f)]||'application/octet-stream');s.end(fs.readFileSync(f));}catch{s.writeHead(404);s.end();}
 });server.listen(0,'127.0.0.1');await once(server,'listening');
 let browser,enc;
 try{
  browser=await puppeteer.launch({executablePath:chrome,headless:true,args:['--disable-gpu','--hide-scrollbars','--no-first-run','--disable-background-networking']});
  const page=await browser.newPage();await page.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  await page.goto('http://127.0.0.1:'+server.address().port,{waitUntil:'networkidle0'});await page.evaluate(()=>document.fonts.ready);
  if(process.env.STAGE_VERIFY==='1'){
   const times=[0,.5,1.4,2.4,2.85,3.8,6.5,9.5,10,10.5,11,11.8,12.4,14.4];const samples=[];
   for(const t of times){
    await page.evaluate(t=>{window.__timelines.film.seek(t,false);window.renderFrame(t)},t);
    samples.push(await page.evaluate(()=>{
     const point=(el,x,y)=>{const p=new DOMPoint(x,y).matrixTransform(el.getScreenCTM());return [p.x,p.y]};
     const joints=['L','R'].map(side=>{const f=document.querySelector('#foreShape'+side),h=document.querySelector('#hand'+side);const a=point(f,0,110),b=point(h,0,0);return Math.hypot(a[0]-b[0],a[1]-b[1])});
     return {characterNodes:document.querySelectorAll('#char').length,photographicNodes:document.querySelectorAll('#char image').length,pathCount:document.querySelectorAll('#char path').length,jointErrors:joints,finite:[...document.querySelectorAll('#char [transform]')].every(e=>!/(NaN|Infinity)/.test(e.getAttribute('transform')))};
    }));
   }
   await page.evaluate(()=>{window.__timelines.film.seek(9.5,false);window.renderFrame(9.5)});const a=await page.screenshot({type:'png',optimizeForSpeed:true});
   await page.evaluate(()=>{window.__timelines.film.seek(9.5,false);window.renderFrame(9.5)});const b=await page.screenshot({type:'png',optimizeForSpeed:true});
   const report={checkedTimes:times,identicalRepeatedFrame:Buffer.from(a).equals(Buffer.from(b)),characterNodes:Math.max(...samples.map(s=>s.characterNodes)),photographicNodes:Math.max(...samples.map(s=>s.photographicNodes)),characterPathCount:samples[0].pathCount,jointEndpointMaxErrorPixels:Math.max(...samples.flatMap(s=>s.jointErrors)),allTransformsFinite:samples.every(s=>s.finite)};
   if(!report.identicalRepeatedFrame||!report.allTransformsFinite||report.jointEndpointMaxErrorPixels>.5)throw Error('Motion consistency check failed');
   fs.writeFileSync(path.join(root,'MOTION-QC.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));return;
  }

  fs.mkdirSync(path.join(root,'renders'),{recursive:true});
  const alpha=process.env.STAGE_ALPHA==='1';const encode=alpha?['-c:v','png','-pix_fmt','rgba']:['-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p'];
  enc=spawn(ffmpeg,['-v','error','-y','-f','image2pipe','-vcodec','png','-r',String(Number(process.env.STAGE_FPS||30)),'-i','-','-an',...encode,path.join(root,process.env.STAGE_OUTPUT||'renders/stage-background.mp4')],{stdio:['pipe','ignore','pipe']});enc.stderr.on('data',d=>process.stderr.write(d));
  const fps=Number(process.env.STAGE_FPS||30);const total=Number(process.env.STAGE_FRAMES||456);const start=Number(process.env.STAGE_START||0);
  for(let i=0;i<total;i++){
   await page.evaluate(t=>{window.__timelines.film.seek(t,false);if(window.renderFrame)window.renderFrame(t);},start+i/fps);
   const png=await page.screenshot({type:'png',captureBeyondViewport:false,omitBackground:alpha});
   if(!enc.stdin.write(png))await once(enc.stdin,'drain');
   if(i%30===0)console.log('Background frames:',i,'/',total);
  }
  enc.stdin.end();const [code]=await once(enc,'close');if(code!==0)throw Error('Encoder exited '+code);console.log('Background rendered');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
