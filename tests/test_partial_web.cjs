const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),rows=JSON.parse(fs.readFileSync(path.join(root,'tests/fixtures/v11/requirements-catalog.json')));
class El{
 constructor(tag){this.tag=tag;this.children=[];this.style={};this.attrs={};this.listeners={};this.value='';this._text='';}
 set textContent(v){this._text=String(v);this.children=[];}
 get textContent(){return this._text+this.children.map(x=>x.textContent).join(' ');}
 append(...els){for(const e of els){e.parentElement=this;this.children.push(e);}}
 replaceChildren(...els){this.children=[];this._text='';this.append(...els);}
 setAttribute(k,v){this.attrs[k]=v;}
 addEventListener(k,f){(this.listeners[k]??=[]).push(f);}
 fire(k){for(const f of this.listeners[k]??[])f();}
 after(e){const p=this.parentElement;p.children.splice(p.children.indexOf(this)+1,0,e);e.parentElement=p;}
 scrollIntoView(){this.scrolled=true;}focus(){this.focused=true;}
}
const main=new El('main'),detail=new El('section');detail.id='detail';main.append(detail);
for(const id of ['cpu','gpu','ram','vram','space','disk','run','reset']){const el=new El('input');el.id=id;main.append(el);}
const find=(el,id)=>el.id===id?el:el.children.map(x=>find(x,id)).find(Boolean);
const document={querySelector:s=>s==='main'?main:null,getElementById:id=>find(main,id),createElement:t=>new El(t),createTextNode:t=>{const e=new El('#text');e.textContent=t;return e;}};
const ctx={document,URLSearchParams,location:{search:'?game=steam-323190'},fetch:async()=>({ok:true,json:async()=>rows}),queueMicrotask,console};
(async()=>{
 await vm.runInNewContext(fs.readFileSync(path.join(root,'web/partial-diagnosis.js'),'utf8'),ctx);
 const get=id=>document.getElementById(id),select=get('gdc-partial-select'),search=get('gdc-partial-search'),d=get('gdc-partial-detail');
 let count=0;const ok=(c)=>{assert.ok(c);count++;};
 ok(select.children.length===28);ok(select.value==='steam-323190');ok(d.textContent.includes('Frostpunk'));ok(get('gdc-partial').scrolled);
 get('ram').value='4';get('ram').fire('input');get('space').value='4';get('space').fire('input');
 ok(d.textContent.includes('RAM: 이 항목 충족'));ok(d.textContent.includes('저장 공간: 이 항목 부족'));ok(d.textContent.includes('전체 구동 판정 보류'));
 search.value='Portal';search.fire('input');ok(select.children.length===1);ok(d.textContent.includes('512 MB'));
 search.value='not-a-game';search.fire('input');ok(d.textContent.includes('검색 결과가 없습니다'));
 search.value='';search.fire('input');select.value='steam-70400';select.fire('change');ok(d.textContent.includes('공식 수치 미확인'));ok(d.textContent.includes('공식 요구 사양 정보 없음'));
 await vm.runInNewContext(fs.readFileSync(path.join(root,'web/partial-diagnosis.js'),'utf8'),ctx);ok(main.children.filter(x=>x.id==='gdc-partial').length===1);
 console.log(count+' partial UI mock assertions passed');
})().catch(e=>{console.error(e);process.exit(1)});
