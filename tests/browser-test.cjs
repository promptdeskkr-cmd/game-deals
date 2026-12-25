/* Local integration fixture, not production. */
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(process.argv[2]||'browser-sandbox');
const server=http.createServer((req,res)=>{
  const p=path.resolve(root,'.'+new URL(req.url,'http://127.0.0.1').pathname);
  if(!p.startsWith(root+path.sep)||!fs.existsSync(p)){res.writeHead(404);return res.end();}
  res.setHeader('Content-Type',p.endsWith('.json')?'application/json':p.endsWith('.js')?'application/javascript':'text/html');fs.createReadStream(p).pipe(res);
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),headless:true});
 let checks=0;
 const ok=(x)=>{assert.ok(x);checks++;};
 try{
 for(const width of [390,1280]){
  const page=await browser.newPage({viewport:{width,height:850}});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.goto(base+'/pc-check.html?game=steam-323190');
  await page.locator('#gdc-partial-select').waitFor();
  ok(await page.locator('#gdc-partial-select option').count()===28);
  ok(await page.locator('#gdc-partial-select').inputValue()==='steam-323190');
  ok((await page.locator('#gdc-partial-detail').innerText()).includes('Frostpunk'));
  await page.locator('#ram').selectOption('4');await page.locator('#space').fill('4');
  let t=await page.locator('#gdc-partial-detail').innerText();
  ok(t.includes('RAM: 이 항목 충족'));ok(t.includes('저장 공간: 이 항목 부족'));ok(t.includes('전체 구동 판정 보류'));
  await page.locator('#gdc-partial-search').fill('Portal');
  ok(await page.locator('#gdc-partial-select option').count()===1);ok((await page.locator('#gdc-partial-detail').innerText()).includes('512 MB'));
  await page.locator('#gdc-partial-search').fill('not-a-game');ok((await page.locator('#gdc-partial-detail').innerText()).includes('검색 결과가 없습니다'));
  await page.locator('#gdc-partial-search').fill('');
  await page.locator('#gdc-partial-select').selectOption('steam-70400');
  t=await page.locator('#gdc-partial-detail').innerText();ok(t.includes('공식 수치 미확인'));ok(t.includes('공식 요구 사양 정보 없음'));
  ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));ok(errors.length===0);
  await page.close();
 }
 const page=await browser.newPage();await page.route('**/data/requirements-catalog.json',r=>r.abort());
 await page.goto(base+'/pc-check.html');await page.waitForTimeout(100);
 ok(await page.locator('#gdc-partial').count()===0);
 ok(await page.locator('#games .game').count()===6);
 await page.close();
 console.log('Browser checks passed:',checks);
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exit(1);});
