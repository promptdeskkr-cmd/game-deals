/* Include in index.html. Use hrefForDeal(deal) when rendering the existing modal. */
(function(){
  'use strict';
  let map={};let ready;
  function steamId(url){try{const u=new URL(url);return u.origin==='https://store.steampowered.com'&&u.pathname.match(/^\/app\/([1-9]\d{0,9})(?:\/.*)?$/)?.[1]||null;}catch{return null;}}
  function load(){return ready??=(async()=>{try{const r=await fetch('./data/game-index.json',{cache:'no-cache',credentials:'same-origin'});if(!r.ok)return;const x=await r.json();if(x&&typeof x==='object'&&!Array.isArray(x))map=x;}catch{}})();}
  function hrefForDeal(deal){const app=steamId(deal?.url);const id=app&&Object.hasOwn(map,app)&&map[app];return typeof id==='string'&&/^[a-z0-9-]+$/.test(id)?'./pc-check.html?game='+encodeURIComponent(id):null;}
  window.GDCGameDiagnosis={load,hrefForDeal};load();
})();
