// Simulated DOM and engine bridge; no real browser/WASM execution.
const assert=require('node:assert/strict'), vm=require('node:vm'), fs=require('node:fs'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'../site/app.js'),'utf8');
const helper=fs.readFileSync(path.join(__dirname,'../site/url-game.js'),'utf8');
const wrap=fs.readFileSync(path.join(__dirname,'../site/python-cart.js'),'utf8');
function fixture(search){
 const nodes=new Map(), listeners={};let requests=0;
 function node(){const classes=new Set();return {textContent:'',disabled:false,hidden:true,open:false,files:[],value:'',classList:{toggle:(k,on)=>on?classes.add(k):classes.delete(k),contains:k=>classes.has(k),add:k=>classes.add(k),remove:k=>classes.delete(k)},addEventListener(){},contentWindow:{focus(){}},contentDocument:{getElementById(){return null}},click(){}};}
 const doc={body:node(),getElementById(id){if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)},querySelectorAll(){return []},addEventListener(){}};
 const c={document:doc,location:{search,href:'https://owner.github.io/py16-web-player/'+search},URL,URLSearchParams,TextEncoder,TextDecoder,Uint8Array,File,Response,AbortController,btoa,fetch:async()=>{requests++;return new Response('import py16\ndef update(): pass\ndef draw(): pass\n')},setTimeout,clearTimeout,setInterval:()=>0,confirm:()=>true,addEventListener(){},console};c.window=c;vm.createContext(c);vm.runInContext(helper,c);vm.runInContext(wrap,c);vm.runInContext(src,c);return {c,doc,requests:()=>requests};
}
(async()=>{
 const {c,doc,requests}=fixture('?embed=1&game=games%2Ftest.py&controls=0');
 assert(doc.body.classList.contains('embedded'));assert(doc.body.classList.contains('no-controls'));assert.equal(doc.getElementById('remote-name').textContent,'test.py');assert(doc.getElementById('remote-play').disabled);c.py16Bridge.ready();assert(!doc.getElementById('remote-play').disabled);assert.equal(requests(),0);assert.equal(JSON.parse(c.py16Bridge.poll()).commands.length,0);
 await doc.getElementById('remote-play').onclick();assert.equal(requests(),1);const [cmd]=JSON.parse(c.py16Bridge.poll()).commands;assert.equal(cmd.name,'test.py.p16');assert.equal(cmd.action,'import');assert.equal(JSON.parse(Buffer.from(cmd.data,'base64')).code,'import py16\ndef update(): pass\ndef draw(): pass\n');c.py16Bridge.game(true,cmd.name);assert.equal(doc.getElementById('status').textContent,'Playing: test.py');
 const bad=fixture('?game=javascript%3Aevil.py');bad.c.py16Bridge.ready();assert(bad.doc.getElementById('diagnostics').open);assert(bad.doc.getElementById('remote-play').disabled);assert.equal(bad.requests(),0);
 console.log('Simulated browser bridge: embed flags, explicit consent, linked Python import, and invalid link passed.');process.exit(0);
})().catch(e=>{console.error(e);process.exit(1);});
