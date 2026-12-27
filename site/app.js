'use strict';
const $=id=>document.getElementById(id), frame=$('engine'), queue=[], held=new Set(), pointers=new Map();
const displayNames=new Map();
const params=new URLSearchParams(location.search);
// player-config.js can fix one game, e.g. for an itch.io upload. URL parameters are not needed then.
const config=globalThis.PY16_PLAYER||{};
const single=Boolean(config.game);
const embed=single||params.get('embed')==='1';
document.body.classList.toggle('single',single);
document.body.classList.toggle('embedded',embed);
document.body.classList.toggle('no-controls',params.get('controls')==='0');
let linkedStart='', linkedGame=null, linkError='', linkLoading=false, linkGeneration=0;
let importing=false, timer, ready=false, playing=false, loaded=false, started=false, lastPhase='Waiting for Pygbag …';
function log(text){const node=$('log');node.textContent=(node.textContent+'\n'+String(text)).slice(-24000);}
function status(text){$('status').textContent=String(text);}
function sync(){for(const id of ['import','demo']) $(id).disabled=!ready||importing||linkLoading; $('restart').disabled=!ready||!loaded||importing||linkLoading; $('stop').disabled=!ready||!playing||importing||linkLoading; document.querySelectorAll('[data-key]').forEach(b=>b.disabled=!ready); $('led').classList.toggle('ready',ready); $('remote-play').disabled=!ready||importing||linkLoading||!linkedGame;}
function focus(){try{frame.contentWindow.focus();frame.contentDocument.getElementById('canvas')?.focus();}catch(e){}}
function send(action, extra={}){if(!ready)return;queue.push({action,...extra});focus();}
function encode(buffer){const bytes=new Uint8Array(buffer);let out='';for(let i=0;i<bytes.length;i+=16384)out+=String.fromCharCode(...bytes.subarray(i,i+16384));return btoa(out);}
window.py16Bridge={
 phase(message){lastPhase=String(message);log(message);if(!ready)status(message);},
 report(message){log(message);if(!ready&&/Resource could not be loaded|Unhandled promise|Ressource konnte nicht geladen|Promise-Fehler/i.test(String(message))){$('diagnostics').open=true;status('Loading problem – see error details.');}},
 ready(){ready=true;started=true;sync();status('Ready. Load a game or try Pong.');log('Python / Pygame ready.');if(linkedGame)status(single?'Ready. Press Play.':'Ready. Select Play linked game.');else if(linkError)status(linkError);},
 game(active,name){playing=Boolean(active);if(playing)loaded=true;sync();if(single&&linkedGame)$('remote').hidden=playing;status(playing?'Playing: '+(single&&config.title||displayNames.get(String(name))||name):({'Spiel beendet.':'Game stopped.','Spiel konnte nicht gestartet werden.':'Game could not start.','Spiel abgebrochen.':'Game aborted.'}[name]||name));},
 error(message){const detail=String(message);log(detail);$('diagnostics').open=true;const lines=detail.trim().split('\n');status('Python error: '+(lines[lines.length-1]||'See error details.'));},
 fatal(message){started=true;ready=false;playing=false;sync();status('Python startup failed. See error details.');log(message);$('diagnostics').open=true;},
 poll(){return JSON.stringify({commands:queue.splice(0,4),held:[...held]});}
};
$('import').onclick=()=>$('file').click();
$('file').onchange=()=>{const f=$('file').files[0];$('file').value='';void importFile(f);};
async function importFile(f,approved=false){
 if(!f||importing||!ready||(!approved&&linkLoading))return;
 const pdf=/\.pdf$/i.test(f.name), p16=/\.p16$/i.test(f.name), py=/\.py$/i.test(f.name), zip=/\.zip$/i.test(f.name);
 if(!pdf&&!p16&&!py&&!zip){status('Select a .py, .p16, .pdf or .zip file.');return;}
 if(f.size>(pdf||zip?64:32)*1024*1024){status('File too large (PDF/ZIP: 64 MiB, P16/PY: 32 MiB).');return;}
 if(!approved&&!confirm('This file contains executable Python code. Only start trusted games. Continue?'))return;
 const generation=linkGeneration;importing=true;sync();
 try{
  let raw=new Uint8Array(await f.arrayBuffer()), name=f.name;
  if(pdf){
   status('Reading PDF cartridge …');
   const {extractCart}=await import('./pdf-cart.mjs?v=zip1');
   raw=await extractCart(raw);
   name=f.name.replace(/\.pdf$/i,'.p16');
   // Python validates the extracted cart exactly like a normal P16 import.
   log('PDF cartridge found: '+f.name+' ('+raw.length+' Bytes)');
  }
  if(py){
   status('Preparing Python game …');
   raw=globalThis.py16WrapPython(raw);
   name=f.name+'.p16';
   log('Python source loaded: '+f.name);
  }
  if(name.length>160)throw new Error('Filename too long (maximum 160 characters).');
  if(generation!==linkGeneration)return;
  if(!ready)throw new Error('Player is not ready. Try again.');
  log('Starting '+f.name+' …');
  displayNames.set(name,f.name);
  send('import',{name,data:encode(raw),start:approved?linkedStart:''});status('Loading '+f.name+' …');
 }catch(e){if(generation===linkGeneration){status('Import error: '+e.message);log('Import error: '+e.message);$('diagnostics').open=true;}}
 finally{if(generation===linkGeneration){importing=false;sync();}}
}
const drop=$('drop-zone');
for(const type of ['dragenter','dragover'])drop.addEventListener(type,e=>{e.preventDefault();if(ready&&!importing){drop.classList.add('drag');e.dataTransfer.dropEffect='copy';}});
for(const type of ['dragleave','drop'])drop.addEventListener(type,e=>{e.preventDefault();drop.classList.remove('drag');});
drop.addEventListener('drop',e=>{if(e.dataTransfer.files.length!==1){status('Drop exactly one game file.');return;}void importFile(e.dataTransfer.files[0]);});
for(const type of ['dragover','drop'])window.addEventListener(type,e=>{if(Array.from(e.dataTransfer?.types||[]).includes('Files'))e.preventDefault();});
for(const id of ['demo','restart','stop'])$(id).onclick=()=>send(id);
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('console').requestFullscreen();focus();}catch(e){status('Fullscreen unavailable: '+e.message);}};
function release(id){const b=pointers.get(id);if(!b)return;pointers.delete(id);if(![...pointers.values()].includes(b)){held.delete(b.dataset.key);b.classList.remove('held');}}
function releaseAll(){for(const id of [...pointers.keys()])release(id);}
document.querySelectorAll('[data-key]').forEach(b=>{b.addEventListener('pointerdown',e=>{e.preventDefault();if(!ready)return;b.setPointerCapture(e.pointerId);pointers.set(e.pointerId,b);held.add(b.dataset.key);b.classList.add('held');});for(const type of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(type,e=>release(e.pointerId));});
window.addEventListener('blur',releaseAll);document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseAll();});
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('log').textContent);status('Error details copied.');}catch(e){status('Select the error details and copy manually.');}};
function start(debug=false){linkGeneration++;linkLoading=false;importing=false;ready=playing=loaded=started=false;queue.length=0;displayNames.clear();releaseAll();sync();$('log').textContent='';if(linkError){log(linkError);$('diagnostics').open=true;}status('Loading Python / Pygame …');lastPhase='Loading Python / Pygame …';frame.src='engine/index.html?reload='+Date.now()+(debug?'#debug':'');clearTimeout(timer);timer=setTimeout(()=>{if(!ready&&!started){log('Python is not ready after 30 seconds. Click the game screen, check the internet/CDN or open debug view.');$('diagnostics').open=true;}},30000);}
$('reload').onclick=()=>start();$('debug').onclick=()=>start(true);
if(single||params.has('game')){
 try{
  linkedGame=py16URLGame.parseGame(single?config.game:params.get('game'),location.href);
  linkedStart=String((single?config.start:params.get('start'))||'');
  $('remote').hidden=false;$('remote-name').textContent=single&&config.title||linkedGame.name;
  if(single){document.title=config.title||linkedGame.name;$('stage').append($('remote'));$('remote-play').textContent='▶ Play';}
  $('remote-source').textContent=linkedGame.url.origin;
 }catch(e){linkError='Game link: '+e.message;$('diagnostics').open=true;}
}
$('remote-play').onclick=async()=>{
 if(!ready||importing||linkLoading||!linkedGame)return;
 const generation=linkGeneration;linkLoading=true;sync();status('Downloading '+linkedGame.name+' …');
 try{
  const bytes=await py16URLGame.fetchGame(linkedGame);
  if(generation!==linkGeneration||!ready)return;
  await importFile(new File([bytes],linkedGame.name),true);
 }catch(e){if(generation===linkGeneration){status('Game download failed: '+e.message);log('Game download failed: '+e.message+' (check URL, CORS and redirects)');$('diagnostics').open=true;}}
 finally{if(generation===linkGeneration){linkLoading=false;sync();}}
};
frame.addEventListener('load',()=>{if(!ready)log('Engine HTML loaded. Waiting for Python.');});
start();
setInterval(()=>{if(ready||started)return;try{const d=frame.contentDocument;const msg=d?.getElementById('infobox')?.innerText?.trim();if(msg&&msg!==lastPhase&&!/Python startup failed/.test($('status').textContent)){lastPhase=msg;log(msg);status(/click|touch/i.test(msg)?'Click the game screen to start.':msg);}}catch(e){}},1200);

