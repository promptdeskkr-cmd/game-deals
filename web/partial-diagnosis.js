/* v1.1 partial diagnosis: separate from verified full-game classifier. No guessed FPS or compatibility. */
(async function(){
 'use strict';
 if(typeof document==='undefined'||document.getElementById('gdc-partial'))return;
 const main=document.querySelector('main');
 if(!main)return;
 const mk=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
 const label={header:'기본 요구사항',os:'운영체제',processor:'CPU',memory:'RAM',graphics:'GPU',directx:'DirectX',network:'네트워크',storage:'저장 공간',sound:'사운드',notes:'추가 요구사항',vr:'VR 지원'};
 const validText=(v,n)=>typeof v==='string'&&v.length<=n;
 const validNum=v=>v===null||(Number.isInteger(v)&&v>0&&v<=100000000);
 const validTier=t=>t&&t.fields&&typeof t.fields==='object'&&!Array.isArray(t.fields)&&Object.entries(t.fields).every(([k,v])=>Object.hasOwn(label,k)&&validText(v,5000))&&validNum(t.ram_mb)&&validNum(t.storage_mb)&&validText(t.legacy_text,3500)&&[null,'ssd'].includes(t.disk)&&['unspecified','modern_listed','legacy_or_unclear'].includes(t.os_status);
 const valid=g=>g&&typeof g.id==='string'&&/^steam-[1-9]\d{0,9}$/.test(g.id)&&g.url==='https://store.steampowered.com/app/'+g.id.slice(6)+'/'&&validText(g.name,250)&&g.name&&g.status==='partial'&&g.tiers&&Object.keys(g.tiers).length&&Object.entries(g.tiers).every(([k,t])=>['minimum','recommended'].includes(k)&&validTier(t));
 let rows;
 try{
  const response=await fetch('./data/requirements-catalog.json',{cache:'no-cache',credentials:'same-origin'});
  if(!response.ok)return;
  const result=await response.json();if(!Array.isArray(result)||result.length>20000)return;
  const seen=new Set();rows=result.filter(g=>{if(!valid(g)||seen.has(g.id))return false;seen.add(g.id);return true;});
 }catch{return;}
 if(!rows.length)return;
 const section=mk('section',undefined,'panel');section.id='gdc-partial';section.setAttribute('aria-labelledby','gdc-partial-heading');
 const heading=mk('h2','추가 게임 · 부분 진단');heading.id='gdc-partial-heading';
 const help=mk('p','공식 요구 사양을 자동으로 모은 게임입니다. 확인된 항목만 비교하며 CPU·GPU·OS 등의 전체 호환성은 보장하지 않습니다.','sub');
 const search=mk('input');search.type='search';search.placeholder='추가 게임 검색';search.setAttribute('aria-label','추가 게임 검색');search.id='gdc-partial-search';
 const select=mk('select');select.id='gdc-partial-select';select.setAttribute('aria-label','부분 진단 게임 선택');select.style.cssText='width:100%;margin-top:8px;';
 const tally=mk('p','','sub');tally.setAttribute('aria-live','polite');
 const details=mk('div');details.id='gdc-partial-detail';
 section.append(heading,help,search,select,tally,details);
 const target=document.getElementById('detail');if(target&&target.parentElement===main)target.after(section);else main.append(section);
 const requested=new URLSearchParams(location.search).get('game');
 let active=rows.some(g=>g.id===requested)?requested:rows[0].id;
 function value(id){return document.getElementById(id)?.value??'';}
 function inputMb(id,factor){const v=value(id);if(v==='')return null;const n=Number(v);return Number.isFinite(n)&&n>=0&&n<=100000?n*factor:null;}
 function amount(n,factor){return n<factor?n+' MB':Number((n/factor).toFixed(3))+' GB';}
 function compare(n,need,factor){
  if(need===null)return '공식 수치 미확인';
  const needText=amount(need,factor);
  if(n===null)return '내 PC 값 입력 필요 · 요구 '+needText;
  return (n>=need?'이 항목 충족':'이 항목 부족')+' · 요구 '+needText+' / 내 PC '+amount(n,factor);
 }
 function exactCPU(t){
  const v=value('cpu');
  if(!v)return '내 PC 부품 선택 필요';
  if(Array.isArray(t.cpu_ids)&&t.cpu_ids.includes(v))return '공식 기재 모델과 일치 · 추가 조건 확인 필요';
  return '동급 성능 판정 보류';
 }
 function exactGPU(t){
  const v=value('gpu');
  if(!v)return '내 PC 부품 선택 필요';
  const exact=Array.isArray(t.gpu_models)&&t.gpu_models.find(m=>m&&m.id===v);
  if(!exact)return '동급 성능 판정 보류';
  if(exact.vram===null)return '공식 기재 모델과 일치 · VRAM 조건 별도 확인';
  const vram=Number(value('vram'));
  if(!value('vram')||!Number.isFinite(vram))return '공식 기재 모델과 일치 · VRAM 입력 필요';
  return '공식 기재 모델과 일치 · '+(vram>=exact.vram?'VRAM 수치 충족':'VRAM 수치 부족')+' · 추가 조건 확인 필요';
 }
 function render(){
  details.replaceChildren();
  const g=rows.find(g=>g.id===active);
  if(!g){details.append(mk('p','검색 결과가 없습니다.','sub'));return;}
  const title=mk('h3',g.name);title.style.overflowWrap='anywhere';
  const status=mk('p','부분 진단 · 전체 구동 판정 보류','status warn');details.append(title,status);
  for(const k of ['minimum','recommended']){
   const box=mk('div',undefined,'req');box.style.cssText='margin:10px 0;overflow-wrap:anywhere;';
   box.append(mk('h3',k==='minimum'?'최소 사양':'권장 사양'));
   const t=g.tiers[k];
   if(!t){box.append(mk('p','공식 요구 사양 정보 없음 · 임의 대체하지 않음','sub'));details.append(box);continue;}
   const checks=mk('ul');checks.style.paddingLeft='20px';
   for(const [name,result] of [
     ['RAM',compare(inputMb('ram',1024),t.ram_mb,1024)],
     ['저장 공간',compare(inputMb('space',1000),t.storage_mb,1000)],
     ['CPU',exactCPU(t)],['GPU',exactGPU(t)],
     ['OS',t.os_status==='modern_listed'?'공식 표에 Windows 10/11 표기 있음 · 호환성 별도 확인':'구형 OS 또는 미확인 · 최신 Windows 실행 보장 없음'],
     ...(t.disk==='ssd'?[['SSD',value('disk')==='ssd'?'SSD 선택됨':value('disk')==='hdd'?'SSD 요구 미충족':'저장장치 선택 필요']]:[])
   ])checks.append(mk('li',name+': '+result,'sub'));
   box.append(checks);
   const raw=mk('details');raw.append(mk('summary','공식 요구 사양 확인'));
   for(const [key,val] of Object.entries(t.fields)){const line=mk('p');line.append(mk('strong',label[key]+': '),document.createTextNode(val));raw.append(line);}
   if(t.legacy_text)raw.append(mk('p',t.legacy_text));
   box.append(raw);details.append(box);
  }
  const link=mk('a','Steam 공식 요구 사양');link.href=g.url;link.target='_blank';link.rel='noopener noreferrer';
  details.append(link,mk('p','자료: '+(validText(g.checked_at,80)?g.checked_at:'확인 날짜 미제공')+' · RAM 1GB=1024MB, 저장 공간 1GB=1000MB 환산','sub'));
 }
 function list(){
  const q=search.value.trim().toLocaleLowerCase();
  const matches=rows.filter(g=>g.name.toLocaleLowerCase().includes(q));
  if(!matches.some(g=>g.id===active))active=matches[0]?.id??'';
  select.replaceChildren();
  for(const g of matches){const o=mk('option',g.name);o.value=g.id;select.append(o);}
  select.disabled=!matches.length;select.value=active;tally.textContent=matches.length+' / '+rows.length+'개 게임';
  render();
 }
 search.addEventListener('input',list);
 select.addEventListener('change',()=>{active=select.value;render();});
 for(const id of ['cpu','gpu','ram','vram','space','disk','run','reset']){
  const e=document.getElementById(id);if(e){e.addEventListener('input',render);e.addEventListener('change',render);if(id==='run'||id==='reset')e.addEventListener('click',()=>queueMicrotask(render));}
 }
 list();
 if(requested&&rows.some(g=>g.id===requested)){section.scrollIntoView({block:'start'});heading.tabIndex=-1;heading.focus({preventScroll:true});}
})();
