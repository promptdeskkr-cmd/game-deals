/* Append validated entries only, keeping all existing game data as offline fallback. */
(async function(){
  'use strict';
  try{
    if(typeof GAMES==='undefined'||typeof CPU==='undefined'||typeof GPU==='undefined'||typeof render!=='function') return;
    const response=await fetch('./data/games.json',{cache:'no-cache',credentials:'same-origin'});
    if(!response.ok)throw Error('DB unavailable');
    const rows=await response.json();
    if(!Array.isArray(rows)||rows.length>20000)throw Error('invalid DB');
    const cpu=new Set(CPU.map(x=>x.id)),gpu=new Set(GPU.map(x=>x.id));
    const num=(v,max=100000)=>Number.isInteger(v)&&v>0&&v<=max;
    const text=(v)=>typeof v==='string'&&v.length<=1000;
    const tier=r=>r&&Array.isArray(r.cpu)&&r.cpu.length&&r.cpu.every(x=>cpu.has(x))&&Array.isArray(r.gpu)&&r.gpu.length&&r.gpu.every(x=>x&&gpu.has(x.id)&&(x.vram===null||num(x.vram,128)))&&num(r.ram)&&num(r.storage)&&['any','ssd','preferred'].includes(r.disk)&&text(r.target);
    const known=new Set(GAMES.map(g=>g.id)),urls=new Set(GAMES.map(g=>g.url.match(/\/app\/(\d+)/)?.[1]));
    const added=[];
    for(const g of rows){
      if(!g||known.has(g.id))continue; // never overwrite deployed verified seed
      const id=typeof g.id==='string'&&g.id.match(/^steam-([1-9]\d{0,9})$/)?.[1];
      if(!id||g.url!=='https://store.steampowered.com/app/'+id+'/'||urls.has(id)||!text(g.name)||!g.name||!text(g.en)||!text(g.note)||!tier(g.min)||!tier(g.rec)||g.review_state!=='auto_parsed')continue;
      known.add(g.id);urls.add(id);added.push(g);
    }
    if(added.length){
      GAMES.push(...added);
      const requested=new URLSearchParams(location.search).get('game');
      // The deep link is meaningful only before user selection/input.
      if(requested&&added.some(g=>g.id===requested)&&typeof selected!=='undefined'&&selected===GAMES[0].id&&typeof spec!=='undefined'&&spec===null)selected=requested;
      render();
    }
  }catch(err){console.warn('Game diagnosis: keeping local verified data',err?.message);}
})();
