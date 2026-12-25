const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const get=p=>fs.readFileSync(path.join(root,p),'utf8');
const h=JSON.parse(get('tests/fixtures/hardware.json')),seed=JSON.parse(get('tests/fixtures/games.json'));
const tier={cpu:['i5-6600'],gpu:[{id:'gtx960',vram:4}],ram:16,storage:80,disk:'any',target:''};
const newGame={id:'steam-123',name:'Synthetic',en:'Synthetic',url:'https://store.steampowered.com/app/123/',min:tier,rec:tier,note:'Test',review_state:'auto_parsed'};
async function main(){
 let count=0;
 const init=()=>({GAMES:structuredClone(seed),CPU:h.CPU,GPU:h.GPU,selected:'hogwarts',spec:null,render:()=>count++,location:{search:'?game=steam-123'},URLSearchParams,console:{warn:()=>{}}});
 let ctx=init();ctx.fetch=async()=>({ok:true,json:async()=>[...seed,newGame,{...newGame,id:'steam-124',url:'javascript:alert(1)'},{...newGame,id:'steam-125',url:'https://store.steampowered.com/app/125/',min:{...tier,cpu:['unknown']}}]});
 await vm.runInNewContext(get('web/diagnosis-loader.js'),ctx);assert.equal(ctx.GAMES.length,7);assert.equal(ctx.selected,'steam-123');assert.equal(count,1);
 await vm.runInNewContext(get('web/diagnosis-loader.js'),ctx);assert.equal(ctx.GAMES.length,7);assert.equal(count,1);
 ctx=init();ctx.fetch=async()=>{throw Error('offline')};await vm.runInNewContext(get('web/diagnosis-loader.js'),ctx);assert.equal(ctx.GAMES.length,6);
 ctx={window:{},URL,fetch:async()=>({ok:true,json:async()=>({'123':'steam-123','990080':'hogwarts'})})};
 vm.runInNewContext(get('web/diagnosis-link.js'),ctx);await ctx.window.GDCGameDiagnosis.load();
 const link=ctx.window.GDCGameDiagnosis.hrefForDeal;
 assert.equal(link({url:'https://store.steampowered.com/app/123/'}),'./pc-check.html?game=steam-123');
 assert.equal(link({url:'https://store.steampowered.com/app/990080/'}),'./pc-check.html?game=hogwarts');
 assert.equal(link({url:'https://store.steampowered.com.evil.test/app/123/'}),null);
 assert.equal(link({url:'https://store.steampowered.com/app/456/'}),null);
 console.log('8 web assertions passed (mock VM, not real browser)');
}
main().catch(e=>{console.error(e);process.exit(1)});
