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
  fs.mkdirSync(path.join(root,'renders'),{recursive:true});
  const alpha=process.env.STAGE_ALPHA==='1';const encode=alpha?['-c:v','png','-pix_fmt','rgba']:['-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p'];
  enc=spawn(ffmpeg,['-v','error','-y','-f','image2pipe','-vcodec','png','-r','24','-i','-','-an',...encode,path.join(root,process.env.STAGE_OUTPUT||'renders/stage-background.mp4')],{stdio:['pipe','ignore','pipe']});enc.stderr.on('data',d=>process.stderr.write(d));
  const total=Number(process.env.STAGE_FRAMES||364);const start=Number(process.env.STAGE_START||0);
  for(let i=0;i<total;i++){
   await page.evaluate(t=>{window.__timelines.film.seek(t,false);if(window.renderFrame)window.renderFrame(t);},start+i/24);
   const png=await page.screenshot({type:'png',captureBeyondViewport:false,omitBackground:alpha});
   if(!enc.stdin.write(png))await once(enc.stdin,'drain');
   if(i%24===0)console.log('Background frames:',i,'/',total);
  }
  enc.stdin.end();const [code]=await once(enc,'close');if(code!==0)throw Error('Encoder exited '+code);console.log('Background rendered');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
